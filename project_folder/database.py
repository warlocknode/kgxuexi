# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
# 1. 定义数据库连接地址 (SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./exam_learning.db"
# 2. 创建数据库引擎
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False} # SQLite 特有的配置
)
# 3. 创建会话工厂 (关键！这一行必须要有)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# 4. 获取数据库会话的依赖函数
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()