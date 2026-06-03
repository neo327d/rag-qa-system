from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

# ========== 配置 ==========
NEW_PASSWORD = "admin123"
DATABASE_URL = "mysql+pymysql://root:123456@localhost:3306/rag_qa?charset=utf8mb4"
# ==========================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

# 1. 查用户（用 text() 包起来）
user = session.execute(text("SELECT * FROM user WHERE username = :uname"), {"uname": "admin"}).first()

if not user:
    print("❌ 没找到 admin 用户")
else:
    # 2. 生成新哈希
    hashed_pw = pwd_context.hash(NEW_PASSWORD)
    # 3. 更新密码
    session.execute(
        text("UPDATE user SET password_hash = :pwd WHERE username = :uname"),
        {"pwd": hashed_pw, "uname": "admin"}
    )
    session.commit()
    print(f"✅ 成功！admin 密码已设为：{NEW_PASSWORD}")

session.close()