## Why

RSS 协议在国内媒体生态中已被基本废弃，NewsAPI 对大陆官方媒体的覆盖近乎为零。当前系统依赖的新闻采集通道（RSS + NewsAPI）只能获取到中国新闻网和 36氪两个来源，远不足以为用户提供多角度的行业新闻。直接爬取官方网站的新闻列表页是获取大陆权威媒体内容最直接、最可靠的方式。

## What Changes

- **替换**新闻采集模块：废弃 RSS 采集器和 NewsAPI 采集器，改为直接 HTTP 请求 + HTML 解析方式
- **新增** 5 个官方媒体网站的爬取适配器：新华网(科技频道)、人民网(财经频道)、科技日报、第一财经、央视网新闻
- **保留**去重、关键词初筛、AI 筛选、AI 解读、邮件投递、GitHub Actions 调度等下游模块不变
- **新增** `beautifulsoup4` 和 `lxml` 依赖
- **移除** `feedparser` 依赖（不再需要 RSS 解析）
- 每个站点独立实现，单站失败不影响其他站采集
- 请求频率控制：每个站点请求间隔 2-3 秒，总采集时间控制在 30 秒内

## Capabilities

### New Capabilities

- `web-scraping`: 通过 HTTP 请求 + BeautifulSoup 解析从新华网、人民网、科技日报、第一财经、央视网新闻的列表页采集当日新闻，提取标题、摘要、时间、URL，支持按目标日期过滤

### Modified Capabilities

- `news-collection`: 新闻采集方式从 RSS + NewsAPI 变更为直接网页爬取，采集源从动态配置的 RSS URL 列表变更为预置站点适配器列表。采集结果数据格式（dict 结构）保持不变，下游模块不受影响。

## Impact

- 新增依赖：`beautifulsoup4`, `lxml`
- 移除依赖：`feedparser`
- 新增文件：`src/collectors/scrapers/` 目录，含每个站点的解析模块 + 基础爬虫框架
- 修改文件：`src/collectors/rss.py` → 删除或重构为 `src/collectors/scrapers/` 模块组
- 修改文件：`src/main.py` 采集调用部分
- 不修改：`src/ai/`, `src/template/`, `src/delivery/`, `.github/workflows/`
- 每个站点爬取器包含 User-Agent 声明，遵循 robots.txt 基本规范
