from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import logging
from app.config import settings

# 配置日志
logger = logging.getLogger(__name__)

# 构建异步数据库URL
DATABASE_URL = (f"mysql+aiomysql://{settings.DB_USER}:{settings.DB_PASSWORD}@"
                f"{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")

# 创建异步引擎并配置连接池
engine = create_async_engine(
    DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,
    echo=settings.DB_ECHO
)

# 创建异步会话工厂
AsyncSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AsyncSession
)


async def get_db():
    """获取异步数据库会话的依赖项"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database error: {str(e)}")
            raise
        finally:
            await session.close()


async def test_db_connection():
    """测试数据库连接"""
    try:
        async with engine.begin() as conn:
            from sqlalchemy import text
            result = await conn.execute(text("SELECT 1"))
            await conn.commit()
            value = result.scalar_one()
            if value == 1:
                logger.info("Database connection successful!")
                return True
    except Exception as e:
        logger.error(f"Error connecting to database: {str(e)}")
        return False


# 初始化数据库连接池（应用启动时调用）
async def init_db_pool():
    """初始化数据库连接池"""
    if await test_db_connection():
        logger.info(f"Database pool initialized successfully with {settings.DB_POOL_SIZE} connections")
    else:
        logger.error("Failed to initialize database pool")
