"""去重与初筛逻辑测试"""

import pytest
from src.collectors.dedup import (
    collect_and_preprocess,
    deduplicate,
    keyword_filter,
    title_similarity,
)


class TestTitleSimilarity:
    def test_identical_titles(self):
        assert title_similarity("科技新闻", "科技新闻") == 1.0

    def test_different_titles(self):
        assert title_similarity("科技新闻", "体育赛事") < 0.3

    def test_similar_titles_above_threshold(self):
        s = title_similarity(
            "台积电宣布 2nm 工艺量产突破",
            "台积电宣布 2nm 工艺实现量产突破",
        )
        assert s > 0.7


class TestDeduplicate:
    def test_removes_duplicates(self):
        articles = [
            {"title": "重大科技突破", "weight": 10},
            {"title": "重大科技突破", "weight": 5},
            {"title": "其他新闻", "weight": 8},
        ]
        result = deduplicate(articles)
        assert len(result) == 2
        # 应保留权重更高的版本
        assert result[0]["weight"] == 10

    def test_empty_input(self):
        assert deduplicate([]) == []

    def test_no_duplicates(self):
        articles = [
            {"title": "新闻A", "weight": 10},
            {"title": "新闻B", "weight": 8},
            {"title": "新闻C", "weight": 9},
        ]
        result = deduplicate(articles)
        assert len(result) == 3


class TestKeywordFilter:
    def test_filters_irrelevant(self):
        articles = [
            {"title": "足球比赛精彩纷呈", "description": "体育新闻"},
            {"title": "半导体产业迎来新政", "description": "科技"},
            {"title": "明星演唱会门票售罄", "description": "娱乐"},
        ]
        result = keyword_filter(articles)
        # 只有半导体那条应该留下
        assert len(result) == 1
        assert "半导体" in result[0]["title"]

    def test_respects_max_results(self):
        articles = [
            {"title": f"科技新闻 {i}", "description": "科技进展"}
            for i in range(200)
        ]
        result = keyword_filter(articles, max_results=50)
        assert len(result) <= 50

    def test_scores_by_keyword_matches(self):
        articles = [
            {"title": "新能源光伏储能电池", "description": ""},
            {"title": "科技", "description": ""},
        ]
        result = keyword_filter(articles)
        # 多关键词匹配的新闻排在前面
        assert result[0]["title"] == "新能源光伏储能电池"


class TestCollectAndPreprocess:
    def test_integration(self):
        articles = [
            {
                "title": "科技部发布人工智能发展规划",
                "description": "重大政策",
                "source_name": "新华社",
                "weight": 10,
            },
            {
                "title": "足球联赛决赛结果",
                "description": "体育新闻",
                "source_name": "体育报",
                "weight": 3,
            },
            {
                "title": "科技部发布人工智能发展规划",
                "description": "政策解读",
                "source_name": "人民网",
                "weight": 10,
            },
        ]
        result = collect_and_preprocess(articles)
        # 去重后保留权威性高的，过滤掉体育
        assert len(result) >= 1
        titles = [a["title"] for a in result]
        assert "科技部发布人工智能发展规划" in titles
        assert "足球联赛决赛结果" not in titles
