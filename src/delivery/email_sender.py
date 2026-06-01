"""QQ 邮箱 SMTP 邮件投递"""

import logging
import os
import smtplib
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

logger = logging.getLogger(__name__)

SMTP_HOST = "smtp.qq.com"
SMTP_PORT = 465
MAX_RETRIES = 3
RETRY_BASE_DELAY = 3  # 秒


def send_daily_report(
    html_content: str,
    plain_text: str,
    target_date: str,
    smtp_user: Optional[str] = None,
    smtp_pass: Optional[str] = None,
    recipient: Optional[str] = None,
) -> bool:
    """发送日报邮件。

    Args:
        html_content: HTML 版日报内容
        plain_text: 纯文本版日报内容
        target_date: 日报日期
        smtp_user: QQ 邮箱地址
        smtp_pass: QQ 邮箱授权码
        recipient: 收件人邮箱

    Returns:
        True 表示发送成功
    """
    smtp_user = smtp_user or os.getenv("QQ_SMTP_USER")
    smtp_pass = smtp_pass or os.getenv("QQ_SMTP_PASS")
    recipient = recipient or os.getenv("RECIPIENT_EMAIL")

    if not all([smtp_user, smtp_pass, recipient]):
        logger.error("SMTP 配置不完整，请检查 QQ_SMTP_USER / QQ_SMTP_PASS / RECIPIENT_EMAIL")
        return False

    subject = f"每日行业动态日报 - {target_date}"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = smtp_user
            msg["To"] = recipient

            # 先添加纯文本，再添加 HTML（客户端优先展示 HTML）
            msg.attach(MIMEText(plain_text, "plain", "utf-8"))
            if html_content:
                msg.attach(MIMEText(html_content, "html", "utf-8"))

            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=30) as server:
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_user, recipient, msg.as_string())

            logger.info(f"邮件发送成功 → {recipient}")
            return True

        except smtplib.SMTPAuthenticationError:
            logger.error("SMTP 认证失败，请检查 QQ 邮箱授权码是否正确")
            return False

        except Exception as e:
            logger.warning(f"邮件发送失败 (attempt {attempt}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BASE_DELAY**attempt)
            else:
                logger.error("邮件发送重试耗尽")
                return False

    return False
