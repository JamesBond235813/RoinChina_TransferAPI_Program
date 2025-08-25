import os
from dotenv import load_dotenv
import warnings

load_dotenv()

class Settings:
    def __init__(self):
        # 环境标识，默认为development
        self.ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')

        # 数据库配置
        self.DB_USER = os.getenv('DB_USER', 'root')
        self.DB_PASSWORD = os.getenv('DB_PASSWORD', '')
        self.DB_HOST = os.getenv('DB_HOST', 'localhost')
        self.DB_PORT = os.getenv('DB_PORT', '3306')
        self.DB_NAME = os.getenv('DB_NAME', 'Transfer_Credit_Applier')

        # 数据库连接池配置
        self.DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', '10'))
        self.DB_MAX_OVERFLOW = int(os.getenv('DB_MAX_OVERFLOW', '10'))
        self.DB_POOL_TIMEOUT = int(os.getenv('DB_POOL_TIMEOUT', '30'))
        self.DB_POOL_RECYCLE = int(os.getenv('DB_POOL_RECYCLE', '3600'))
        self.DB_POOL_PRE_PING = os.getenv('DB_POOL_PRE_PING', 'true').lower() == 'true'
        self.DB_ECHO = os.getenv('DB_ECHO', 'false').lower() == 'true'

        # 飞书Webhook配置
        self.FEISHU_WEBHOOK = os.getenv('FEISHU_WEBHOOK', '')

        # 加密相关配置
        self.ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY', '')
        self.ENCRYPTION_IV = os.getenv('ENCRYPTION_IV', '')

        # 日志配置
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

        # 应用配置
        self.APP_HOST = os.getenv('APP_HOST', '0.0.0.0')
        self.APP_PORT = int(os.getenv('APP_PORT', '8000'))
        self.APP_RELOAD = os.getenv('APP_RELOAD', 'true').lower() == 'true' if self.ENVIRONMENT == 'development' else False

        # 跨域配置
        self.CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(',')

        # 检查关键配置
        if not self.DB_USER:
            warnings.warn('数据库用户名(DB_USER)未配置，已使用默认 root')
        if not self.DB_HOST:
            warnings.warn('数据库主机(DB_HOST)未配置，已使用默认 localhost')
        if not self.DB_NAME:
            raise ValueError('数据库名(DB_NAME)不能为空')
        if self.ENVIRONMENT != 'development' and not self.DB_PASSWORD:
            raise ValueError('数据库密码不能为空，环境：%s' % self.ENVIRONMENT)
        if self.ENVIRONMENT != 'development' and not self.FEISHU_WEBHOOK:
            raise ValueError('飞书Webhook不能为空，环境：%s' % self.ENVIRONMENT)
        if not self.ENCRYPTION_KEY:
            warnings.warn('加密密钥(ENCRYPTION_KEY)未配置，部分加密功能可能不可用')
        if not self.ENCRYPTION_IV:
            warnings.warn('加密IV(ENCRYPTION_IV)未配置，部分加密功能可能不可用')
        if not self.LOG_LEVEL:
            warnings.warn('日志级别(LOG_LEVEL)未配置，已使用默认 INFO')

settings = Settings()
if not settings.CORS_ORIGINS:
    warnings.warn('CORS_ORIGINS 未配置，前端跨域可能受限')

# 数据库URL构建
DATABASE_URL = f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"