# ROTT推送接口对接说明

## 功能简介
本接口用于将业务数据加密后推送至ROTT下游系统，采用AES-128-ECB-PKCS5加密，POST JSON格式。

## 依赖环境
- Python 3.7+
- requests
- pycryptodome

## 参数说明
- data（dict）：业务参数，字段如下：
    - name（姓名，字符串，必填）
    - phone（手机号，字符串，必填）
    - age（年龄，数字，必填）
    - gender（性别，1-男，2-女，必填）
    - ip（IP地址，字符串，必填）
    - city（城市，字符串，必填）
    - profession（职业，数字，见下表，必填）
    - loanAmount（贷款额度，数字，见下表，必填）
    - sesameSeed（芝麻分，数字，见下表，必填）
    - socialSecurity（社保，数字，见下表，必填）
    - providentFund（公积金，数字，见下表，必填）
    - vehicle（车产，1-有，0-无，必填）
    - house（房产，1-有，0-无，必填）
- key（str）：AES密钥，16位字符串
- url（str）：ROTT接口地址

## 加密方式
- 算法：AES-128-ECB
- 补齐：PKCS5/PKCS7
- 编码：Base64

## Python调用示例
```python
from app.utils.rott_push import push_to_rott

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
resp = push_to_rott(sample_data, AES_KEY, ROTT_URL)
print(resp)
```

## 返回示例
```
{"code":200,"msg":"success","data":null}
```

## 备注
- 请确保所有字段均为必填且格式正确。
- 测试环境如遇SSL证书问题可加 `verify=False`。
- 生产环境请勿关闭SSL校验。
