<div align="center">
  <img src="docs/bbsme-logo.webp" alt="BBsMe 标志" width="144" height="144">
  <h1>BBsMe</h1>
  <p><strong>AI 时代的 Vibe Coding 与大模型交流社区</strong></p>
  <p>用 AI 做项目，也把做过、试过、踩过的坑讲给后来的人。</p>
  <p>
    <a href="#社区入口">社区入口</a> ·
    <a href="#讨论主题">讨论主题</a> ·
    <a href="#发帖指南">发帖指南</a> ·
    <a href="#bbsme-用户数量增长">用户增长</a>
  </p>
</div>

## 社区入口

**当前社区入口：** <https://bbsme.toaiapi.com/>

**社区指南（BBsMe Wiki）：** <https://youseme06.github.io/bbsme/>

BBsMe 是一个中文人工智能（AI）技术交流论坛。无论你在做第一个 AI 应用，还是在比较大语言模型、接入 OpenAI 兼容 API，都可以从一个具体任务、一个报错或一次项目复盘聊起。

## 讨论主题

- **Vibe Coding 与 AI 编程**：用自然语言描述需求，借助 Cursor 等 AI 编程工具做出原型，再用 Git、代码审查和测试验证改动。
- **大语言模型选型与本地部署**：交流 DeepSeek、通义千问（Qwen）、Llama 等模型的使用体验，讨论上下文长度、Token 成本和 Ollama 本地运行。
- **AI API 中转站与接口排错**：分享 Base URL、模型名称、接口兼容性和计费的核对方法，排查鉴权失败、429 限流或请求超时。
- **RAG 知识库与 AI Agent**：讨论检索增强生成、知识库问答、MCP 工具接入和自动化工作流，分享数据准备与效果验证的经验。

## 发帖指南

带着模型名、工具版本或错误码搜索，比只搜「AI」更容易找到相似的问题。如果没有现成答案，可以按下面的顺序说明：

1. **目标**：你想实现什么，预期得到什么结果？
2. **环境和复现步骤**：使用了哪个模型、工具和版本？你是怎么遇到问题的？
3. **结果和已尝试的办法**：附上最小的脱敏示例，说明哪些设置已经排除。解决后也欢迎补写有效的做法。

分享请求或日志之前，请移除 API 密钥、Cookie 和个人信息。

## BBsMe 用户数量增长

![BBsMe 论坛用户总数趋势。只有一天的记录时显示人数，两天起显示折线。](assets/forum-user-growth.svg)

图中记录的是论坛首页右侧「站点统计」里的**用户总数**，不是每日新增人数。日期以北京时间为准，未采样的日期不补值。[查看采样记录（CSV）](data/forum-user-counts.csv)。

<details>
<summary>如何更新统计</summary>

[GitHub Actions 工作流](.github/workflows/user-growth.yml)计划每天北京时间 09:23 采样一次，也可在仓库的 **Actions → 更新论坛用户趋势 → Run workflow** 手动运行。同一天重新采样时会更新当天的记录。读取失败时保留上一次成功的统计。

本地可用 Python 3.10 或更新版本运行 `python scripts/update_user_growth.py`，不需要安装依赖。脚本从本页顶部的「当前社区入口」读取网址；更换域名后，新首页需要继续公开显示统计卡片。

</details>

## 常见问题

**怎么找到 BBsMe 的最新网址？** 社区域名可能更换。可以收藏本仓库或 BBsMe Wiki，以页面顶部的当前社区入口为准。

**这里提供 API 中转服务吗？** 本仓库只做社区介绍和网址导航，不提供中转服务。选用第三方接口前，建议核对服务条款、计费方式及其如何处理请求数据。
