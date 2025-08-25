import requests
import json
import logging
from app.config import settings

logger = logging.getLogger(__name__)

def send_feishu_message(content: str) -> tuple:
    """发送飞书消息通知
    
    Args:
        content: 消息内容
        
    Returns:
        tuple: (状态码, 响应内容)
    """
    if not settings.FEISHU_WEBHOOK:
        logger.warning("飞书Webhook未配置，无法发送通知")
        return 400, "Webhook未配置"
        
    try:
        headers = {"Content-Type": "application/json"}
        data = {
            "msg_type": "text",
            "content": {"text": content}
        }
        response = requests.post(settings.FEISHU_WEBHOOK, json=data, headers=headers)
        response.raise_for_status()  # 抛出HTTP错误
        logger.info(f"飞书消息发送成功，状态码: {response.status_code}")
        return response.status_code, response.text
    except requests.exceptions.RequestException as e:
        logger.error(f"飞书消息发送失败: {str(e)}")
        return 500, str(e)