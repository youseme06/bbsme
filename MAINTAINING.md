# BBSME 入口维护说明

## 首次发布

1. 创建公开的 GitHub 仓库，名称可用 `bbsme`。提交项目文件后，GitHub 会把 README 显示在仓库首页。需求草稿和编辑器历史不需要上传。
2. 在仓库的 **About** 中填写描述，例如「BBSME 社区入口：交流 AI 工具、大模型和 API 中转接入」，并添加与实际内容相符的 Topics，例如 `bbsme`、`ai`、`llm`、`community`。
3. 如果需要独立的介绍页，在 **Settings → Pages** 里将 **Source** 设为 **Deploy from a branch**，选择默认分支（例如 `main`）和 `/docs`，保存后打开 Pages 提供的地址。页面不需要安装依赖，也不需要自定义构建。
4. 在公开仓库首页和已发布的 Pages 首页分别核对社区链接。确认两处显示同一个当前域名，点击后到达预期站点。

本地可直接在浏览器打开 [静态首页](docs/index.html)。README 不依赖 Pages，即使不启用 Pages，访客也能从仓库首页进入社区。

## 域名更换时

- 修改 [README](README.md) 顶部的 HTTPS 链接。
- 修改 [静态首页](docs/index.html) 中入口按钮的 `href` 和按钮上显示的域名。
- 核对新网址后，在同一次提交中发布两处修改。尽量保留仓库路径和 Pages 首页地址，以便收藏过旧入口的读者回来查看。

## Google 收录

重点是让搜索「BBSME」「BBSME 社区入口」「BBSME 大模型社区」的读者能辨认出项目并找到网址。搜索「AI」「人工智能」「大模型」的用户需求更宽泛，一个新仓库不保证被收录，也不保证排名靠前。

Pages 部署后，可用实际发布地址（包括项目路径）在 Google Search Console 添加 URL 前缀资源。若选择 HTML 文件验证，把 Google 提供的文件放在 `docs/` 下发布。验证通过后，用「网址检查」检查 Pages 首页并请求编入索引。这适用于能验证所有权的 Pages 站点，不等同于验证 `github.com` 上的仓库页。
