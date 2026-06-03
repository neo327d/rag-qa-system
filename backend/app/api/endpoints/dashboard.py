"""
工作台统计路由：聚合文档、问答、解析成功率等指标；仅管理员可访问。
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.models.chat import ChatHistory
from app.models.document import Document
from app.schemas.common import DashboardStats, TrendItem
from app.utils.auth import require_admin
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["工作台"])


@router.get("/stats", response_model=DashboardStats)
def get_stats(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    """汇总文档、Chunk、问答总量及解析成功率。"""
    total_docs = db.query(Document).filter(Document.is_deleted == 0).count()
    total_chunks = db.query(func.sum(Document.chunk_count)).filter(
        Document.is_deleted == 0, Document.status == "done"
    ).scalar() or 0
    total_qa = db.query(ChatHistory).count()

    from datetime import datetime, timedelta
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_qa = db.query(ChatHistory).filter(ChatHistory.created_at >= today_start).count()

    done = db.query(Document).filter(Document.is_deleted == 0, Document.status == "done").count()
    failed = db.query(Document).filter(Document.is_deleted == 0, Document.status == "failed").count()
    total = done + failed
    rate = round(done / total * 100, 1) if total > 0 else 100.0

    return DashboardStats(
        total_docs=total_docs,
        total_chunks=int(total_chunks),
        total_qa=total_qa,
        today_qa=today_qa,
        parse_success_rate=rate,
    )


@router.get("/trends/qa", response_model=list[TrendItem])
def get_qa_trend(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    """近 7 天每日问答数量，用于趋势图。"""
    from datetime import datetime, timedelta
    results = []
    for i in range(6, -1, -1):
        day = datetime.now() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        count = db.query(ChatHistory).filter(
            ChatHistory.created_at >= day_start,
            ChatHistory.created_at < day_end,
        ).count()
        results.append(TrendItem(date=day_start.strftime("%m/%d"), count=count))
    return results


@router.get("/trends/docs", response_model=list[TrendItem])
def get_doc_trend(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    """近 7 天每日新增文档数量（排除已删除），用于趋势图。"""
    from datetime import datetime, timedelta
    results = []
    for i in range(6, -1, -1):
        day = datetime.now() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        count = db.query(Document).filter(
            Document.created_at >= day_start,
            Document.created_at < day_end,
            Document.is_deleted == 0,
        ).count()
        results.append(TrendItem(date=day_start.strftime("%m/%d"), count=count))
    return results
