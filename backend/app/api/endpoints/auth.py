"""
认证相关路由：注册、登录、admin 密码重置。

全部为 ``POST`` / ``GET`` 无状态接口，由 ``AuthService`` 负责业务逻辑。
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import UserLogin, UserRegister, TokenOut
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=TokenOut)
def register(data: UserRegister, db: Session = Depends(get_db)):
    """用户注册：创建账号并直接返回访问令牌。"""
    try:
        return AuthService.register(db, data.username, data.password, data.email, data.nickname)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=TokenOut)
def login(data: UserLogin, db: Session = Depends(get_db)):
    """用户登录：校验密码后返回 JWT 令牌。"""
    try:
        return AuthService.login(db, data.username, data.password)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/reset-admin")
def reset_admin(db: Session = Depends(get_db)):
    """开发期工具接口：重置 ``admin`` 账号的密码为 ``123456``。"""
    from app.models.user import User
    from app.utils.auth import hash_password

    user = db.query(User).filter(User.username == "admin").first()
    if not user:
        user = User(username="admin", email="admin@example.com", nickname="admin")
        db.add(user)
    # 这里把 admin 密码设为 123456（会自动转成 bcrypt 哈希存入 MySQL）
    user.password_hash = hash_password("123456")
    db.commit()
    return {"msg": "admin 密码已设为 123456，用 admin / 123456 登录"}