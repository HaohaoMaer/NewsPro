"""站点爬虫单元测试（mock HTTP 响应，验证解析逻辑）"""

from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup

from src.collectors.xinhuanet import XinhuanetScraper
from src.collectors.people import PeopleScraper
from src.collectors.stdaily import StdailyScraper
from src.collectors.yicai import YicaiScraper
from src.collectors.cctv import CctvScraper


TARGET_DATE = "2026-05-31"


def _mock_soup(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


# ─── 新华网科技频道 ───────────────────────────────────────────

XINHUA_HTML = """
<html><body>
<ul class="news-list">
  <li><a href="https://www.xinhuanet.com/20260531/abc123.html">新华网测试新闻标题一</a><p>这是测试摘要一</p></li>
  <li><a href="https://www.xinhuanet.com/tech/20260530/old.html">昨日以前的新闻</a><p>过期新闻</p></li>
  <li><a href="https://www.xinhuanet.com/20260531/def456.html">新华网测试新闻标题二</a></li>
</ul>
</body></html>
"""


def test_xinhuanet_filters_by_date():
    scraper = XinhuanetScraper()
    with patch.object(scraper, "_fetch", return_value=_mock_soup(XINHUA_HTML)):
        result = scraper.scrape(TARGET_DATE)
    assert len(result) == 2
    assert all(a["published_at"] == TARGET_DATE for a in result)
    assert all(a["source_name"] == "新华网-科技" for a in result)
    assert result[0]["weight"] == 10
    titles = [a["title"] for a in result]
    assert "新华网测试新闻标题一" in titles
    assert "昨日以前的新闻" not in titles


# ─── 人民网财经频道 ───────────────────────────────────────────

PEOPLE_HTML = """
<html><body>
<div class="news">
  <ul>
    <li><a href="http://finance.people.com.cn/n1/2026/0531/c1004-12345678.html">人民网财经政策解读标题</a><p>财经摘要内容</p></li>
    <li><a href="http://finance.people.com.cn/n1/2026/0530/c1004-87654321.html">旧新闻不应出现</a></li>
  </ul>
</div>
</body></html>
"""


def test_people_filters_by_date():
    scraper = PeopleScraper()
    with patch.object(scraper, "_fetch", return_value=_mock_soup(PEOPLE_HTML)):
        result = scraper.scrape(TARGET_DATE)
    assert len(result) == 1
    assert result[0]["published_at"] == TARGET_DATE
    assert result[0]["source_name"] == "人民网-财经"
    assert result[0]["weight"] == 10
    assert "人民网财经政策解读标题" in result[0]["title"]


# ─── 科技日报 ─────────────────────────────────────────────────

STDAILY_HTML = """
<html><body>
<div class="list">
  <ul>
    <li><a href="https://www.stdaily.com/web/2026-05/31/content_12345.html">科技日报技术突破新闻</a><p>技术详情摘要</p></li>
    <li><a href="https://www.stdaily.com/web/2026-05/30/content_67890.html">前一天的新闻</a></li>
    <li><a href="https://www.stdaily.com/index.html">无日期链接应跳过</a></li>
  </ul>
</div>
</body></html>
"""


def test_stdaily_filters_by_date():
    scraper = StdailyScraper()
    with patch.object(scraper, "_fetch", return_value=_mock_soup(STDAILY_HTML)):
        result = scraper.scrape(TARGET_DATE)
    assert len(result) == 1
    assert result[0]["published_at"] == TARGET_DATE
    assert result[0]["source_name"] == "科技日报"
    assert result[0]["weight"] == 9


# ─── 第一财经 ─────────────────────────────────────────────────

YICAI_JSON = [
    {
        "CreateDate": "2026-05-31T15:30:00",
        "NewsTitle": "第一财经产业分析标题",
        "NewsNotes": "产业分析摘要",
        "url": "/news/10234567.html",
    },
    {
        "CreateDate": "2026-05-30T10:00:00",
        "NewsTitle": "旧新闻标题",
        "NewsNotes": "",
        "url": "/news/10234568.html",
    },
]


def test_yicai_extracts_date_from_json():
    scraper = YicaiScraper()
    with patch.object(scraper, "_fetch_json", return_value=YICAI_JSON):
        result = scraper.scrape(TARGET_DATE)
    assert len(result) == 1
    assert result[0]["published_at"] == TARGET_DATE
    assert result[0]["source_name"] == "第一财经"
    assert result[0]["weight"] == 8
    assert "产业分析标题" in result[0]["title"]


# ─── 央视网新闻 ───────────────────────────────────────────────

CCTV_JSON = [
    {
        "id": "ARTIabc123",
        "title": "央视网新闻报道标题",
        "focus_date": "2026-05-31 14:30:00",
        "url": "/2026/05/31/VIDEabc123.shtml",
        "brief": "新闻摘要内容",
    },
    {
        "id": "ARTIdef456",
        "title": "旧央视网新闻",
        "focus_date": "2026-05-30 10:00:00",
        "url": "/2026/05/30/VIDEdef456.shtml",
        "brief": "",
    },
    {
        "id": "ARTIghi789",
        "title": "央视网第二篇新闻",
        "focus_date": "2026-05-31 16:00:00",
        "url": "/2026/05/31/ARTIghi789.shtml",
        "brief": "新闻摘要",
    },
]


def test_cctv_filters_by_date():
    scraper = CctvScraper()
    with patch.object(scraper, "_fetch_page", return_value=CCTV_JSON):
        result = scraper.scrape(TARGET_DATE)
    assert len(result) == 2
    assert all(a["published_at"] == TARGET_DATE for a in result)
    assert all(a["source_name"] == "央视网-新闻" for a in result)
    assert all(a["weight"] == 9 for a in result)


# ─── 降级场景：请求失败 ──────────────────────────────────────


def test_scraper_handles_request_failure():
    scraper = XinhuanetScraper()
    with patch.object(scraper, "_fetch", side_effect=Exception("Connection timeout")):
        result = scraper.scrape(TARGET_DATE)
    assert result == []


# ─── 空结果 ──────────────────────────────────────────────────


def test_scraper_handles_empty_page():
    html = "<html><body><p>暂无新闻</p></body></html>"
    scraper = PeopleScraper()
    with patch.object(scraper, "_fetch", return_value=_mock_soup(html)):
        result = scraper.scrape(TARGET_DATE)
    assert result == []


# ─── 结果格式验证 ─────────────────────────────────────────────


def test_result_dict_format():
    scraper = XinhuanetScraper()
    with patch.object(scraper, "_fetch", return_value=_mock_soup(XINHUA_HTML)):
        result = scraper.scrape(TARGET_DATE)
    for article in result:
        assert set(article.keys()) == {
            "title", "description", "source_name",
            "published_at", "url", "weight",
        }
        assert isinstance(article["title"], str)
        assert isinstance(article["url"], str)
        assert isinstance(article["weight"], int)
