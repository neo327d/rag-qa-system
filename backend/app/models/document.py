from sqlalchemy import Column, BigInteger, String, Text, Integer, Enum, DateTime, func, ForeignKey, JSON
from app.core.database import Base


class DocumentCategory(Base):
    __tablename__ = "document_category"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, comment="分类名称")
    parent_id = Column(BigInteger, default=0, comment="父分类ID")
    sort_order = Column(Integer, default=0, comment="排序序号")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="创建时间")


class Document(Base):
    __tablename__ = "document"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False, comment="原始文件名")
    file_path = Column(String(500), nullable=False, comment="存储路径")
    file_size = Column(BigInteger, default=0, comment="文件大小")
    file_type = Column(String(20), nullable=False, comment="pdf/docx")
    category_id = Column(BigInteger, ForeignKey("document_category.id"), comment="分类ID")
    status = Column(Enum("pending", "processing", "done", "failed"), nullable=False, default="pending", comment="解析状态")
    chunk_count = Column(Integer, default=0, comment="Chunk数量")
    error_msg = Column(Text, comment="失败原因")
    uploaded_by = Column(BigInteger, ForeignKey("user.id"), comment="上传者ID")
    is_deleted = Column(Integer, default=0, comment="0-正常 1-已删")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now(), comment="更新时间")
