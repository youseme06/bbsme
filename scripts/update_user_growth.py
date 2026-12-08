import argparse
import csv
import re
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.sax.saxutils import escape

BEIJING = timezone(timedelta(hours=8))
CSV_HEADER = ("date", "user_count")
MAX_HTML_BYTES = 2 * 1024 * 1024


class StatsCardParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards = 0
        self.section_depth = 0
        self.metric_depth = 0
        self.metrics = []
        self.field = None

    def handle_starttag(self, tag, attrs):
        classes = (dict(attrs).get("class") or "").split()
        if tag == "section":
            is_card = "site-stats-card" in classes
            if is_card:
                self.cards += 1
            if is_card or self.section_depth:
                self.section_depth += 1
        if not self.section_depth:
            return
        if tag == "div" and (self.metric_depth or "site-stats-metric" in classes):
            if not self.metric_depth:
                self.metrics.append({"dt": [], "strong": []})
            self.metric_depth += 1
        if self.metric_depth and tag in ("dt", "strong"):
            self.metrics[-1][tag].append("")
            self.field = tag

    def handle_endtag(self, tag):
        if tag == self.field:
            self.field = None
        if self.section_depth and tag == "div" and self.metric_depth:
            self.metric_depth -= 1
            if not self.metric_depth:
                self.field = None
        if self.section_depth and tag == "section":
            self.section_depth -= 1

    def handle_data(self, data):
        if self.field:
            self.metrics[-1][self.field][-1] += data


def parse_count(value):
    value = value.strip()
    if not re.fullmatch(r"[0-9]{1,12}|[0-9]{1,3}(?:,[0-9]{3}){1,3}", value):
        raise ValueError("User total is not a nonnegative whole number")
    return int(value.replace(",", ""))


def parse_user_count(html):
    parser = StatsCardParser()
    parser.feed(html)
    parser.close()
    rows = [row for row in parser.metrics if [label.strip() for label in row["dt"]] == ["用户"]]
    if (
        parser.cards != 1 or parser.section_depth or parser.metric_depth
        or len(rows) != 1 or len(rows[0]["strong"]) != 1
    ):
        raise ValueError("Expected one user total in the public site statistics card")
    return parse_count(rows[0]["strong"][0])


def read_homepage(readme):
    urls = re.findall(r"^\*\*当前社区入口：\*\*[ \t]*<(https://[^\s<>]+)>[ \t]*$", readme, re.M)
    if len(urls) != 1:
        raise ValueError("README must contain one HTTPS autolink on the 当前社区入口 line")
    parts = urlsplit(urls[0])
    if not parts.hostname or parts.username is not None or parts.query or parts.fragment:
        raise ValueError("Expected a public HTTPS homepage without credentials, query, or fragment")
    return urls[0]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_user_count(url):
    request = Request(url, headers={"Accept": "text/html", "User-Agent": "ForumStats/1.0"})
    with build_opener(NoRedirect).open(request, timeout=15) as response:
        if response.headers.get_content_type() != "text/html":
            raise ValueError("Forum homepage did not return HTML")
        body = response.read(MAX_HTML_BYTES + 1)
        if len(body) > MAX_HTML_BYTES:
            raise ValueError("Forum homepage exceeds the HTML size limit")
    return parse_user_count(body.decode("utf-8"))


def read_history(path):
    history = {}
    with path.open(encoding="utf-8", newline="") as handle:
        rows = csv.reader(handle, strict=True)
        if tuple(next(rows, [])) != CSV_HEADER:
            raise ValueError("Unexpected user-count CSV header")
        for row in rows:
            day_text, count_text = row
            day = date.fromisoformat(day_text)
            if day.isoformat() != day_text or day in history:
                raise ValueError("Expected unique YYYY-MM-DD dates in user-count CSV")
            history[day] = parse_count(count_text)
    return history


SVG_STYLE = """
  :root {
    color-scheme: light dark;
    --surface: #ffffff; --ink: #191919; --muted: #666666;
    --grid: #e7e7e7; --baseline: #c2c2c2; --series: #257de0;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --surface: #191919; --ink: #efefef; --muted: #9c9c9c;
      --grid: #303030; --baseline: #474747; --series: #338ced;
    }
  }
  @media (forced-colors: active) {
    :root {
      --surface: Canvas; --ink: CanvasText; --muted: CanvasText;
      --grid: GrayText; --baseline: CanvasText; --series: CanvasText;
    }
  }
  .surface { fill: var(--surface); stroke: var(--grid); }
  text { font: 16px system-ui, "Microsoft YaHei", "PingFang SC", sans-serif; fill: var(--ink); }
  .title { font-size: 22px; font-weight: 650; }
  .muted { fill: var(--muted); }
  .total { font-size: 42px; font-weight: 650; }
  .grid { stroke: var(--grid); }
  .baseline { stroke: var(--baseline); }
  .series { fill: none; stroke: var(--series); stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; }
  .mark { fill: var(--series); stroke: var(--surface); stroke-width: 2; }
  .last { font-size: 18px; font-weight: 650; paint-order: stroke; stroke: var(--surface); stroke-width: 5; stroke-linejoin: round; }
"""


def render_svg(history):
    dates = sorted(history)
    height = 304 if len(dates) >= 2 else 174
    body = []

    def text(x, y, value, style="muted", anchor="start"):
        body.append(f'<text x="{x:.2f}" y="{y:.2f}" class="{style}" text-anchor="{anchor}">{escape(value)}</text>')

    text(24, 36, "BBSME 论坛用户总数", "title")
    if len(dates) < 2:
        if dates:
            latest = dates[-1]
            description = f"{latest}（北京时间）：{history[latest]:,} 人。"
            text(24, 90, f"{history[latest]:,} 人", "total")
            text(24, 122, f"{latest} · 北京时间")
            text(24, 152, "有两个不同日期的记录后显示折线。")
        else:
            description = "暂无采样记录。"
            text(24, 88, "暂无采样记录")
    else:
        left, right, top, bottom = 76, 572, 86, 253
        first, latest = dates[0], dates[-1]
        span = (latest - first).days
        peak = max(history.values())
        rough_step = max(1, (peak + 3) // 4)
        magnitude = 10 ** (len(str(rough_step)) - 1)
        steps = (magnitude, 2 * magnitude, 5 * magnitude // 2, 5 * magnitude, 10 * magnitude)
        step = next(candidate for candidate in steps if candidate >= rough_step)
        limit = max(step, ((peak + step - 1) // step) * step)
        units = ((10**9, 10**9, "B"), (10**6, 10**6, "M"), (10**4, 1_000, "K"), (0, 1, ""))
        scale, unit = next((divisor, suffix) for threshold, divisor, suffix in units if limit >= threshold)
        description = f"从 {first} 到 {latest} 的用户总数；最新记录为 {history[latest]:,} 人。"
        text(24, 62, "北京时间 · 单位：人")

        def x(day):
            return left + (right - left) * (day - first).days / span

        def y(count):
            return bottom - (bottom - top) * count / limit

        for tick in range(0, limit + 1, step):
            row = y(tick)
            line = "baseline" if tick == 0 else "grid"
            body.append(f'<line x1="{left}" x2="{right}" y1="{row:.2f}" y2="{row:.2f}" class="{line}"/>')
            label = f"{tick / scale:g}{unit}" if unit and tick else f"{tick:,}"
            text(left - 12, row + 5, label, anchor="end")
        text(left, 280, first.isoformat())
        if span > 1:
            middle = first + timedelta(days=span // 2)
            text(x(middle), 280, middle.isoformat(), anchor="middle")
        text(right, 280, latest.isoformat(), anchor="end")

        points = " ".join(f"{x(day):.2f},{y(history[day]):.2f}" for day in dates)
        body.append(f'<polyline class="series" points="{points}"/>')
        for day in dates if len(dates) <= 8 else dates[-1:]:
            body.append(f'<circle cx="{x(day):.2f}" cy="{y(history[day]):.2f}" r="5" class="mark"/>')
        text(right, y(history[latest]) - 12, f"{history[latest]:,} 人", "last", "end")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{height}" viewBox="0 0 600 {height}" '
        'role="img" aria-labelledby="chart-title chart-description">\n'
        '<title id="chart-title">BBSME 论坛用户总数趋势</title>\n'
        f'<desc id="chart-description">{escape(description)}</desc>\n'
        f'<style>{SVG_STYLE}</style>\n'
        f'<rect class="surface" x="0.5" y="0.5" width="599" height="{height - 1}" rx="14"/>\n'
        + "\n".join(body) + "\n</svg>\n"
    )


def update(root, *, render_only=False):
    history_path = root / "data" / "forum-user-counts.csv"
    chart_path = root / "assets" / "forum-user-growth.svg"
    history = read_history(history_path)
    if not render_only:
        homepage = read_homepage((root / "README.md").read_text(encoding="utf-8"))
        count = fetch_user_count(homepage)
        day = datetime.now(BEIJING).date()
        history[day] = count

    chart = render_svg(history)
    if not render_only:
        data = [",".join(CSV_HEADER)] + [f"{day},{history[day]}" for day in sorted(history)]
        history_path.write_text("\n".join(data) + "\n", encoding="utf-8", newline="\n")
        print(f"Recorded {day}: {count} users (Beijing time)")
    chart_path.parent.mkdir(parents=True, exist_ok=True)
    chart_path.write_text(chart, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description="Record the forum's public user total and render the README chart.")
    parser.add_argument("--render-only", action="store_true", help="Regenerate the chart from CSV without making a request.")
    args = parser.parse_args()
    try:
        update(Path(__file__).resolve().parents[1], render_only=args.render_only)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Cannot update forum user counts: {exc}\n")


if __name__ == "__main__":
    main()
