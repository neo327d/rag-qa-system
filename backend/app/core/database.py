"""
数据库连接与 Session 管理。

集中创建 SQLAlchemy 引擎、会话工厂与 ORM 基类，并提供
``get_db`` 作为 FastAPI 依赖，用于按请求注入 ``Session``。
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

# 全局引擎：连接池大小 10，允许临时溢出 20；开启 pre_ping 避免断连
engine = create_engine(
    settings.database_url,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    echo=settings.debug,
)

# Session 工厂：默认关闭 autocommit/autoflush，便于在业务层显式控制事务
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# ORM 基类，所有模型类需继承 ``Base`` 才能被 ``create_all`` 建表
Base = declarative_base()


def get_db():
    """FastAPI 依赖：每次请求创建独立 Session，请求结束自动关闭。

    Yields:
        Session: 作用域限定为单次请求的数据库会话。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
