# 每日行业动态日报

每天早上 8:30 前，为你推送一份由 AI 精选和解读的行业新闻日报。

聚焦科技、电力、半导体、新能源赛道，从官方权威媒体采集昨日重要新闻，由 DeepSeek AI 进行筛选和深度解读，帮助培养对行业大方向的长期感觉。

## 工作原理

```
官方媒体源 (NewsAPI + RSS)
    → 去重 + 关键词初筛
    → DeepSeek AI 精选 Top 10
    → DeepSeek AI 逐条深度解读
    → HTML 邮件日报
    → QQ 邮箱投递
```

## 项目结构

```
├── .github/workflows/daily-briefing.yml   # GitHub Actions 定时工作流
├── src/
│   ├── main.py                            # 流水线主入口
│   ├── collectors/
│   │   ├── newsapi.py                     # NewsAPI 采集
│   │   ├── rss.py                         # RSS 采集
│   │   └── dedup.py                       # 去重 + 关键词初筛
│   ├── ai/
│   │   ├── client.py                      # DeepSeek API 客户端
│   │   ├── filter.py                      # AI 筛选排序
│   │   └── interpret.py                   # AI 深度解读
│   ├── template/
│   │   ├── daily_report.html              # Jinja2 HTML 模板
│   │   └── render.py                      # 日报渲染
│   └── delivery/
│       └── email_sender.py                # QQ 邮箱 SMTP 发送
├── tests/                                 # 单元测试
├── requirements.txt
├── .env.example
└── README.md
```

## 配置指南

### 1. 获取 API Keys

- **NewsAPI**: 注册 https://newsapi.org/register，获取免费 API Key（100 req/day）
- **DeepSeek API**: 注册 https://platform.deepseek.com/，获取 API Key
- **QQ 邮箱授权码**: QQ 邮箱 → 设置 → 账户 → POP3/SMTP 服务 → 生成授权码

### 2. 配置 GitHub Secrets

在仓库 Settings → Secrets and variables → Actions 中添加：

| Secret | 说明 |
|--------|------|
| `NEWSAPI_KEY` | NewsAPI 的 API Key |
| `DEEPSEEK_API_KEY` | DeepSeek API Key |
| `QQ_SMTP_USER` | QQ 邮箱地址（如 `123456@qq.com`） |
| `QQ_SMTP_PASS` | QQ 邮箱 SMTP 授权码 |
| `RECIPIENT_EMAIL` | 收件人邮箱 |

### 3. 本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的密钥

# 运行
python -m src.main

# 指定日期
python -m src.main --date 2026-05-31

# 跳过 AI（仅采集+规则排序）
python -m src.main --skip-ai
```

### 4. 定时推送

GitHub Actions workflow 已配置为每天 UTC 22:00（北京时间 6:00）自动执行，预计 8:30 前邮件送达。

如需手动触发：
- 进入 Actions → Daily News Briefing → Run workflow
- 可指定日期参数和是否跳过 AI

## 测试

```bash
pytest tests/ -v
```

## 降级策略

系统设计了多层降级确保每天都有日报送达：

| 失败场景 | 降级行为 |
|----------|----------|
| NewsAPI 不可用 | 仅使用 RSS 采集结果 |
| DeepSeek API 不可用 | 规则排序 + 纯摘要模式 |
| 部分解读失败 | 失败条目用占位文本，其余正常 |
| HTML 渲染失败 | 降级为纯文本邮件 |
| SMTP 发送失败 | 重试 3 次，最终输出到日志 |

## 免责声明

本日报仅供行业研究参考，不构成投资建议。
