"""DeepSeek API 客户端封装（OpenAI SDK 兼容方式）"""

import logging
import os
import time
from typing import Optional

from openai import OpenAI

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_BASE_DELAY = 2  # 秒


def create_client(api_key: Optional[str] = None) -> OpenAI:
    """创建 DeepSeek API 客户端"""
    api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY 未配置")
    return OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
    )


def chat_completion(
    client: Optional[OpenAI] = None,
    messages: Optional[list[dict]] = None,
    model: str = "deepseek-chat",
    temperature: float = 0.3,
    max_tokens: int = 2048,
    response_format: Optional[dict] = None,
) -> Optional[str]:
    """调用 DeepSeek API，带重试机制。

    Args:
        client: OpenAI 客户端，默认自动创建
        messages: 消息列表
        model: 模型名称
        temperature: 温度参数
        max_tokens: 最大输出 token
        response_format: 输出格式约束（如 {"type": "json_object"}）

    Returns:
        API 返回的文本内容，失败返回 None
    """
    if client is None:
        try:
            client = create_client()
        except ValueError as e:
            logger.error(f"无法创建 API 客户端: {e}")
            return None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            kwargs = dict(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            if response_format:
                kwargs["response_format"] = response_format

            resp = client.chat.completions.create(**kwargs)
            content = resp.choices[0].message.content
            logger.info(f"API 调用成功 (attempt {attempt})")
            return content

        except Exception as e:
            logger.warning(f"API 调用失败 (attempt {attempt}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES:
                delay = RETRY_BASE_DELAY**attempt
                time.sleep(delay)
            else:
                logger.error("API 调用重试耗尽")
                return None

    return None
