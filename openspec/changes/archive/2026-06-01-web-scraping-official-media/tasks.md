## 1. 环境准备

- [x] 1.1 更新 requirements.txt：添加 beautifulsoup4、lxml，移除 feedparser
- [x] 1.2 安装新依赖并验证导入

## 2. 基础爬虫框架

- [x] 2.1 创建 src/collectors/base.py：BaseScraper 抽象类，定义 scrape(target_date) → list[dict] 接口
- [x] 2.2 实现通用工具函数：日期解析（从 URL 多格式提取）、请求头构造、HTML 获取

## 3. 各站点爬虫实现

- [x] 3.1 实现 src/collectors/xinhuanet.py：新华网科技频道（URL 含 YYYYMMDD，解析 ul.news-list 结构）
- [x] 3.2 实现 src/collectors/people.py：人民网财经频道（URL 含 /YYYY/MMDD/，解析新闻列表结构）
- [x] 3.3 实现 src/collectors/stdaily.py：科技日报（URL 含 /YYYY-MM/DD/，解析页面新闻链接）
- [x] 3.4 实现 src/collectors/yicai.py：第一财经（URL 无日期，从页面日期标签提取）
- [x] 3.5 实现 src/collectors/cctv.py：央视网新闻（URL 含 /YYYY/MM/DD/，解析新闻列表）

## 4. 采集编排器

- [x] 4.1 创建 src/collectors/orchestrator.py：遍历所有 Scraper 实例，顺序调用、带 2 秒间隔、汇总结果
- [x] 4.2 每个站点结果记录日志（成功 N 条 / 失败原因）

## 5. 清理旧代码

- [x] 5.1 删除 src/collectors/rss.py
- [x] 5.2 删除 src/collectors/newsapi.py
- [x] 5.3 更新 src/main.py：采集调用改为 orchestrator.collect_all(target_date)
- [x] 5.4 更新 .env.example：移除 NEWSAPI_KEY

## 6. 集成与验证

- [x] 6.1 编写各站点爬虫单元测试（mock HTTP 响应，验证解析逻辑）
- [x] 6.2 端到端测试：实际爬取 5 个站点，验证采集、去重、筛选、解读、发送全流程
- [x] 6.3 测试降级场景：模拟单站不可用，验证其余站正常采集
- [x] 6.4 验证日期过滤：确认只保留目标日期的新闻
