from sqlalchemy import Column, BigInteger, String, Text, Integer, Enum, DateTime, func, ForeignKey, JSON, DECIMAL
from app.core.database import Base


class User(Base):
    __tablename__ = "user"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, comment="用户名")
    password_hash = Column(String(255), nullable=False, comment="加密密码")
    email = Column(String(100), comment="邮箱")
    nickname = Column(String(50), comment="昵称")
    avatar = Column(String(500), comment="头像URL")
    role = Column(Enum("admin", "user"), nullable=False, default="user", comment="角色")
    status = Column(Integer, nullable=False, default=1, comment="0-禁用 1-启用")
    last_login_at = Column(DateTime, comment="最后登录时间")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now(), comment="更新时间")
