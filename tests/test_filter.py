"""AI 筛选降级策略测试"""

from src.ai.filter import parse_filter_response, rule_based_filter


class TestParseFilterResponse:
    def test_valid_json(self):
        text = '[{"rank": 1, "title": "测试", "category": "科技"}]'
        result = parse_filter_response(text)
        assert len(result) == 1
        assert result[0]["title"] == "测试"

    def test_json_with_markdown_wrapper(self):
        text = '```json\n[{"rank": 1, "title": "测试"}]\n```'
        result = parse_filter_response(text)
        assert len(result) == 1

    def test_invalid_json(self):
        text = "这不是有效的 JSON"
        result = parse_filter_response(text)
        assert result == []

    def test_empty_string(self):
        assert parse_filter_response("") == []


class TestRuleBasedFilter:
    def test_sorts_by_weight_and_keyword_score(self):
        articles = [
            {
                "title": "低权重低匹配",
                "weight": 1,
                "_keyword_score": 0,
                "source_name": "test",
            },
            {
                "title": "高权重高匹配",
                "weight": 10,
                "_keyword_score": 5,
                "source_name": "test",
            },
            {
                "title": "中权重中匹配",
                "weight": 5,
                "_keyword_score": 3,
                "source_name": "test",
            },
        ]
        result = rule_based_filter(articles, top_n=2)
        assert len(result) == 2
        assert result[0]["title"] == "高权重高匹配"
        assert result[1]["title"] == "中权重中匹配"

    def test_empty_input(self):
        assert rule_based_filter([]) == []

    def test_respects_top_n(self):
        articles = [
            {"title": f"新闻{i}", "weight": i, "_keyword_score": 0}
            for i in range(20)
        ]
        result = rule_based_filter(articles, top_n=5)
        assert len(result) == 5
