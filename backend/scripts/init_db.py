import sys
import os
from pathlib import Path

# --- 1. 动态路径配置 ---
# 获取当前脚本所在的目录 (backend/scripts)
CURRENT_FILE = Path(__file__).resolve()
# 获取 backend 目录 (上一级)
BACKEND_DIR = CURRENT_FILE.parent.parent
# 确保 backend 目录在 Python 搜索路径中
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# --- 2. 导入数据库组件 ---
try:
    from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, DateTime, func
    from sqlalchemy.orm import sessionmaker, DeclarativeBase, relationship
    from models.base import Base
    from models.core import User, Station, DefectType
except ImportError as e:
    print(f"CRITICAL ERROR: 依赖库导入失败。请确保已安装 sqlalchemy。错误信息: {e}")
    sys.exit(1)

# --- 3. 数据库连接配置 ---
# 默认使用本地 SQLite 文件
DATABASE_URL = "sqlite:///./defect_collect.db"
# connect_args={"check_same_thread": False} 是 SQLite 在多线程环境（如 FastAPI）下的必要配置
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    print(f"--- 启动数据库初始化 ---")
    print(f"目标数据库: {DATABASE_URL}")
    
    # 创建所有表结构
    Base.metadata.create_all(bind=engine)
    print("✅ 基础表结构创建完成。")

    db = SessionLocal()
    try:
        # A. 初始化工位数据 (Stations)
        # 使用 query().filter().first() 这种更稳健的检查方式
        existing_stations = db.query(Station).all()
        if not existing_stations:
            print("正在插入初始工位数据...")
            initial_stations = [
                Station(code="AP-01", name="外观 1 号机"),
                Station(code="AP-02", name="外观 2 号机"),
                Station(code="AP-03", name="外观 3 号机"),
            ]
            db.add_all(initial_stations)
            db.commit()
            print("✅ 已插入 3 个基础工位。")
        else:
            print(f"ℹ️ 检测到已有 {len(existing_stations)} 个工位，跳过插入。")

        # B. 初始化不良类型数据 (DefectTypes)
        existing_types = db.query(DefectType).all()
        if not existing_types:
            print("正在插入初始不良类型数据...")
            initial_types = [
                DefectType(code="CR", name="裂纹 (Cracking)"),
                DefectType(code="CH", name="缺角 (Chipping)"),
                DefectType(code="DC", name="变色 (Discoloration)"),
                DefectType(code="EX", name="电极外露 (Electrode Exposed)"),
                DefectType(code="SP", name="表面划伤 (Surface Scratch)"),
            ]
            db.add_all(initial_types)
            db.commit()
            print("✅ 已插入 5 种基础不良类型。")
        else:
            print(f"ℹ️ 检测到已有 {len(existing_types)} 种不良类型，跳过插入。")
            
        print("--- 数据库初始化成功完成 ---")
    except Exception as e:
        db.rollback()
        print(f"❌ 初始化过程中发生错误: {e}")
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
