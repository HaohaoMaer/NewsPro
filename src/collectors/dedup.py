"""新闻去重与初筛"""

import logging
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)

# 领域关键词（用于初筛，过滤完全无关的新闻）
RELEVANT_KEYWORDS = [
    "科技", "电力", "半导体", "芯片", "新能源", "光伏",
    "储能", "人工智能", "AI", "5G", "数字经济", "电池",
    "电网", "发电", "算力", "数据", "互联网", "通信",
    "政策", "产业", "制造", "能源", "风电",
    "核电", "特高压", "充电桩", "电动", "智能",
    "新质生产力", "科技自立", "国产替代", "技术攻关",
]

# 明确排除的关键词（体育、娱乐等无关领域）
EXCLUDE_KEYWORDS = [
    "体育", "足球", "篮球", "联赛", "冠军", "选秀",
    "综艺", "明星", "票房", "演唱会", "美食", "旅游攻略",
    "天气", "彩票", "星座",
]


def title_similarity(a: str, b: str) -> float:
    """计算两个标题的相似度 (0-1)"""
    return SequenceMatcher(None, a, b).ratio()


def deduplicate(articles: list[dict], similarity_threshold: float = 0.8) -> list[dict]:
    """对新闻列表去重，保留权威性更高的版本。

    按来源权重降序排序后，对标题相似度 > threshold 的新闻仅保留第一条。
    """
    if not articles:
        return []

    # 按权重降序排序
    sorted_articles = sorted(articles, key=lambda a: a.get("weight", 0), reverse=True)
    result: list[dict] = []

    for article in sorted_articles:
        title = article.get("title", "")
        is_dup = False
        for existing in result:
            if title_similarity(title, existing.get("title", "")) >= similarity_threshold:
                is_dup = True
                break

        if not is_dup:
            result.append(article)

    removed = len(sorted_articles) - len(result)
    if removed > 0:
        logger.info(f"去重移除了 {removed} 条重复新闻")

    return result


def keyword_filter(
    articles: list[dict],
    include_keywords: list[str] | None = None,
    exclude_keywords: list[str] | None = None,
    max_results: int = 100,
) -> list[dict]:
    """关键词初筛：滤除无关新闻，保留相关新闻。

    先用排除关键词过滤，再用包含关键词排序（匹配多的排前面）。
    """
    include_keywords = include_keywords or RELEVANT_KEYWORDS
    exclude_keywords = exclude_keywords or EXCLUDE_KEYWORDS

    filtered: list[dict] = []

    for article in articles:
        text = f"{article.get('title', '')} {article.get('description', '')}"

        # 排除明确无关的
        if any(kw in text for kw in exclude_keywords):
            continue

        # 计算相关性得分（匹配到的关键词数量）
        score = sum(1 for kw in include_keywords if kw in text)
        if score > 0:
            article["_keyword_score"] = score
            filtered.append(article)

    # 按相关性得分降序
    filtered.sort(key=lambda a: a.get("_keyword_score", 0), reverse=True)

    result = filtered[:max_results]
    logger.info(f"关键词初筛: {len(articles)} → {len(result)} 条 (阈值 {max_results})")
    return result


def collect_and_preprocess(
    articles: list[dict],
    max_candidates: int = 100,
) -> list[dict]:
    """聚合多源新闻，执行去重和关键词初筛。

    Returns:
        候选新闻列表（最多 max_candidates 条）
    """
    logger.info(f"聚合新闻: {len(articles)} 条")

    if not articles:
        logger.warning("无新闻数据，请检查采集源配置")
        return []

    deduped = deduplicate(articles)
    candidates = keyword_filter(deduped, max_results=max_candidates)
    return candidates
