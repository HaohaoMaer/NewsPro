"""AI 新闻解读——为每条精选新闻生成行业分析"""

import logging
from typing import Optional

from src.ai.client import chat_completion, create_client

logger = logging.getLogger(__name__)

INTERPRET_SYSTEM_PROMPT = """你是一位资深的中国行业研究分析师，专注于国内科技、电力、半导体、新能源赛道。

你的任务：为一条新闻撰写结构化的解读，帮助读者理解新闻内容和行业影响。

请严格按照以下格式输出：

【新闻摘要】
用 2-3 句话概括这条新闻的核心事实。要具体、包含关键数据或人物/机构名称。不要评价，只说发生了什么。

【行业分析】
从以下角度分析这条新闻对国内产业的长期影响（2-4 句话）：
- 这条新闻反映了什么行业趋势或政策方向？
- 对国内相关产业链有什么潜在影响？
- 与中国科技/能源/半导体自主可控等战略方向有何关联？

风格要求：
- 关注行业大方向和长期趋势，不要预测短期股价或盘面走势
- 不做个股推荐或投资建议
- 客观专业但有观点，避免空洞的套话
- 总字数 250-350 字

领域知识提示：
- 科技赛道：关注 AI、算力、数字经济、信创、科技自立、数据要素
- 电力赛道：关注新型电力系统、特高压、绿电交易、电力市场化改革
- 半导体赛道：关注先进制程、设备国产化、chiplet、第三代半导体、EDA
- 新能源赛道：关注光伏技术迭代、储能、锂电、氢能、新型电力系统
- 宏观：关注产业政策、财政/货币政策对科技行业的影响"""

FALLBACK_TEXT = "该条新闻的 AI 解读暂不可用，请查看原文链接了解更多。"

PLACEHOLDER_HEADER = ""

TRUNCATE_LIMIT = 500  # 解读最大字数


def build_interpret_prompt(article: dict) -> str:
    """构建单条新闻解读的用户消息"""
    return (
        f"请为以下新闻撰写行业解读（200-300 字）：\n\n"
        f"标题：{article['title']}\n"
        f"来源：{article.get('source_name', '未知')}\n"
        f"时间：{article.get('published_at', '')}\n"
        f"摘要：{article.get('description', '无')}\n"
        f"领域：{article.get('category', '宏观')}\n"
    )


def interpret_one(article: dict) -> str:
    """为单条新闻生成 AI 解读。

    Returns:
        解读文本，失败时返回占位文本
    """
    client = create_client()
    user_prompt = build_interpret_prompt(article)

    response = chat_completion(
        client=client,
        messages=[
            {"role": "system", "content": INTERPRET_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.5,
        max_tokens=1024,
    )

    if response is None:
        logger.warning(f"解读失败: {article['title'][:40]}...")
        return FALLBACK_TEXT

    # 控制长度
    if len(response) > TRUNCATE_LIMIT:
        response = response[:TRUNCATE_LIMIT] + "…"

    return response.strip()


def interpret_all(
    articles: list[dict],
    skip_ai: bool = False,
) -> tuple[list[dict], bool]:
    """为所有精选新闻生成 AI 解读。

    Args:
        articles: 精选新闻列表
        skip_ai: 跳过 AI，仅使用摘要

    Returns:
        (附带解读的新闻列表, is_all_failed)
        is_all_failed: True 表示所有解读均失败（降级模式）
    """
    if skip_ai:
        logger.info("--skip-ai 模式，跳过深度解读")
        for a in articles:
            a["interpretation"] = a.get("description", "无摘要")
        return articles, True

    if not articles:
        return [], False

    logger.info(f"开始为 {len(articles)} 条新闻生成 AI 解读...")
    success_count = 0

    for i, article in enumerate(articles):
        logger.info(f"解读 [{i + 1}/{len(articles)}]: {article['title'][:50]}...")
        interpretation = interpret_one(article)
        article["interpretation"] = interpretation

        if interpretation != FALLBACK_TEXT:
            success_count += 1

    all_failed = success_count == 0
    if all_failed:
        logger.warning("所有 AI 解读均失败，降级为纯摘要模式")
    else:
        logger.info(f"解读完成: {success_count}/{len(articles)} 条成功")

    return articles, all_failed
