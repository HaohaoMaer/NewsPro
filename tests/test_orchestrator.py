"""采集编排器测试"""

from unittest.mock import patch

from src.collectors.orchestrator import collect_all


TARGET_DATE = "2026-05-31"

MOCK_ARTICLES_SITE1 = [
    {
        "title": "新华网测试新闻",
        "description": "摘要",
        "source_name": "新华网-科技",
        "published_at": TARGET_DATE,
        "url": "https://www.xinhuanet.com/20260531/test.html",
        "weight": 10,
    }
]

MOCK_ARTICLES_SITE2 = [
    {
        "title": "人民网测试新闻",
        "description": "摘要",
        "source_name": "人民网-财经",
        "published_at": TARGET_DATE,
        "url": "http://finance.people.com.cn/n1/2026/0531/test.html",
        "weight": 10,
    }
]


def test_collect_all_aggregates_results():
    with patch(
        "src.collectors.orchestrator.XinhuanetScraper.scrape",
        return_value=MOCK_ARTICLES_SITE1,
    ), patch(
        "src.collectors.orchestrator.PeopleScraper.scrape",
        return_value=MOCK_ARTICLES_SITE2,
    ), patch(
        "src.collectors.orchestrator.StdailyScraper.scrape",
        return_value=[],
    ), patch(
        "src.collectors.orchestrator.YicaiScraper.scrape",
        return_value=[],
    ), patch(
        "src.collectors.orchestrator.CctvScraper.scrape",
        return_value=[],
    ), patch(
        "src.collectors.orchestrator.time.sleep", return_value=None
    ):
        result = collect_all(TARGET_DATE)

    assert len(result) == 2
    sources = [a["source_name"] for a in result]
    assert "新华网-科技" in sources
    assert "人民网-财经" in sources


def test_collect_all_single_site_failure():
    """单站失败，其余正常采集"""
    with patch(
        "src.collectors.orchestrator.XinhuanetScraper.scrape",
        side_effect=Exception("HTTP 500"),
    ), patch(
        "src.collectors.orchestrator.PeopleScraper.scrape",
        return_value=MOCK_ARTICLES_SITE2,
    ), patch(
        "src.collectors.orchestrator.StdailyScraper.scrape",
        return_value=[],
    ), patch(
        "src.collectors.orchestrator.YicaiScraper.scrape",
        return_value=[],
    ), patch(
        "src.collectors.orchestrator.CctvScraper.scrape",
        return_value=[],
    ), patch(
        "src.collectors.orchestrator.time.sleep", return_value=None
    ):
        result = collect_all(TARGET_DATE)

    assert len(result) == 1
    assert result[0]["source_name"] == "人民网-财经"


def test_collect_all_all_failures():
    """全部站点失败，应返回空列表"""
    with patch(
        "src.collectors.orchestrator.XinhuanetScraper.scrape",
        side_effect=Exception("Connection timeout"),
    ), patch(
        "src.collectors.orchestrator.PeopleScraper.scrape",
        side_effect=Exception("DNS error"),
    ), patch(
        "src.collectors.orchestrator.StdailyScraper.scrape",
        side_effect=Exception("403 Forbidden"),
    ), patch(
        "src.collectors.orchestrator.YicaiScraper.scrape",
        side_effect=Exception("SSL error"),
    ), patch(
        "src.collectors.orchestrator.CctvScraper.scrape",
        side_effect=Exception("Timeout"),
    ), patch(
        "src.collectors.orchestrator.time.sleep", return_value=None
    ):
        result = collect_all(TARGET_DATE)

    assert result == []
