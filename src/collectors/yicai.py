"""第一财经爬虫 — 从嵌入 JSON 提取新闻数据"""

import json
import logging
import re
from urllib.parse import urljoin

import requests

from src.collectors.base import BaseScraper, HEADERS

logger = logging.getLogger(__name__)

NEWS_URL = "https://www.yicai.com/news/"


class YicaiScraper(BaseScraper):
    source_name = "第一财经"
    base_url = NEWS_URL
    weight = 8

    def scrape(self, target_date: str | None = None) -> list[dict]:
        target_date = self._default_date(target_date)
        logger.info(f"第一财经: 开始采集 {target_date} 的新闻...")

        try:
            json_data = self._fetch_json()
        except Exception as e:
            logger.warning(f"第一财经: 数据获取失败: {e}")
            return []

        articles: list[dict] = []
        seen_urls: set[str] = set()

        for item in json_data:
            pub_raw = item.get("CreateDate", "") or item.get("pubDate", "")
            if not pub_raw:
                continue
            pub_date = pub_raw[:10]
            if pub_date != target_date:
                continue

            title = (item.get("NewsTitle") or "").strip()
            if not title or len(title) < 5:
                continue

            path = item.get("url") or item.get("NewsUrl") or ""
            full_url = urljoin(self.base_url, path)
            if full_url in seen_urls:
                continue
            seen_urls.add(full_url)

            description = (item.get("NewsNotes") or "").strip()
            if not description:
                description = (item.get("NewsSource") or "").strip()

            articles.append({
                "title": title,
                "description": description,
                "source_name": self.source_name,
                "published_at": pub_date,
                "url": full_url,
                "weight": self.weight,
            })

        logger.info(f"第一财经: 匹配 {len(articles)} 条")
        return articles

    def _fetch_json(self) -> list[dict]:
        resp = requests.get(self.base_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding or "utf-8"
        text = resp.text

        marker = '[{"AppCode"'
        start = text.find(marker)
        if start < 0:
            logger.warning("第一财经: 未找到嵌入 JSON 数据")
            return []

        depth = 1
        end = start + 2
        for i in range(start + 2, min(start + 500000, len(text))):
            if text[i:i+2] == '[{':
                depth += 1
            elif text[i:i+2] == '}]':
                depth -= 1
                if depth == 0:
                    end = i + 2
                    break

        return json.loads(text[start:end])
