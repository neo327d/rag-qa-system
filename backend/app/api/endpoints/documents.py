"""
知识库管理路由：文档上传、列表、删除、重新解析、分类管理。

所有变更操作均需管理员权限；上传成功后会异步触发解析。
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session
import os
import uuid
from datetime import datetime

from app.core.database import get_db
from app.core.config import settings
from app.models.document import Document, DocumentCategory
from app.schemas.document import DocumentOut, CategoryCreate, CategoryOut
from app.utils.auth import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/documents", tags=["知识库管理"])

# 支持的扩展名与对应内部类型映射
ALLOWED_EXTENSIONS = {".pdf": "pdf", ".docx": "docx", ".md": "md", ".xlsx": "xlsx"}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    category_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """上传文档到本地磁盘，登记入库，并异步触发解析流程。"""
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="仅支持 PDF、DOCX、MD 和 XLSX 文件")

    file_type = ALLOWED_EXTENSIONS[ext]
    date_path = datetime.now().strftime("%Y%m%d")
    save_dir = os.path.join(settings.upload_dir, date_path)
    os.makedirs(save_dir, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}{ext}"
    save_path = os.path.join(save_dir, unique_name)

    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    doc = Document(
        filename=file.filename,
        file_path=save_path,
        file_size=len(content),
        file_type=file_type,
        category_id=category_id,
        status="pending",
        uploaded_by=current_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # 触发异步解析
    from app.services.document_service import DocumentService
    DocumentService.start_parsing(doc.id, save_path, file_type)

    return {"id": doc.id, "filename": doc.filename, "status": doc.status}


@router.get("", response_model=list[DocumentOut])
def list_documents(
    status: str | None = Query(None),
    category_id: int | None = Query(None),
    keyword: str | None = Query(None),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """分页查询文档列表，支持按状态、分类、关键字过滤。"""
    query = db.query(Document).filter(Document.is_deleted == 0)
    if status:
        query = query.filter(Document.status == status)
    if category_id:
        query = query.filter(Document.category_id == category_id)
    if keyword:
        query = query.filter(Document.filename.like(f"%{keyword}%"))
    docs = query.order_by(Document.created_at.desc()).all()

    result = []
    for d in docs:
        cat_name = None
        if d.category_id:
            cat = db.query(DocumentCategory).filter(DocumentCategory.id == d.category_id).first()
            cat_name = cat.name if cat else None
        result.append(DocumentOut(
            id=d.id, filename=d.filename, file_size=d.file_size,
            file_type=d.file_type, category_id=d.category_id,
            category_name=cat_name, status=d.status,
            chunk_count=d.chunk_count, error_msg=d.error_msg,
            created_at=d.created_at.isoformat(),
        ))
    return result


@router.delete("/{doc_id}")
def delete_document(doc_id: int, db: Session = Depends(get_db),
                    _: User = Depends(require_admin)):
    """逻辑删除文档：标记 ``is_deleted`` 并清理磁盘文件。"""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    doc.is_deleted = 1
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)
    db.commit()
    return {"message": "ok"}


@router.post("/{doc_id}/reparse")
def reparse_document(doc_id: int, db: Session = Depends(get_db),
                     _: User = Depends(require_admin)):
    """重置文档状态并重新触发解析任务。"""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    doc.status = "pending"
    doc.chunk_count = 0
    doc.error_msg = None
    db.commit()

    from app.services.document_service import DocumentService
    DocumentService.start_parsing(doc.id, doc.file_path, doc.file_type)
    return {"message": "重新解析已启动"}


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    """获取全部文档分类，按 ``sort_order`` 排序。"""
    return db.query(DocumentCategory).order_by(DocumentCategory.sort_order).all()


@router.post("/categories", response_model=CategoryOut)
def create_category(data: CategoryCreate, db: Session = Depends(get_db),
                    _: User = Depends(require_admin)):
    """新建文档分类。"""
    cat = DocumentCategory(name=data.name, parent_id=data.parent_id, sort_order=data.sort_order)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat
