"""AI 新闻筛选——从候选集中精选 Top 10"""

import json
import logging
import re
from typing import Optional

from src.ai.client import chat_completion, create_client

logger = logging.getLogger(__name__)

FILTER_SYSTEM_PROMPT = """你是一位专业的中国行业研究分析师，专注于国内科技、电力、半导体、新能源赛道。

你的任务：从一批昨日中文新闻中选出最重要的新闻（最多 10 条），数量不限，宁缺毋滥。只选真正值得关注的，如果符合标准的不足 10 条，就返回实际数量。帮助读者把握国内产业大方向。

筛选标准（按优先级）：
1. 国内政策/监管变化：部委文件、国务院政策、行业新规——这是最重要的信号
2. 国内产业链重大事件：技术突破、产能扩张、供应链变化、央企/国企重大动作
3. 国内龙头企业战略动态：华为、中芯国际、比亚迪、宁德时代等头部企业的战略级动作
4. 国内市场需求/趋势变化：增量信号、拐点迹象、数据报告
5. 权威来源优先：人民网 = 中国新闻网 > 政府网站 > 其他

排除标准（严格执行）：
- 国外公司（NVIDIA/OpenAI/Intel/AMD/TSMC/SK海力士等）的纯产品发布/商业动态，除非直接涉及中国产业链
- 纯股市行情/股价涨跌的新闻
- 娱乐化、广告性质的软文
- 与科技/电力/半导体/新能源完全无关的新闻
- 国外市场动态，除非对中国产业有明确影响

你需要返回一个 JSON 对象，格式为 {"articles": [...]}，其中数组包含精选新闻，最多 10 条。宁缺毋滥，只选真正对国内产业方向有重要影响的新闻。如果合格的不足 10 条，就返回实际数量。
{
  "rank": 1-10 (1最重要),
  "title": "原标题",
  "source": "来源名称",
  "category": "科技|电力|半导体|新能源|宏观",
  "importance_score": 1-5,
  "reason": "入选理由（一句话，说明为什么这条对国内产业方向重要）"
}

只返回 JSON 对象，不要包含其他文字。"""


def build_filter_prompt(articles: list[dict]) -> str:
    """构建筛选阶段的用户消息"""
    lines = ["以下是昨日的行业相关新闻候选列表：\n"]
    for i, a in enumerate(articles, 1):
        lines.append(
            f"[{i}] {a['title']}\n"
            f"    来源: {a.get('source_name', '未知')} | "
            f"时间: {a.get('published_at', '')}\n"
            f"    摘要: {a.get('description', '无摘要')[:120]}\n"
        )
    return "\n".join(lines)


def parse_filter_response(text: str) -> list[dict]:
    """解析 AI 筛选返回的 JSON"""
    # 尝试直接解析
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 尝试提取 JSON 数组
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    logger.error("无法解析 AI 筛选响应格式")
    return []


def ai_filter(
    articles: list[dict],
    top_n: int = 10,
) -> tuple[list[dict], bool]:
    """使用 DeepSeek AI 从候选新闻中筛选 Top N。

    Args:
        articles: 去重+初筛后的候选新闻列表
        top_n: 精选条数

    Returns:
        (精选新闻列表, is_degraded): 精选结果和是否为降级模式
    """
    if not articles:
        logger.warning("候选新闻列表为空，跳过 AI 筛选")
        return [], True

    # 动态调整：如果候选不足 10 条，降低目标数
    actual_top_n = min(top_n, len(articles))
    logger.info(f"AI 筛选: 从 {len(articles)} 条候选中选出 Top {actual_top_n}")

    client = create_client()
    user_prompt = build_filter_prompt(articles)

    response = chat_completion(
        client=client,
        messages=[
            {"role": "system", "content": FILTER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=4096,
        response_format={"type": "json_object"},
    )

    if response is None:
        logger.warning("AI 筛选调用失败，降级为规则排序")
        return [], True

    parsed = parse_filter_response(response)
    if not parsed:
        logger.warning("AI 筛选结果解析失败，降级为规则排序")
        return [], True

    # 支持两种格式: JSON 数组 或 {"articles": [...]}
    if isinstance(parsed, dict):
        articles_list = parsed.get("articles", [])
    else:
        articles_list = parsed

    # 构建结果列表（增强原始新闻数据）
    result = []
    for item in articles_list[:actual_top_n]:
        # 尝试匹配原始新闻
        matched = None
        for a in articles:
            if a["title"] == item.get("title", ""):
                matched = a
                break

        result.append({
            "title": item.get("title", ""),
            "description": matched.get("description", "") if matched else "",
            "source_name": item.get("source", matched.get("source_name", "") if matched else ""),
            "published_at": matched.get("published_at", "") if matched else "",
            "url": matched.get("url", "") if matched else "",
            "category": item.get("category", "宏观"),
            "importance_score": item.get("importance_score", 0),
            "reason": item.get("reason", ""),
        })

    logger.info(f"AI 筛选完成: 选中 {len(result)} 条")
    return result, False


def rule_based_filter(
    articles: list[dict],
    top_n: int = 10,
) -> list[dict]:
    """规则排序降级策略：按来源权威性 + 关键词匹配度排序取 Top N。

    Returns:
        精选新闻列表（无 AI 入选理由）
    """
    if not articles:
        return []

    scored = []
    for a in articles:
        weight = a.get("weight", 0)
        kw_score = a.get("_keyword_score", 0)
        # 综合得分：权威性权重 + 关键词匹配
        final_score = weight + kw_score * 2
        scored.append((final_score, a))

    scored.sort(key=lambda x: x[0], reverse=True)

    result = []
    for _, a in scored[:top_n]:
        result.append({
            "title": a.get("title", ""),
            "description": a.get("description", ""),
            "source_name": a.get("source_name", ""),
            "published_at": a.get("published_at", ""),
            "url": a.get("url", ""),
            "category": "宏观",
            "importance_score": 0,
            "reason": "",
        })

    logger.info(f"规则排序完成: 选中 {len(result)} 条 (降级模式)")
    return result


def select_top_news(
    articles: list[dict],
    top_n: int = 10,
    skip_ai: bool = False,
) -> tuple[list[dict], bool]:
    """筛选入口：尝试 AI 筛选，失败时降级为规则排序。

    Returns:
        (精选新闻列表, is_degraded)
    """
    if skip_ai:
        logger.info("--skip-ai 模式，使用规则排序")
        return rule_based_filter(articles, top_n), True

    result, is_degraded = ai_filter(articles, top_n)

    if is_degraded or not result:
        fallback = rule_based_filter(articles, top_n)
        return fallback, True

    return result, False
