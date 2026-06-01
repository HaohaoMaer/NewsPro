"""新华网科技频道爬虫 — URL 含 YYYYMMDD"""

import logging
from urllib.parse import urljoin

from src.collectors.base import BaseScraper, extract_date_from_url

logger = logging.getLogger(__name__)

TECH_URLS = [
    "https://www.news.cn/tech/",
    "https://www.xinhuanet.com/tech/",
]


class XinhuanetScraper(BaseScraper):
    source_name = "新华网-科技"
    base_url = TECH_URLS[0]
    weight = 10

    def scrape(self, target_date: str | None = None) -> list[dict]:
        target_date = self._default_date(target_date)
        logger.info(f"新华网科技频道: 开始采集 {target_date} 的新闻...")

        soup = None
        for url in TECH_URLS:
            try:
                soup = self._fetch(url)
                self.base_url = url
                break
            except Exception as e:
                logger.warning(f"新华网科技频道: {url} 请求失败: {e}")

        if soup is None:
            return []

        articles: list[dict] = []
        seen_urls: set[str] = set()

        for a_tag in soup.select("a[href]"):
            href = a_tag.get("href", "").strip()
            if not href:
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

        logger.info(f"新华网科技频道: 匹配 {len(articles)} 条")
        return articles

    def _extract_description(self, a_tag) -> str:
        parent = a_tag.find_parent("li") or a_tag.find_parent("div")
        if parent:
            desc_tag = parent.find("p") or parent.find(class_=lambda c: c and "desc" in str(c))
            if desc_tag:
                return desc_tag.get_text(strip=True)
        return ""
