from sqlalchemy import Column, BigInteger, Text, JSON, Integer, DateTime, func, ForeignKey
from sqlalchemy.dialects.mysql import LONGTEXT
from app.core.database import Base


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("user.id"), nullable=False, comment="用户ID")
    question = Column(Text, nullable=False, comment="问题")
    answer = Column(LONGTEXT, comment="回答")
    sources = Column(JSON, comment="引用来源")
    feedback = Column(Integer, comment="1-点赞 2-点踩")
    duration_ms = Column(Integer, default=0, comment="响应时长")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="创建时间")
