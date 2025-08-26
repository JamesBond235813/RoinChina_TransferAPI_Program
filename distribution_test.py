import requests
from Crypto.Cipher import AES
import base64
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def pad(data): 
    # data: str -> bytes
    data = data.encode('utf-8')
    pad_len = 16 - len(data) % 16
    return data + bytes([pad_len] * pad_len)

def aes_ecb_encrypt(plain_text, key):
    cipher = AES.new(key.encode('utf-8'), AES.MODE_ECB)
    padded = pad(plain_text)
    encrypted = cipher.encrypt(padded)
    return base64.b64encode(encrypted).decode('utf-8')

# 修正：兼容中英文内容的PKCS5/7补齐
def pad(data):
    data = data.encode('utf-8')
    pad_len = 16 - len(data) % 16
    return data + bytes([pad_len] * pad_len)

def aes_ecb_encrypt(plain_text, key):
    cipher = AES.new(key.encode('utf-8'), AES.MODE_ECB)
    padded = pad(plain_text)
    encrypted = cipher.encrypt(padded)
    return base64.b64encode(encrypted).decode('utf-8')


# 示例业务参数，字段与ROTT文档一致
import json

test_data = {
    "name": "小江",              # 必填，字符串
    "phone": "19371110634",    # 必填，字符串
    "age": 28,                  # 必填，数字
    "gender": 1,                # 必填，1-男，2-女
    "ip": "127.0.0.1",         # 必填，字符串
    "city": "上海",             # 必填，字符串
    "profession": 1,            # 必填，数字，见文档
    "loanAmount": 2,            # 必填，数字，见文档
    "sesameSeed": 3,            # 必填，数字，见文档
    "socialSecurity": 2,        # 必填，数字，见文档
    "providentFund": 4,         # 必填，数字，见文档
    "vehicle": 1,               # 必填，数字：1-有，0-无
    "house": 0                  # 必填，数字：1-有，0-无
}

aes_key = 'Ndd9ExaUec#nTY$P'  # 16位密钥
plain_text = json.dumps(test_data, ensure_ascii=False)
encrypted_data = aes_ecb_encrypt(plain_text, aes_key)

# 构造请求

# 切换接口地址
url = 'https://test.zhudai.pro/spi/e/rott-submit-cust'  # ROTT测试环境接口（切换）
payload = {
    'data': encrypted_data
}

print('--- 调试信息 ---')
print('请求URL:', url)
print('请求Payload:', payload)

resp = requests.post(url, json=payload, verify=False)

print('--- 响应信息 ---')
print('Status:', resp.status_code)
print('Headers:', resp.headers)
print('Response:', resp.text)