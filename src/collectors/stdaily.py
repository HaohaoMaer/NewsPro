"""科技日报爬虫 — URL 含 /YYYY-MM/DD/"""

import logging
from urllib.parse import urljoin

from src.collectors.base import BaseScraper, extract_date_from_url

logger = logging.getLogger(__name__)

DAILY_URL = "https://www.stdaily.com/"


class StdailyScraper(BaseScraper):
    source_name = "科技日报"
    base_url = DAILY_URL
    weight = 9

    def scrape(self, target_date: str | None = None) -> list[dict]:
        target_date = self._default_date(target_date)
        logger.info(f"科技日报: 开始采集 {target_date} 的新闻...")

        try:
            soup = self._fetch(self.base_url)
        except Exception as e:
            logger.warning(f"科技日报: 请求失败: {e}")
            return []

        articles: list[dict] = []
        seen_urls: set[str] = set()

        # 科技日报链接格式: /web/YYYY-MM/DD/content_XXXX.html
        for a_tag in soup.select("a[href]"):
            href = a_tag.get("href", "").strip()
            if not href:
                continue

            if "/web/" not in href:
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

        logger.info(f"科技日报: 匹配 {len(articles)} 条")
        return articles

    def _extract_description(self, a_tag) -> str:
        parent = a_tag.find_parent("li") or a_tag.find_parent("div")
        if parent:
            desc_elem = parent.find("p") or parent.find("span")
            if desc_elem:
                return desc_elem.get_text(strip=True)
        return ""
