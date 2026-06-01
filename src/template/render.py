"""日报渲染——HTML 和纯文本格式"""

import logging
import re
from collections import OrderedDict
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

logger = logging.getLogger(__name__)

TEMPLATE_DIR = Path(__file__).parent
TEMPLATE_NAME = "daily_report.html"

CATEGORY_ICONS = {
    "科技": "\U0001f52c",
    "电力": "⚡",
    "半导体": "\U0001f4be",
    "新能源": "\U0001f50b",
    "宏观": "\U0001f310",
}

CATEGORY_ORDER = ["科技", "半导体", "电力", "新能源", "宏观"]


def _parse_interpretation(text: str) -> tuple[str, str]:
    """将 AI 解读文本解析为 (摘要, 分析) 两部分"""
    m = re.match(
        r"【新闻摘要】\s*\n?(.*?)【行业分析】\s*\n?(.*)",
        text,
        re.DOTALL,
    )
    if m:
        summary = m.group(1).strip()
        analysis = m.group(2).strip()
        return summary, analysis
    return "", text


def _enrich_articles(articles: list[dict]) -> list[dict]:
    """预处理文章：解析解读文本，分离摘要和分析"""
    for a in articles:
        interp = a.get("interpretation", "")
        summary, analysis = _parse_interpretation(interp)
        a["summary"] = summary
        a["analysis"] = analysis
    return articles


def group_by_category(articles: list[dict]) -> OrderedDict:
    """按领域分类分组，每个分类内按重要性降序排列"""
    groups: dict[str, list] = {}
    for a in articles:
        cat = a.get("category", "宏观")
        groups.setdefault(cat, []).append(a)

    for cat in groups:
        groups[cat].sort(
            key=lambda x: x.get("importance_score", 0),
            reverse=True,
        )

    ordered = OrderedDict()
    for cat in CATEGORY_ORDER:
        if cat in groups:
            ordered[cat] = groups[cat]
    for cat in groups:
        if cat not in ordered:
            ordered[cat] = groups[cat]

    return ordered


def render_html(
    articles: list[dict],
    target_date: str,
    is_degraded: bool = False,
) -> str:
    """渲染 HTML 日报。"""
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html"]),
    )

    date_display = _format_date_display(target_date)
    articles = _enrich_articles(articles)
    sections = group_by_category(articles)

    try:
        template = env.get_template(TEMPLATE_NAME)
        html = template.render(
            date_display=date_display,
            sections=sections,
            category_icons=CATEGORY_ICONS,
            is_degraded=is_degraded,
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        )
        logger.info(f"HTML 日报渲染完成，{len(articles)} 条新闻，{len(sections)} 个分类")
        return html
    except Exception as e:
        logger.error(f"HTML 渲染失败: {e}")
        raise


def render_plain_text(
    articles: list[dict],
    target_date: str,
    is_degraded: bool = False,
) -> str:
    """渲染纯文本降级版日报"""
    lines = [
        "=" * 50,
        "  每日行业动态日报",
        f"  {_format_date_display(target_date)}",
        "=" * 50,
    ]

    if is_degraded:
        lines.append("\n[降级模式 - 部分内容未经 AI 处理]\n")

    sections = group_by_category(articles)
    for cat, arts in sections.items():
        icon = CATEGORY_ICONS.get(cat, "")
        lines.append(f"\n{'─' * 40}")
        lines.append(f"  {icon} {cat} ({len(arts)}条)")
        lines.append(f"{'─' * 40}")

        for i, a in enumerate(arts, 1):
            lines.append(f"\n[{i}] {a['title']}")
            lines.append(f"    来源: {a.get('source_name', '未知')}")
            if a.get("url"):
                lines.append(f"    链接: {a['url']}")
            interp = a.get("interpretation", "")
            if interp:
                lines.append(f"    {interp[:300]}")
            lines.append("")

    lines.append(f"\n{'─' * 40}")
    lines.append(f"由 DeepSeek AI 分析生成 · {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("本日报仅供行业研究参考，不构成投资建议")

    return "\n".join(lines)


def render(
    articles: list[dict],
    target_date: str,
    is_degraded: bool = False,
) -> tuple[str, str]:
    """渲染日报，返回 (html, plain_text) 元组。"""
    plain_text = render_plain_text(articles, target_date, is_degraded)

    try:
        html = render_html(articles, target_date, is_degraded)
    except Exception:
        logger.warning("HTML 渲染失败，降级为纯文本")
        html = ""

    return html, plain_text


def _format_date_display(date_str: str) -> str:
    """将 YYYY-MM-DD 格式化为中文显示"""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        wd = weekdays[dt.weekday()]
        return f"{dt.strftime('%Y-%m-%d')}  {wd}"
    except ValueError:
        return date_str
