from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256, HMAC
from Crypto.Random import get_random_bytes
import base64
import json
import os
import logging
import time
import hmac

logger = logging.getLogger(__name__)

# 自定义异常类
class CryptoError(Exception):
    """加密解密相关的异常基类"""
    pass

class DecryptError(CryptoError):
    """解密失败异常"""
    pass

class EncryptError(CryptoError):
    """加密失败异常"""
    pass

class SignatureError(CryptoError):
    """签名验证失败异常"""
    pass

def aes_encrypt(data: bytes, key: bytes) -> str:
    """使用AES-GCM模式加密数据
    
    Args:
        data: 要加密的数据
        key: 加密密钥(必须为16、24或32字节)
        
    Returns:
        str: 加密后的Base64编码字符串
    """
    try:
        # 生成随机的nonce和认证标签
        nonce = get_random_bytes(12)  # GCM推荐使用12字节nonce
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ciphertext, tag = cipher.encrypt_and_digest(data)
        
        # 组合nonce、密文和认证标签
        encrypted_data = nonce + tag + ciphertext
        return base64.b64encode(encrypted_data).decode('utf-8')
    except Exception as e:
        logger.error(f"AES加密失败: {str(e)}")
        raise EncryptError(f"加密失败: {str(e)}")

def aes_decrypt(ciphertext_b64: str, key: bytes) -> bytes:
    """使用AES-GCM模式解密数据
    
    Args:
        ciphertext_b64: 加密后的Base64编码字符串
        key: 解密密钥
        
    Returns:
        bytes: 解密后的数据
    """
    try:
        # 解码Base64字符串
        encrypted_data = base64.b64decode(ciphertext_b64)
        
        # 分离nonce、认证标签和密文
        nonce = encrypted_data[:12]
        tag = encrypted_data[12:28]
        ciphertext = encrypted_data[28:]
        
        # 创建解密器并验证数据完整性
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        data = cipher.decrypt_and_verify(ciphertext, tag)
        
        return data
    except ValueError as e:
        logger.error(f"AES解密数据完整性校验失败: {str(e)}")
        raise DecryptError(f"数据已被篡改或损坏")
    except Exception as e:
        logger.error(f"AES解密失败: {str(e)}")
        raise DecryptError(f"解密失败: {str(e)}")

def rsa_decrypt(ciphertext_b64: str, private_key_pem: str) -> bytes:
    """使用RSA私钥解密数据
    
    Args:
        ciphertext_b64: 加密后的Base64编码字符串
        private_key_pem: PEM格式的RSA私钥
        
    Returns:
        bytes: 解密后的数据
    """
    try:
        key = RSA.import_key(private_key_pem)
        cipher = PKCS1_OAEP.new(key)
        return cipher.decrypt(base64.b64decode(ciphertext_b64))
    except Exception as e:
        logger.error(f"RSA解密失败: {str(e)}")
        raise DecryptError(f"RSA解密失败: {str(e)}")

def verify_signature(data: str, signature_b64: str, public_key_pem: str, timestamp: str = None, max_age: int = 300) -> bool:
    """验证RSA签名，可选时间戳验证防止重放攻击
    
    Args:
        data: 要验证的数据
        signature_b64: Base64编码的签名
        public_key_pem: PEM格式的RSA公钥
        timestamp: 可选的时间戳，用于防重放攻击
        max_age: 时间戳最大允许的时间差(秒)
        
    Returns:
        bool: 签名是否有效
    """
    try:
        # 验证时间戳，防止重放攻击
        if timestamp:
            current_time = int(time.time())
            try:
                request_time = int(timestamp)
                if abs(current_time - request_time) > max_age:
                    logger.warning(f"请求时间戳过期: {timestamp}, 当前时间: {current_time}")
                    raise SignatureError("请求已过期")
            except ValueError:
                logger.warning(f"无效的时间戳格式: {timestamp}")
                raise SignatureError("无效的时间戳")
        
        key = RSA.import_key(public_key_pem)
        h = SHA256.new(data.encode('utf-8'))
        try:
            pkcs1_15.new(key).verify(h, base64.b64decode(signature_b64))
            logger.debug("签名验证成功")
            return True
        except (ValueError, TypeError) as e:
            logger.warning(f"签名验证失败: {str(e)}")
            return False
    except SignatureError:
        raise
    except Exception as e:
        logger.error(f"签名验证过程出错: {str(e)}")
        raise SignatureError(f"签名验证失败: {str(e)}")

def sign_data(data: str, private_key_pem: str) -> str:
    """使用RSA私钥签名数据
    
    Args:
        data: 要签名的数据
        private_key_pem: PEM格式的RSA私钥
        
    Returns:
        str: Base64编码的签名
    """
    try:
        key = RSA.import_key(private_key_pem)
        h = SHA256.new(data.encode('utf-8'))
        signature = pkcs1_15.new(key).sign(h)
        return base64.b64encode(signature).decode('utf-8')
    except Exception as e:
        logger.error(f"RSA签名失败: {str(e)}")
        raise EncryptError(f"签名失败: {str(e)}")

def hmac_sha256(data: str, key: bytes) -> str:
    """使用HMAC-SHA256生成签名
    
    Args:
        data: 要签名的数据
        key: HMAC密钥
        
    Returns:
        str: 十六进制编码的HMAC签名
    """
    try:
        h = HMAC.new(key, data.encode('utf-8'), digestmod=SHA256)
        return h.hexdigest()
    except Exception as e:
        logger.error(f"HMAC计算失败: {str(e)}")
        raise EncryptError(f"HMAC计算失败: {str(e)}")

def verify_hmac(data: str, signature: str, key: bytes) -> bool:
    """验证HMAC签名，使用时间恒定比较防止计时攻击
    
    Args:
        data: 要验证的数据
        signature: 十六进制编码的HMAC签名
        key: HMAC密钥
        
    Returns:
        bool: 签名是否有效
    """
    try:
        # 计算期望的HMAC
        expected_signature = hmac_sha256(data, key)
        
        # 使用时间恒定比较防止计时攻击
        return hmac.compare_digest(expected_signature, signature)
    except Exception as e:
        logger.error(f"HMAC验证失败: {str(e)}")
        return False

def generate_key(length: int = 32) -> bytes:
    """生成随机密钥
    
    Args:
        length: 密钥长度(字节)
        
    Returns:
        bytes: 随机密钥
    """
    return get_random_bytes(length)

def get_rsa_key_pair(bits: int = 2048) -> tuple:
    """生成RSA密钥对
    
    Args:
        bits: 密钥长度(位)
        
    Returns:
        tuple: (私钥PEM字符串, 公钥PEM字符串)
    """
    try:
        key = RSA.generate(bits)
        private_key = key.export_key().decode('utf-8')
        public_key = key.publickey().export_key().decode('utf-8')
        return private_key, public_key
    except Exception as e:
        logger.error(f"RSA密钥对生成失败: {str(e)}")
        raise CryptoError(f"密钥对生成失败: {str(e)}")
