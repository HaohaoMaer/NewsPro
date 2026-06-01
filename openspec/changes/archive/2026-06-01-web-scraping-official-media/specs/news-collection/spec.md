## MODIFIED Requirements

### Requirement: 多源新闻采集

系统 SHALL 从 5 个大陆官方媒体网站通过 HTTP 请求 + HTML 解析方式采集指定日期新闻，每个站点独立实现，单站失败不影响全局。

目标站点及权威性权重：
- 新华网科技频道（weight 10）：科技产业政策、技术动态
- 人民网财经频道（weight 10）：宏观经济、产业政策
- 科技日报（weight 9）：科技口官方媒体
- 央视网新闻（weight 9）：综合性国家级媒体
- 第一财经（weight 8）：专业财经视角的产业分析

采集流程：
1. 依次请求每个站点的列表页
2. 用 BeautifulSoup/lxml 解析 HTML，提取标题、摘要、URL、日期
3. 按目标日期过滤，仅保留匹配条目
4. 输出统一格式的新闻列表

#### Scenario: 从 5 个站点成功采集指定日期新闻

- **WHEN** 调用采集函数，指定 target_date="2026-05-31"
- **THEN** 返回该日期的新闻列表，每条包含标题、摘要、来源、发布时间、URL、权重

#### Scenario: 单个站点不可用时降级

- **WHEN** 新华网科技频道返回 HTTP 500
- **THEN** 系统 SHALL 记录警告，仅从其余 4 个站采集

#### Scenario: 所有站点均失败

- **WHEN** 全部站点均无法获取数据
- **THEN** 系统 SHALL 发送错误通知邮件，终止流水线

### Requirement: 新闻初筛去重

系统 SHALL 对多源采集的新闻进行去重和关键词初筛，将候选集控制在 100 条以内。

去重规则：
- 标题相似度 > 80% 视为重复
- 同源同日同标题视为重复
- 保留来源权威性更高的版本

#### Scenario: 同一新闻被多个源报道

- **WHEN** 新华网和人民网报道了同一事件，标题高度相似
- **THEN** 系统 SHALL 仅保留其中一条（优先保留权威性更高或内容更完整的源）

#### Scenario: 关键词初筛

- **WHEN** 采集到 200 条昨日新闻
- **THEN** 系统 SHALL 过滤掉与科技/电力/半导体/新能源/芯片/政策/宏观明显无关的新闻，将候选集减少到 100 条以内

## REMOVED Requirements

### Requirement: 从 RSS 源成功采集新闻

**Reason**: RSS 协议在国内媒体生态中已被基本废弃，新华网、人民网、央视网等官方媒体的 RSS 源均已停止更新或关闭。原来的 RSS 采集通道仅剩中国新闻网可用，无法满足多角度覆盖的需求。
**Migration**: 采集逻辑已迁移至各站点的独立爬虫模块（`src/collectors/xinhuanet.py`, `people.py`, `stdaily.py`, `yicai.py`, `cctv.py`），原 `src/collectors/rss.py` 移除。

### Requirement: RSS 源优先级配置

**Reason**: 不再使用 RSS 采集，源列表配置功能随 RSS 采集器一同移除。
**Migration**: 站点列表改为在 `src/collectors/orchestrator.py` 中管理，新增站点需添加对应的 Scraper 类并注册到编排器中。

### Requirement: NewsAPI 不可用时降级

**Reason**: NewsAPI 对大陆官方媒体的覆盖近乎为零，移除该采集通道。
**Migration**: 降级路径简化为：单站失败不阻塞 → 全站失败发送错误邮件。
