"""基础爬虫抽象类及通用工具函数"""

import logging
import re
from abc import ABC, abstractmethod
from datetime import datetime, timedelta

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate",
}


class BaseScraper(ABC):
    """站点爬虫抽象基类"""

    source_name: str
    base_url: str
    weight: int

    @abstractmethod
    def scrape(self, target_date: str) -> list[dict]:
        """采集指定日期的新闻，返回统一格式的新闻列表"""
        ...

    def _fetch(self, url: str, timeout: int = 15) -> BeautifulSoup | None:
        """获取并解析 HTML 页面"""
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding or "utf-8"
        return BeautifulSoup(resp.text, "lxml")

    def _yesterday(self) -> str:
        return (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    def _default_date(self, target_date: str | None) -> str:
        return target_date or self._yesterday()


def extract_date_from_url(url: str) -> str | None:
    """从 URL 中提取日期，支持多种格式，返回 YYYY-MM-DD。

    支持的 URL 日期格式：
    - /20260530/           → YYYYMMDD
    - /n1/2026/0601/       → YYYY/MMDD (人民网)
    - /2026-06/01/         → YYYY-MM/DD (科技日报)
    - /2026/06/01/         → YYYY/MM/DD (央视网)
    """
    # YYYYMMDD (e.g. /20260530/)
    m = re.search(r"/(\d{4})(\d{2})(\d{2})/", url)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}"

    # YYYY-MM/DD (e.g. /2026-06/01/)
    m = re.search(r"/(\d{4})-(\d{2})/(\d{2})/", url)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}"

    # YYYY/MMDD (e.g. /n1/2026/0601/)
    m = re.search(r"/(\d{4})/(\d{2})(\d{2})/", url)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}"

    # YYYY/MM/DD (e.g. /2026/06/01/)
    m = re.search(r"/(\d{4})/(\d{2})/(\d{2})/", url)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}"

    return None


def extract_date_from_text(text: str) -> str | None:
    """从文本中提取 YYYY-MM-DD 或 YYYY.MM.DD 格式日期"""
    m = re.search(r"(\d{4})[-.](\d{2})[-.](\d{2})", text)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}"
    return None


def format_to_yyyymmdd(date_str: str) -> str:
    """将 YYYY-MM-DD 转为 YYYYMMDD"""
    return date_str.replace("-", "")


def format_to_url_date(date_str: str, fmt: str) -> str:
    """将 YYYY-MM-DD 转为指定格式

    fmt 可含 YYYY, MM, DD 占位符以及字面量（如 /, -）
    """
    parts = date_str.split("-")
    if len(parts) != 3:
        return date_str
    return fmt.replace("YYYY", parts[0]).replace("MM", parts[1]).replace("DD", parts[2])
