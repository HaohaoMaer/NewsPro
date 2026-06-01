## ADDED Requirements

### Requirement: HTML 邮件日报渲染

系统 SHALL 将 AI 解读后的 10 条新闻渲染为结构化 HTML 邮件。

邮件结构：
- **头部**：日报标题、日期、星期
- **分类板块**：科技 / 电力 / 半导体 / 新能源 / 宏观（按实际有内容的领域展示）
- **每条新闻卡片**：标题（可点击跳转原文）、来源、发布时间、AI 解读
- **尾部**：生成时间、AI 模型标注

#### Scenario: 渲染完整的日报 HTML

- **WHEN** 收到 10 条已解读新闻（含领域标签、标题、来源、URL、解读文本）
- **THEN** 生成一个完整的 HTML 邮件，按领域分类展示，每个分类下按重要性降序排列

#### Scenario: 新闻不足 10 条时的处理

- **WHEN** 当日实际采集并筛选后只有 7 条新闻符合标准
- **THEN** 邮件 SHALL 展示 7 条新闻，不填充凑数

#### Scenario: HTML 渲染与邮件发送解耦

- **WHEN** 渲染 HTML 失败（模板错误等）
- **THEN** 系统 SHALL 降级为纯文本邮件发送，确保日报能送达

### Requirement: QQ 邮箱 SMTP 发送

系统 SHALL 通过 QQ 邮箱 SMTP 服务器将日报邮件发送到用户指定邮箱。

配置参数：
- SMTP 服务器：smtp.qq.com
- 端口：465（SSL）
- 认证：QQ 邮箱授权码

#### Scenario: 成功发送日报邮件

- **WHEN** 日报 HTML 生成完成，SMTP 配置正确
- **THEN** 邮件成功投递到收件箱，主题格式为"每日行业动态日报 - 2026-06-01"

#### Scenario: SMTP 发送失败

- **WHEN** QQ 邮箱 SMTP 返回错误（认证失败、网络超时等），重试 3 次后仍失败
- **THEN** 系统 SHALL 将日报内容输出到 GitHub Actions 日志，并标记 workflow run 为失败

### Requirement: 收件人配置

系统 SHALL 支持通过环境变量配置收件人邮箱地址，不硬编码。

#### Scenario: 更换收件人

- **WHEN** 修改 `RECIPIENT_EMAIL` 环境变量为新的邮箱地址
- **THEN** 下次运行时日报发送到新邮箱
