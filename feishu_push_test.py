import requests

webhook = "https://open.feishu.cn/open-apis/bot/v2/hook/0b5e6f16-97b4-4c80-b4b8-1f8126e9c8a1"
data = {
    "msg_type": "text",
    "content": {
        "text": "飞书机器人测试消息：如果你看到这条消息，说明机器人正常。"
    }
}

resp = requests.post(webhook, json=data)
print("Status Code:", resp.status_code)
print("Response:", resp.text)