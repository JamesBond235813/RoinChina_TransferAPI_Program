import requests
import json
import base64
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes

def pad(data):
    pad_len = 16 - len(data) % 16
    return data + bytes([pad_len] * pad_len)

def aes_encrypt(data: bytes, key: bytes) -> str:
    cipher = AES.new(key, AES.MODE_ECB)
    return base64.b64encode(cipher.encrypt(pad(data))).decode()

def rsa_encrypt(data: bytes, public_key_pem: str) -> str:
    key = RSA.import_key(public_key_pem)
    cipher = PKCS1_OAEP.new(key)
    return base64.b64encode(cipher.encrypt(data)).decode()

def sign_data(data: str, private_key_pem: str) -> str:
    key = RSA.import_key(private_key_pem)
    h = SHA256.new(data.encode('utf-8'))
    signature = pkcs1_15.new(key).sign(h)
    return base64.b64encode(signature).decode()

with open("private.pem", "r") as f:
    fantac_private_key = f.read()
with open("public.pem", "r") as f:
    partner_public_key = f.read()

# 业务明文参数
biz_data = json.dumps({
    "name": "小江",
    "mobile": "19371110635",
    "plate_no": "京AFH2660",
    "purchase_type": "按揭",
    "province": "北京市",
    "city": "北京市"
}, ensure_ascii=False).encode()
secret_key = get_random_bytes(16)

# 加密业务参数
encrypted_data = aes_encrypt(biz_data, secret_key)
# 加密对称密钥
encrypted_secret_key = rsa_encrypt(secret_key, partner_public_key)

# 构造待签名字符串（示例，实际需按协议字段顺序拼接）
sign_str = f"apiCode=CLUE_INFO_PUSH&appid=ftk&data={encrypted_data}&encrypt=1&requestId=test123&secretKey={encrypted_secret_key}&signType=SHA256WithRSA&timestamp=1695644916552&version=1.0"
signature = sign_data(sign_str, fantac_private_key)

original_data = {
    "name": "小江",
    "mobile": "19371110635",
    "plate_no": "京AFH2660",
    "purchase_type": "按揭",
    "province": "北京市",
    "city": "北京市"
}

payload = {
    "upstream_id": 1,
    "api_code": "CLUE_INFO_PUSH",
    "version": "1.0",
    "appid": "ftk",
    "timestamp": "1695644916552",
    "sign_type": "SHA256WithRSA",
    "sign": signature,
    "encrypt": "1",
    "secret_key": base64.b64encode(secret_key).decode(),  # 原始AES密钥base64
    # "encrypted_secret_key": encrypted_secret_key,  # 如需传递加密密钥可加此字段
    "data": encrypted_data,
    "data_json": original_data,
    "request_id": "test123",
    "name": "小江",
    "mobile": "19371110635",
    "plate_no": "京AFH2660",
    "purchase_type": "按揭",
    "province": "北京市",
    "city": "北京市"
}

try:
    resp = requests.post("http://127.0.0.1:8000/api/data/receive", json=payload)
    print("Status Code:", resp.status_code)
    print("Response:", resp.text)
    if not resp.ok:
        print("Error:", resp.json() if resp.headers.get('content-type') == 'application/json' else resp.text)
except Exception as e:
    print("Error:", str(e))

notify_data = {
    "status": "success",
    "message": "Data processed successfully",
    "data": original_data
}

