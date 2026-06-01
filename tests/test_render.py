"""日报渲染测试"""

from src.template.render import (
    group_by_category,
    render_plain_text,
    _format_date_display,
)


class TestGroupByCategory:
    def test_groups_and_sorts(self):
        articles = [
            {"title": "科技2", "category": "科技", "importance_score": 3},
            {"title": "科技1", "category": "科技", "importance_score": 5},
            {"title": "电力1", "category": "电力", "importance_score": 4},
        ]
        result = group_by_category(articles)
        # 科技应该在 电力 前面（CATEGORY_ORDER）
        cats = list(result.keys())
        assert cats[0] == "科技"
        assert cats[1] == "电力"
        # 科技内按重要性降序
        assert result["科技"][0]["title"] == "科技1"
        assert result["科技"][1]["title"] == "科技2"

    def test_uncategorized_defaults(self):
        articles = [
            {"title": "未知分类新闻", "category": "其他"},
        ]
        result = group_by_category(articles)
        assert "其他" in result


class TestRenderPlainText:
    def test_includes_header(self):
        articles = [
            {
                "title": "测试新闻",
                "source_name": "新华社",
                "category": "科技",
                "interpretation": "这是解读",
                "url": "https://example.com",
            }
        ]
        text = render_plain_text(articles, "2026-06-01")
        assert "每日行业动态日报" in text
        assert "2026-06-01" in text
        assert "测试新闻" in text
        assert "新华社" in text
        assert "这是解读" in text

    def test_degraded_badge(self):
        text = render_plain_text([], "2026-06-01", is_degraded=True)
        assert "降级模式" in text


class TestFormatDateDisplay:
    def test_valid_date(self):
        result = _format_date_display("2026-06-01")
        assert "2026-06-01" in result

    def test_invalid_date(self):
        assert _format_date_display("bad-date") == "bad-date"
