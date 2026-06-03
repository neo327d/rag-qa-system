"""
应用入口模块。

负责创建 FastAPI 实例、注册全局中间件、挂载各业务路由，并提供
健康检查接口；通过 ``lifespan`` 钩子在启动时自动建表。
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import engine, Base
from app.api import auth_router, users_router, documents_router, chat_router, dashboard_router, config_router, kg_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期钩子：启动时根据模型元数据自动创建数据库表。"""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)

# 全局 CORS 配置：开发期放开所有来源，生产环境需收敛
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 业务路由统一以 /api/v1 为前缀
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(config_router, prefix="/api/v1")
app.include_router(kg_router, prefix="/api/v1")


@app.get("/api/health")
def health():
    """健康检查端点，供前端探活或部署脚本使用。"""
    return {"status": "ok", "app": settings.app_name}
