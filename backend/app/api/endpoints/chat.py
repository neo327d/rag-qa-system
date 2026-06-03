"""
智能问答路由：问答、历史记录查询、反馈。

调用 ``ChatService`` 串联检索、KG 增强与 LLM 生成；普通用户
只能查看与反馈自己的记录，管理员可以查看全量记录。
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.chat import ChatHistory
from app.schemas.chat import ChatRequest, ChatHistoryOut, FeedbackIn
from app.services.chat_service import ChatService
from app.utils.auth import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/chat", tags=["智能问答"])


@router.post("")
def chat(data: ChatRequest, db: Session = Depends(get_db),
         current_user: User = Depends(get_current_user)):
    """问答入口：返回答案、来源、耗时等信息。"""
    try:
        result = ChatService.answer_question(db, current_user.id, data.question)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history", response_model=list[ChatHistoryOut])
def get_history(
    user_id: int | None = Query(None),
    keyword: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """分页查询问答历史；非管理员仅能查看自己的记录。"""
    query = db.query(ChatHistory)

    if current_user.role != "admin":
        query = query.filter(ChatHistory.user_id == current_user.id)
    elif user_id:
        query = query.filter(ChatHistory.user_id == user_id)

    if keyword:
        query = query.filter(ChatHistory.question.like(f"%{keyword}%"))

    total = query.count()
    records = query.order_by(ChatHistory.created_at.desc()).offset(
        (page - 1) * size).limit(size).all()

    return [ChatHistoryOut(
        id=r.id, question=r.question, answer=r.answer,
        sources=r.sources, feedback=r.feedback,
        created_at=r.created_at.isoformat(),
    ) for r in records]


@router.put("/{chat_id}/feedback")
def feedback(chat_id: int, data: FeedbackIn, db: Session = Depends(get_db),
             current_user: User = Depends(get_current_user)):
    """对单条问答记录提交反馈（点赞/点踩），仅本人或管理员可操作。"""
    record = db.query(ChatHistory).filter(ChatHistory.id == chat_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    if current_user.role != "admin" and record.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作")
    record.feedback = data.feedback
    db.commit()
    return {"message": "ok"}
