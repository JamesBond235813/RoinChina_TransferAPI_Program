"""
ROTT推送接口调用示例
Author: jackbond
Date: 2025-08-26
"""
from app.utils.rott_push import push_to_rott

# 示例业务参数
sample_data = {
    "name": "小江",
    "phone": "19371110634",
    "age": 28,
    "gender": 1,
    "ip": "127.0.0.1",
    "city": "上海",
    "profession": 1,
    "loanAmount": 2,
    "sesameSeed": 3,
    "socialSecurity": 2,
    "providentFund": 4,
    "vehicle": 1,
    "house": 0
}

AES_KEY = 'Ndd9ExaUec#nTY$P'
ROTT_URL = 'https://test.zhudai.pro/spi/e/rott-submit-cust'

if __name__ == "__main__":
    resp = push_to_rott(sample_data, AES_KEY, ROTT_URL)
    print('ROTT接口响应:', resp)
