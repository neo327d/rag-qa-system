"""
全局配置模块。

基于 Pydantic v2 的 ``BaseSettings``，集中管理数据库、JWT、向量库、
图数据库、LLM、对象存储等配置项；通过 ``.env`` 文件覆盖默认值。
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用全局配置：可被环境变量或 ``.env`` 覆盖。"""

    app_name: str = "RAG QA System"
    debug: bool = True

    # MySQL 关系库配置
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = "123456"
    mysql_database: str = "rag_qa"

    @property
    def database_url(self) -> str:
        """拼接 SQLAlchemy 使用的 MySQL 连接串，使用 utf8mb4 字符集。"""
        return f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4"

    # JWT 鉴权配置
    jwt_secret: str = "super-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    # ChromaDB 向量库配置
    chroma_host: str = "localhost"
    chroma_port: int = 8001

    @property
    def chroma_url(self) -> str:
        """Chroma HTTP 客户端的目标地址。"""
        return f"http://{self.chroma_host}:{self.chroma_port}"

    # Neo4j 图数据库配置
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "neo4j123"

    # 通义千问 / DashScope LLM 配置
    dashscope_api_key: str = "sk-329fad6b0c524138b5ed4e504d2e25a0"
    llm_model: str = "deepseek-r1-distill-qwen-1.5b"
    embedding_model: str = "text-embedding-v3"

    # 新增 OpenAI 兼容配置（从 .env 读取）
    openai_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    openai_model: str = "deepseek-r1-distill-qwen-1.5b"

    # 文件存储根目录
    upload_dir: str = "uploads"

    # ====================== 关键修复 ======================
    # Pydantic v2 正确写法，只保留这一个！
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "allow"  # 允许额外字段，彻底解决报错
    }


# 单例：应用中通过 ``from app.core.config import settings`` 直接使用
settings = Settings()