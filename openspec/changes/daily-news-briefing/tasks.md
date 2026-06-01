## 1. 项目骨架搭建

- [x] 1.1 创建项目目录结构（src/, src/collectors/, src/ai/, src/delivery/, src/template/）
- [x] 1.2 创建 requirements.txt（openai, requests, feedparser, python-dotenv, jinja2）
- [x] 1.3 创建 .env.example 模板（NEWSAPI_KEY, DEEPSEEK_API_KEY, QQ_SMTP_USER, QQ_SMTP_PASS, RECIPIENT_EMAIL）
- [x] 1.4 创建 src/main.py 流水线主入口骨架（argparse 解析，串联各模块调用）

## 2. 新闻采集模块

- [x] 2.1 实现 src/collectors/newsapi.py：调用 NewsAPI everything endpoint，获取昨日中文科技/电力/半导体相关新闻
- [x] 2.2 实现 src/collectors/rss.py：解析新华社、人民网等官方媒体 RSS 源，提取标题/摘要/时间/URL
- [x] 2.3 实现 src/collectors/dedup.py：多源新闻去重逻辑（标题相似度 > 80% 去重，优先保留权威性更高的源）
- [x] 2.4 实现关键词初筛：过滤完全无关的新闻（体育、娱乐等），控制候选集在 100 条以内

## 3. AI 筛选模块

- [x] 3.1 实现 src/ai/client.py：DeepSeek API 客户端封装（OpenAI SDK 兼容方式，含重试机制）
- [x] 3.2 实现 src/ai/filter.py：AI 筛选 prompt 模板 + 调用逻辑（50+ 条 → 10 条精选，含重要性评分、领域标签、入选理由）
- [x] 3.3 实现筛选降级策略：API 不可用时降级为规则排序（来源权威性加权 + 关键词匹配度取前 10）

## 4. AI 解读模块

- [x] 4.1 实现 src/ai/interpret.py：AI 解读 prompt 模板（角色设定 + 风格约束 + 领域知识），逐条生成 200-300 字解读
- [x] 4.2 实现解读失败处理：单条失败使用占位文本，不阻塞其他条目；全部失败降级为纯摘要模式

## 5. 日报渲染模块

- [x] 5.1 设计日报 HTML 模板（Jinja2），包含头部/分类板块/新闻卡片/尾部
- [x] 5.2 实现 src/template/render.py：根据筛选+解读结果渲染 HTML，按领域分类、重要性降序排列
- [x] 5.3 实现纯文本降级渲染：HTML 模板出错时生成纯文本版日报

## 6. 邮件投递模块

- [x] 6.1 实现 src/delivery/email_sender.py：QQ 邮箱 SMTP 发送（SSL:465），HTML + 纯文本双内容
- [x] 6.2 实现 SMTP 重试和失败处理：3 次重试，最终失败时输出到日志并标记 workflow 失败

## 7. GitHub Actions 工作流

- [x] 7.1 创建 .github/workflows/daily-briefing.yml：schedule（UTC 22:00）+ workflow_dispatch 触发
- [x] 7.2 配置 Python 环境和依赖安装步骤
- [x] 7.3 配置环境变量注入（从 GitHub Secrets 读取所有密钥）
- [x] 7.4 添加流水线步骤：采集 → 筛选 → 解读 → 渲染 → 发送

## 8. 集成测试与调试

- [x] 8.1 编写各模块的单元测试（newsapi mock, rss mock, dedup logic, filter fallback, render）
- [ ] 8.2 端到端测试：手动触发 workflow_dispatch，验证完整流程（采集中文新闻 → AI 筛选 → 解读 → 邮件到达） — *需配置 GitHub Secrets 后手动触发*
- [ ] 8.3 测试降级场景：模拟 NewsAPI 不可用、DeepSeek API 不可用、SMTP 失败等 — *需配置密钥后本地或 CI 执行*
- [x] 8.4 创建 README.md：项目说明、配置指南、本地运行方法
