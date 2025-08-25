from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

# 重复记录模型，用于存储重复的线索信息
class DuplicateRecord(Base):
    __tablename__ = 'duplicate_records'
    id = Column(Integer, primary_key=True, comment='主键ID')
    mobile = Column(String(32), nullable=False, comment='手机号')
    name = Column(String(64), comment='姓名')
    plate_no = Column(String(32), comment='车辆号牌')
    province = Column(String(32), comment='所在省')
    city = Column(String(32), comment='所在城市')
    upstream_id = Column(Integer, comment='上游ID')
    request_id = Column(String(128), comment='请求ID')
    created_at = Column(DateTime, server_default=func.now(), comment='创建时间')
    remark = Column(String(255), comment='备注')

class Upstream(Base):
    __tablename__ = 'upstreams'
    id = Column(Integer, primary_key=True)
    name = Column(String(64), nullable=False)
    api_url = Column(String(255))
    api_key = Column(String(255))
    public_key = Column(Text)
    contact_info = Column(String(255))
    status = Column(String(16), default='active')
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class Customer(Base):
    __tablename__ = 'customers'
    id = Column(Integer, primary_key=True)
    name = Column(String(64), nullable=False)
    contact_info = Column(String(255))
    callback_url = Column(String(255))
    secret_key = Column(Text)
    status = Column(String(16), default='active')
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class DataRecord(Base):
    __tablename__ = 'data_records'
    id = Column(Integer, primary_key=True)
    upstream_id = Column(Integer, ForeignKey('upstreams.id'))
    api_code = Column(String(64))
    appid = Column(String(64))
    version = Column(String(16))
    timestamp = Column(String(32))
    sign_type = Column(String(32))
    sign = Column(Text)
    encrypt = Column(String(8))
    secret_key = Column(Text)
    data = Column(Text)  # 原始加密业务参数
    data_json = Column(JSON)  # 解密后的业务参数
    name = Column(String(64))
    mobile = Column(String(32))
    plate_no = Column(String(32))
    purchase_type = Column(String(16))
    province = Column(String(32))
    city = Column(String(32))
    request_id = Column(String(128))
    status = Column(String(16), default='received')
    received_at = Column(DateTime, server_default=func.now())
    remark = Column(String(255))

class DistributeLog(Base):
    __tablename__ = 'distribute_logs'
    id = Column(Integer, primary_key=True)
    data_id = Column(Integer, ForeignKey('data_records.id'))
    customer_id = Column(Integer, ForeignKey('customers.id'))
    distribute_time = Column(DateTime, server_default=func.now())
    status = Column(String(16))
    response = Column(Text)
    price = Column(Float)
    remark = Column(String(255))

class PricingRule(Base):
    __tablename__ = 'pricing_rules'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    data_type = Column(String(64))
    price = Column(Float)
    effective_from = Column(DateTime)
    effective_to = Column(DateTime)
    status = Column(String(16), default='active')

class Settlement(Base):
    __tablename__ = 'settlements'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    total_count = Column(Integer)
    total_amount = Column(Float)
    status = Column(String(16), default='pending')
    created_at = Column(DateTime, server_default=func.now())
    settled_at = Column(DateTime)
