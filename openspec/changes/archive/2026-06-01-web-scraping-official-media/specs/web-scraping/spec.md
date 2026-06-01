## ADDED Requirements

### Requirement: 多站点爬取

系统 SHALL 从至少 5 个大陆官方媒体网站采集指定日期的新闻列表，每个站点独立实现。

目标站点：
- 新华网科技频道 (xinhuanet.com/tech)
- 人民网财经频道 (finance.people.com.cn)
- 科技日报 (stdaily.com)
- 第一财经 (yicai.com)
- 央视网新闻 (news.cctv.com)

#### Scenario: 所有站点正常采集

- **WHEN** 对 5 个站点依次发起 HTTP GET 请求，目标日期为 2026-05-31
- **THEN** 每个站点返回该日期的新闻列表，总计不少于 30 条（去重前）

#### Scenario: 单个站点请求失败

- **WHEN** 某站点 HTTP 请求超时或返回非 200 状态码
- **THEN** 系统 SHALL 记录警告日志，跳过该站点，继续采集其余站点

#### Scenario: 所有站点均失败

- **WHEN** 全部 5 个站点均无法获取数据
- **THEN** 系统 SHALL 发送错误通知邮件，终止流水线

### Requirement: 日期精准过滤

系统 SHALL 从每条新闻的 URL 或页面元素中提取发布日期，仅保留与目标日期精确匹配的条目。

日期提取优先级：
1. URL 路径中的日期（如 `/20260530/`）
2. 页面列表项中的日期标签（如 `<span class="date">2026-05-31</span>`）
3. 若均无法提取，默认归类为当日

#### Scenario: URL 含日期

- **WHEN** 人民网财经频道新闻链接为 `/n1/2026/0531/c1004-40730000.html`
- **THEN** 解析出的日期为 2026-05-31

#### Scenario: 日期不匹配被过滤

- **WHEN** 目标日期为 2026-05-31，某条新闻 URL 中日期为 20260530
- **THEN** 该条新闻被跳过，不纳入采集结果

#### Scenario: 无法提取日期的条目

- **WHEN** 某条新闻的 URL 和页面元素均无法提取日期
- **THEN** 该条目 SHALL 被归类为当日（与 target_date 匹配，予以保留）

### Requirement: 请求频率控制

系统 SHALL 在每个站点请求之间保持不少于 2 秒的间隔。

#### Scenario: 顺序请求带间隔

- **WHEN** 依次请求 5 个站点
- **THEN** 每次请求之间间隔 ≥ 2 秒，总请求时长约 10-15 秒

### Requirement: 数据格式兼容

每个站点的爬取结果 SHALL 输出统一的数据格式，与现有去重和 AI 模块兼容。

格式：`{title, description, source_name, published_at, url, weight}`

#### Scenario: 输出格式一致

- **WHEN** 新华网和第一财经分别完成爬取
- **THEN** 两者输出完全相同的 dict 结构，可直接合并后传给去重模块
