## ADDED Requirements

### Requirement: 多源新闻采集

系统 SHALL 从至少两个独立新闻源采集前一日中文新闻，确保单源失败时仍有输出。

源类型包括：
- NewsAPI（`everything` endpoint，按日期+关键词+语言过滤）
- RSS 订阅源（新华社、人民网等官方媒体）

#### Scenario: 从 NewsAPI 成功采集新闻

- **WHEN** 调用 NewsAPI 的 `everything` endpoint，参数 `from=yesterday`, `to=today`, `language=zh`, `q=科技 OR 电力 OR 半导体 OR 新能源 OR 芯片`
- **THEN** 返回昨日中文新闻列表，每条包含标题、摘要、来源、发布时间、URL

#### Scenario: 从 RSS 源成功采集新闻

- **WHEN** 对预配置的 RSS URL 列表发起请求
- **THEN** 返回各源当日新闻列表，每条包含标题、摘要、发布时间

#### Scenario: NewsAPI 不可用时降级

- **WHEN** NewsAPI 请求失败（超时、返回错误状态码）
- **THEN** 系统 SHALL 记录警告日志，仅使用 RSS 采集结果继续流水线

#### Scenario: 所有源均失败

- **WHEN** 所有新闻源均无法获取数据
- **THEN** 系统 SHALL 发送一封错误通知邮件给用户，告知"今日新闻采集失败"，并终止流水线

### Requirement: 新闻初筛去重

系统 SHALL 对多源采集的新闻进行去重和关键词初筛，将候选集控制在 100 条以内。

去重规则：
- 标题相似度 > 80% 视为重复
- 同源同日同标题视为重复
- 保留来源权威性更高的版本

#### Scenario: 同一新闻被多个源报道

- **WHEN** 新华社和人民网报道了同一事件，标题高度相似
- **THEN** 系统 SHALL 仅保留其中一条（优先保留权威性更高或内容更完整的源）

#### Scenario: 关键词初筛

- **WHEN** 采集到 200 条昨日新闻
- **THEN** 系统 SHALL 过滤掉与科技/电力/半导体/新能源/芯片/政策/宏观明显无关的新闻，将候选集减少到 100 条以内

### Requirement: 源优先级配置

系统 SHALL 支持通过配置文件定义新闻源列表和优先级，无需修改代码即可增减源。

#### Scenario: 添加新新闻源

- **WHEN** 在配置文件中添加新的 RSS URL 或 API 源
- **THEN** 下次运行时系统 SHALL 自动包含新源的数据
