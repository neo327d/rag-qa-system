"""
用户管理路由：当前用户信息、全量用户列表、启停账号。
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import UserOut, UserProfileOut
from app.utils.auth import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/users", tags=["用户管理"])


@router.get("/me", response_model=UserProfileOut)
def get_profile(current_user: User = Depends(get_current_user)):
    """返回当前登录用户的资料。"""
    return current_user


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """管理员获取全量用户列表。"""
    users = db.query(User).all()
    return users


@router.put("/{user_id}/status")
def set_status(user_id: int, status: int, db: Session = Depends(get_db),
               admin: User = Depends(require_admin)):
    """管理员启停指定用户：``status=1`` 启用，``0`` 禁用。"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="用户不存在")
    user.status = status
    db.commit()
    return {"message": "ok"}
