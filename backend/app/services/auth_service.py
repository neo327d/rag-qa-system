"""
认证业务服务：注册与登录。

将 HTTP 路由层与持久化、密码哈希、JWT 生成等逻辑解耦。
"""
from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.auth import hash_password, verify_password, create_token


class AuthService:
    """封装用户注册/登录相关业务逻辑。"""

    @staticmethod
    def register(db: Session, username: str, password: str, email: str | None = None,
                 nickname: str | None = None) -> dict:
        """注册新用户并签发 JWT。

        Args:
            db: 数据库 Session。
            username: 用户名，唯一。
            password: 明文密码，将被哈希存储。
            email: 可选邮箱。
            nickname: 可选昵称，默认等于用户名。

        Returns:
            ``{"access_token": ..., "token_type": "bearer"}``。

        Raises:
            ValueError: 用户名已存在。
        """
        if db.query(User).filter(User.username == username).first():
            raise ValueError("用户名已存在")

        user = User(
            username=username,
            password_hash=hash_password(password),
            email=email,
            nickname=nickname or username,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_token(user.id, user.role)
        return {"access_token": token, "token_type": "bearer"}

    @staticmethod
    def login(db: Session, username: str, password: str) -> dict:
        """校验凭据后签发 JWT，并更新最近登录时间。

        Raises:
            ValueError: 用户不存在、账号被禁用或密码错误。
        """
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise ValueError("用户名或密码错误")
        if user.status == 0:
            raise ValueError("账号已被禁用")
        if not verify_password(password, user.password_hash):
            raise ValueError("用户名或密码错误")

        from datetime import datetime, timezone
        user.last_login_at = datetime.now(timezone.utc)
        db.commit()

        token = create_token(user.id, user.role)
        return {"access_token": token, "token_type": "bearer"}
