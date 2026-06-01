## ADDED Requirements

### Requirement: 定时触发

系统 SHALL 通过 GitHub Actions schedule 事件每天定时执行，触发时间配置为 UTC 22:00（北京时间次日 6:00），确保在 8:30 前完成投递。

#### Scenario: 工作日定时执行

- **WHEN** 系统时间到达 UTC 22:00（每天）
- **THEN** GitHub Actions 自动触发流水线，采集前一日新闻并发送日报

#### Scenario: GitHub Actions 调度延迟

- **WHEN** GitHub Actions schedule 因共享 runner 排队导致延迟最多 30 分钟
- **THEN** 流水线仍能在北京时间 6:30 前启动，8:30 前完成投递

### Requirement: 手动触发

系统 SHALL 支持通过 GitHub Actions 的 `workflow_dispatch` 事件手动触发流水线，用于调试和补发。

#### Scenario: 手动补发昨日日报

- **WHEN** 用户在 GitHub Actions 页面点击 "Run workflow"，输入日期参数
- **THEN** 流水线 SHALL 使用指定日期采集新闻并发送日报

#### Scenario: 无参数手动触发默认处理昨日

- **WHEN** 用户手动触发 workflow 但未指定日期参数
- **THEN** 流水线 SHALL 默认采集前一日新闻

### Requirement: 流水线编排

系统 SHALL 按以下顺序执行流水线步骤，前一步失败时按降级策略处理：

```
1. 环境准备（安装依赖）
2. 新闻采集（NewsAPI + RSS）
3. 去重初筛
4. AI 筛选排序（可降级）
5. AI 逐条解读（部分失败可继续）
6. HTML 渲染（可降级为纯文本）
7. 邮件发送
```

#### Scenario: 流水线完整执行成功

- **WHEN** 所有步骤正常完成
- **THEN** 用户收到一份包含 10 条 AI 解读新闻的 HTML 日报邮件

#### Scenario: AI 步骤失败时的降级执行

- **WHEN** DeepSeek API 完全不可用
- **THEN** 系统 SHALL 采集新闻后使用规则排序，跳过 AI 解读，发送纯文本降级版日报，邮件中明确标注降级状态

### Requirement: 密钥和配置管理

系统 SHALL 将敏感信息（API Key、邮箱授权码）存储在 GitHub Secrets 中，通过环境变量注入到流水线。

需要的 Secrets：
- `NEWSAPI_KEY`：NewsAPI 的 API Key
- `DEEPSEEK_API_KEY`：DeepSeek API Key
- `QQ_SMTP_USER`：QQ 邮箱地址
- `QQ_SMTP_PASS`：QQ 邮箱授权码
- `RECIPIENT_EMAIL`：收件人邮箱

#### Scenario: 密钥正确配置

- **WHEN** 所有必要的 GitHub Secrets 已配置
- **THEN** 流水线运行时环境变量正确注入，各模块正常工作

#### Scenario: 密钥缺失

- **WHEN** 某个必要 Secret 未配置（如 `DEEPSEEK_API_KEY`）
- **THEN** 依赖该密钥的步骤失败，流水线按降级策略继续执行（如跳过 AI 步骤）
