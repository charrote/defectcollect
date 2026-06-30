from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import os

# 设置 SQLite 路径
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./defect_collect.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # 针对 SQLite 在多线程环境下的特殊配置
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
