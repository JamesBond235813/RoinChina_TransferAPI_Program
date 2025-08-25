from pydantic import BaseModel, Field
from typing import Optional, Any, List
from datetime import datetime

class DataRecordIn(BaseModel):
    upstream_id: int
    api_code: str
    appid: str
    version: str
    timestamp: str
    sign_type: str
    sign: str
    encrypt: str
    secret_key: Optional[str]
    data: str
    data_json: Any = None
    request_id: str
    name: str = None
    mobile: str = None
    plate_no: str = None
    purchase_type: str = None
    province: str = None
    city: str = None

class DataRecordOut(BaseModel):
    id: int
    upstream_id: int
    api_code: str
    appid: str
    version: str
    timestamp: str
    sign_type: str
    sign: str
    encrypt: str
    secret_key: Optional[str]
    data: str
    data_json: Any
    request_id: str
    name: Optional[str]
    mobile: Optional[str]
    plate_no: Optional[str]
    purchase_type: Optional[str]
    province: Optional[str]
    city: Optional[str]
    status: str
    received_at: datetime
    remark: Optional[str]

    class Config:
        orm_mode = True

class DistributeLogOut(BaseModel):
    id: int
    data_id: int
    customer_id: int
    distribute_time: datetime
    status: str
    response: Optional[str]
    price: float
    remark: Optional[str]
    class Config:
        orm_mode = True
