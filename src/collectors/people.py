"""人民网财经频道爬虫 — URL 含 /YYYY/MMDD/"""

import logging
from urllib.parse import urljoin

from src.collectors.base import BaseScraper, extract_date_from_url

logger = logging.getLogger(__name__)

FINANCE_URL = "http://finance.people.com.cn/"


class PeopleScraper(BaseScraper):
    source_name = "人民网-财经"
    base_url = FINANCE_URL
    weight = 10

    def scrape(self, target_date: str | None = None) -> list[dict]:
        target_date = self._default_date(target_date)
        logger.info(f"人民网财经频道: 开始采集 {target_date} 的新闻...")

        try:
            soup = self._fetch(self.base_url)
        except Exception as e:
            logger.warning(f"人民网财经频道: 请求失败: {e}")
            return []

        articles: list[dict] = []
        seen_urls: set[str] = set()

        # 人民网新闻链接格式: /n1/YYYY/MMDD/cXXXX-XXXXXXXX.html
        for a_tag in soup.select("a[href]"):
            href = a_tag.get("href", "").strip()
            if not href:
                continue

            # 人民网特有格式: /n1/YYYY/MMDD/...
            if "/n1/" not in href:
                continue

            date_match = extract_date_from_url(href)
            if date_match is None or date_match != target_date:
                continue

            title = a_tag.get_text(strip=True)
            if not title or len(title) < 5:
                continue

            full_url = urljoin(self.base_url, href)
            if full_url in seen_urls:
                continue
            seen_urls.add(full_url)

            description = self._extract_description(a_tag)

            articles.append({
                "title": title,
                "description": description,
                "source_name": self.source_name,
                "published_at": date_match,
                "url": full_url,
                "weight": self.weight,
            })

        logger.info(f"人民网财经频道: 匹配 {len(articles)} 条")
        return articles

    def _extract_description(self, a_tag) -> str:
        parent = a_tag.find_parent("li") or a_tag.find_parent("div")
        if parent:
            desc_elem = parent.find("p") or parent.find("em")
            if desc_elem:
                return desc_elem.get_text(strip=True)
        return ""
