"""采集编排器——遍历所有站点爬虫，顺序采集并汇总结果"""

import logging
import time
from datetime import datetime, timedelta

from src.collectors.xinhuanet import XinhuanetScraper
from src.collectors.people import PeopleScraper
from src.collectors.stdaily import StdailyScraper
from src.collectors.yicai import YicaiScraper
from src.collectors.cctv import CctvScraper

logger = logging.getLogger(__name__)

SCRAPERS = [
    XinhuanetScraper(),
    PeopleScraper(),
    StdailyScraper(),
    YicaiScraper(),
    CctvScraper(),
]

REQUEST_INTERVAL = 2  # 秒


def collect_all(target_date: str | None = None) -> list[dict]:
    """遍历所有爬虫实例，顺序采集指定日期新闻。

    Args:
        target_date: 目标日期 YYYY-MM-DD，默认昨日

    Returns:
        汇总的新闻列表，每条含 title/description/source_name/published_at/url/weight
    """
    if target_date is None:
        target_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    logger.info(f"开始采集 {target_date} 的新闻，共 {len(SCRAPERS)} 个站点")

    all_articles: list[dict] = []
    success_count = 0
    fail_count = 0

    for i, scraper in enumerate(SCRAPERS):
        if i > 0:
            time.sleep(REQUEST_INTERVAL)

        try:
            articles = scraper.scrape(target_date)
            all_articles.extend(articles)
            success_count += 1
            logger.info(f"  {scraper.source_name}: 成功 {len(articles)} 条")
        except Exception as e:
            fail_count += 1
            logger.warning(f"  {scraper.source_name}: 失败 — {e}")

    logger.info(
        f"采集完成: {success_count}/{len(SCRAPERS)} 站点成功, "
        f"共 {len(all_articles)} 条新闻 ({target_date})"
    )

    if fail_count == len(SCRAPERS):
        logger.error("所有站点均采集失败!")

    return all_articles
