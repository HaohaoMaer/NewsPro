"""央视网新闻爬虫 — 通过 CMS JSONP 接口分页获取历史新闻"""

import json
import logging
import re
from urllib.parse import urljoin

import requests

from src.collectors.base import BaseScraper, HEADERS

logger = logging.getLogger(__name__)

CMS_API = "https://news.cctv.com/2019/07/gaiban/cmsdatainterface/page/news_{page}.jsonp"
BASE_URL = "https://news.cctv.com/"
MAX_PAGES = 15


class CctvScraper(BaseScraper):
    source_name = "央视网-新闻"
    base_url = BASE_URL
    weight = 9

    def scrape(self, target_date: str | None = None) -> list[dict]:
        target_date = self._default_date(target_date)
        logger.info(f"央视网新闻: 开始采集 {target_date} 的新闻...")

        articles: list[dict] = []
        seen_ids: set[str] = set()

        for page in range(1, MAX_PAGES + 1):
            items = self._fetch_page(page)
            if not items:
                break

            page_matched = 0
            earliest_date = None

            for item in items:
                focus_date = item.get("focus_date", "")
                if not focus_date:
                    continue

                # 追踪该页最早日期用于判断是否继续翻页
                date_prefix = focus_date[:10]
                if earliest_date is None or date_prefix < earliest_date:
                    earliest_date = date_prefix

                if date_prefix != target_date:
                    continue

                article_id = item.get("id", "")
                if article_id in seen_ids:
                    continue
                seen_ids.add(article_id)

                title = (item.get("title") or "").strip()
                if not title or len(title) < 5:
                    continue

                url = item.get("url", "")
                if not url:
                    continue

                full_url = urljoin(self.base_url, url)
                description = (item.get("brief") or "").strip()

                page_matched += 1
                articles.append({
                    "title": title,
                    "description": description,
                    "source_name": self.source_name,
                    "published_at": target_date,
                    "url": full_url,
                    "weight": self.weight,
                })

            logger.info(f"  Page {page}: {len(items)} 条, 匹配 {page_matched} 条")

            # 如果该页最早日期已早于目标日期，无需继续翻页
            if earliest_date and earliest_date < target_date:
                break

        logger.info(f"央视网新闻: 匹配 {len(articles)} 条")
        return articles

    def _fetch_page(self, page: int) -> list[dict]:
        try:
            resp = requests.get(CMS_API.format(page=page), headers=HEADERS, timeout=15)
            resp.raise_for_status()
        except Exception as e:
            logger.warning(f"央视网新闻: 第 {page} 页请求失败: {e}")
            return []

        text = resp.text
        if text.startswith("/*"):
            text = text.split("\n", 1)[1]

        start = text.find("(")
        end = text.rfind(")")
        if start < 0 or end <= start:
            return []

        try:
            data = json.loads(text[start + 1:end])
        except json.JSONDecodeError:
            return []

        # 数据可能在 data.list 或直接在 data 下面
        if isinstance(data, dict):
            items = data.get("data", data).get("list", [])
            if not isinstance(items, list):
                for v in data.values():
                    if isinstance(v, list) and len(v) > 0:
                        items = v
                        break
            return items

        return []
