
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()

app = FastAPI(title="FantacAPI", description="抵押贷线索信息对接API", version="1.0")

# 配置CORS
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:8000",
    # 可以添加其他允许的源
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 导入配置和数据库初始化
from app.config import settings
from app.db import init_db_pool

# 应用启动时初始化数据库连接池
@app.on_event("startup")
async def startup_event():
    logger.info("Starting up the application...")
    await init_db_pool()

# 应用关闭时清理资源
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down the application...")
    # 这里可以添加任何需要在关闭时执行的清理操作

# 导入路由
from app.routers import data, distribute, manage, statistics

app.include_router(data.router, prefix="/api/data", tags=["数据接收"])
app.include_router(distribute.router, prefix="/api/distribute", tags=["数据分发"])
app.include_router(manage.router, prefix="/api/manage", tags=["数据管理"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["数据统计"])

@app.get("/ping")
async def ping():
    """健康检查端点"""
    return {"status": "ok"}
