## Why

用户希望通过每天阅读高质量行业新闻来培养对 A 股科技/电力/半导体赛道的长期盘感。目前获取新闻的方式零散、缺乏筛选、没有深度解读，每天手动翻找耗时且容易遗漏。需要一个自动化的日报系统，从权威官方媒体中精选昨日重要新闻，由 AI 进行有见解的行业解读，每天早上准时推送到邮箱。

## What Changes

- 新增多源新闻采集模块，从官方权威媒体（新华社、人民网、央视财经等）聚合昨日新闻
- 新增 DeepSeek AI 筛选模块，从聚合新闻中精选约 10 条与科技/电力/半导体赛道最相关的新闻
- 新增 DeepSeek AI 解读模块，为每条新闻生成行业影响解读（关注大方向，非短期盘面预测）
- 新增邮件投递模块，通过 QQ 邮箱 SMTP 将日报格式化为邮件发送
- 新增 GitHub Actions 定时触发器，北京时间每天早上 8:00 启动采集-分析-投递流水线
- 新增日报模板，以结构化的邮件格式展示新闻+解读

## Capabilities

### New Capabilities

- `news-collection`: 从官方媒体 API/RSS 源聚合昨日新闻，按科技/电力/半导体关键词初筛
- `ai-filtering`: 使用 DeepSeek API 对采集到的新闻进行去重、重要性排序，精选约 10 条
- `ai-interpretation`: 使用 DeepSeek API 对精选新闻生成行业解读，关注长期方向而非短期波动
- `email-delivery`: 将日报内容格式化并通过 QQ 邮箱 SMTP 发送到指定邮箱
- `scheduled-pipeline`: GitHub Actions 定时工作流，编排采集→筛选→解读→投递全流程

### Modified Capabilities

<!-- 新项目，无已有能力需修改 -->

## Impact

- 新增 Python 项目结构，依赖：`requests`, `feedparser`, `openai`（兼容 DeepSeek API），`python-dotenv` 等
- 新增 GitHub Actions workflow 文件：`.github/workflows/daily-briefing.yml`
- 需配置 GitHub Secrets：`DEEPSEEK_API_KEY`, `QQ_EMAIL_SMTP_USER`, `QQ_EMAIL_SMTP_PASS`, `RECIPIENT_EMAIL`
- 运行时无持久化存储，全部数据在单次流水线生命周期内处理完毕
