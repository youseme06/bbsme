import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from scripts import update_user_growth as growth

NS = {"svg": "http://www.w3.org/2000/svg"}
ENTRY = "**当前社区入口：** <https://forum.example/>\n"


def metric(label, count):
    return f'<div class="site-stats-metric"><dt>{label}</dt><dd><strong>{count}</strong><small>今日 +9</small></dd></div>'


def card(*rows):
    return '<section class="card site-stats-card"><dl>' + "".join(rows) + "</dl></section>"


class UserGrowthTests(unittest.TestCase):
    def test_reads_user_total_only(self):
        page = metric("用户", 900) + card(metric("帖子", 876), metric("用户", "1,234"), metric("回复", 543))
        self.assertEqual(growth.parse_user_count(page), 1234)
        self.assertEqual(growth.parse_user_count(card(metric("用户", 0))), 0)

    def test_rejects_missing_invalid_or_ambiguous_user_total(self):
        for html in (
            metric("用户", 1),
            card(metric("帖子", 1)),
            card(metric("用户", "--")),
            card(metric("用户", -1)),
            card(metric("用户", 1), metric("用户", 2)),
            card(metric("用户", 1)).removesuffix("</section>"),
        ):
            with self.subTest(html=html), self.assertRaises(ValueError):
                growth.parse_user_count(html)

    def test_homepage_follows_readme_entry(self):
        self.assertEqual(growth.read_homepage(ENTRY), "https://forum.example/")
        for readme in (ENTRY + ENTRY, ENTRY.replace("https://", "http://"), ENTRY.replace("forum.", "user:pass@forum.")):
            with self.subTest(readme=readme), self.assertRaises(ValueError):
                growth.read_homepage(readme)

    def test_single_record_is_a_number_not_an_invented_trend(self):
        svg = ElementTree.fromstring(growth.render_svg({date(2026, 12, 8): 28}))
        self.assertIsNone(svg.find("svg:polyline", NS))
        self.assertIn("28 人", "".join(svg.itertext()))

    def test_line_uses_elapsed_time_and_can_go_down(self):
        first, middle, last = (date(2026, 12, day) for day in (1, 3, 11))
        svg = ElementTree.fromstring(growth.render_svg({last: 29, middle: 34, first: 28}))
        points = svg.find("svg:polyline", NS).get("points")
        (x0, y0), (x1, y1), (x2, y2) = (tuple(map(float, point.split(","))) for point in points.split())
        self.assertAlmostEqual((x1 - x0) / (x2 - x0), 0.2, places=3)
        self.assertLess(y1, y0)
        self.assertGreater(y2, y1)
        self.assertIn("29 人", "".join(svg.itertext()))

    def test_same_day_replaces_record_and_failed_fetch_keeps_previous_files(self):
        recorded_at = datetime(2026, 12, 8, 9, 23, tzinfo=growth.BEIJING)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(ENTRY, encoding="utf-8")
            csv_file = root / "data" / "forum-user-counts.csv"
            csv_file.parent.mkdir()
            csv_file.write_text("date,user_count\n2026-12-07,27\n", encoding="utf-8")
            with patch.object(growth, "datetime") as clock, patch.object(growth, "fetch_user_count", side_effect=[28, 29]):
                clock.now.return_value = recorded_at
                growth.update(root)
                growth.update(root)
                clock.now.assert_called_with(growth.BEIJING)
            self.assertEqual(growth.read_history(csv_file), {date(2026, 12, 7): 27, date(2026, 12, 8): 29})
            chart_file = root / "assets" / "forum-user-growth.svg"
            original = (csv_file.read_bytes(), chart_file.read_bytes())
            with patch.object(growth, "fetch_user_count", side_effect=ValueError("statistics unavailable")), self.assertRaises(ValueError):
                growth.update(root)
            self.assertEqual((csv_file.read_bytes(), chart_file.read_bytes()), original)


if __name__ == "__main__":
    unittest.main()
