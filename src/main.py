"""每日行业动态日报流水线入口"""

import argparse
import logging
import sys
from datetime import datetime, timedelta

from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description="每日行业动态日报生成工具")
    parser.add_argument(
        "--date",
        type=str,
        default=None,
        help="指定采集日期 YYYY-MM-DD，默认为昨日",
    )
    parser.add_argument(
        "--skip-ai",
        action="store_true",
        help="跳过 AI 步骤，仅采集并规则排序",
    )
    return parser.parse_args()


def main():
    load_dotenv()
    args = parse_args()

    target_date = args.date or (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    logger.info(f"开始生成 {target_date} 的日报...")

    # 1. 新闻采集
    from src.collectors.orchestrator import collect_all
    from src.collectors.dedup import collect_and_preprocess

    logger.info("=" * 40 + " 步骤1: 新闻采集 " + "=" * 40)
    scraped_articles = collect_all(target_date)
    candidates = collect_and_preprocess(scraped_articles)

    if not candidates:
        logger.error("无可用新闻数据，流水线终止")
        sys.exit(1)

    # 2. AI 筛选
    from src.ai.filter import select_top_news

    logger.info("=" * 40 + " 步骤2: AI 筛选 " + "=" * 40)
    top_news, filter_degraded = select_top_news(candidates, skip_ai=args.skip_ai)

    if not top_news:
        logger.error("新闻筛选结果为空，流水线终止")
        sys.exit(1)

    # 3. AI 解读
    from src.ai.interpret import interpret_all

    logger.info("=" * 40 + " 步骤3: AI 解读 " + "=" * 40)
    interpreted, interpret_degraded = interpret_all(top_news, skip_ai=args.skip_ai)

    # 4. 渲染日报
    from src.template.render import render

    logger.info("=" * 40 + " 步骤4: 渲染日报 " + "=" * 40)
    is_degraded = filter_degraded or interpret_degraded
    html_content, plain_text = render(interpreted, target_date, is_degraded)

    # 5. 邮件发送
    from src.delivery.email_sender import send_daily_report

    logger.info("=" * 40 + " 步骤5: 邮件发送 " + "=" * 40)
    success = send_daily_report(html_content, plain_text, target_date)

    if success:
        logger.info("日报投递成功!")
    else:
        logger.error("邮件发送失败，请检查 SMTP 配置")
        sys.exit(1)


if __name__ == "__main__":
    main()
