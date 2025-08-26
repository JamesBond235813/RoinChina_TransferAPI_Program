"""
ROTT推送接口加密与推送工具
Author: jackbond
Date: 2025-08-26

功能：
- AES-128-ECB-PKCS5加密业务数据
- 推送加密数据到ROTT接口
- 支持自定义URL、密钥、业务参数

依赖：
- requests
- pycryptodome
"""
import requests
import base64
from Crypto.Cipher import AES
import json
import urllib3
from typing import Dict, Any

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def pad(data: str) -> bytes:
    data = data.encode('utf-8')
    pad_len = 16 - len(data) % 16
    return data + bytes([pad_len] * pad_len)

def aes_ecb_encrypt(plain_text: str, key: str) -> str:
    cipher = AES.new(key.encode('utf-8'), AES.MODE_ECB)
    padded = pad(plain_text)
    encrypted = cipher.encrypt(padded)
    return base64.b64encode(encrypted).decode('utf-8')

def push_to_rott(data: Dict[str, Any], key: str, url: str) -> Dict[str, Any]:
    """
    加密并推送数据到ROTT接口
    :param data: 业务参数字典
    :param key:  AES密钥（16位字符串）
    :param url:  ROTT接口地址
    :return:     响应内容（dict）
    """
    plain_text = json.dumps(data, ensure_ascii=False)
    encrypted_data = aes_ecb_encrypt(plain_text, key)
    payload = {'data': encrypted_data}
    resp = requests.post(url, json=payload, verify=False)
    try:
        return resp.json()
    except Exception:
        return {'status': resp.status_code, 'text': resp.text}
