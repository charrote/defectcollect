from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from typing import List
from sqlalchemy.exc import IntegrityError

from models.base import SessionLocal
from models.core import Station, DefectType, Session as SessionModel, DefectRecord, User
from schemas.station import Station as StationSchema, DefectType as DefectTypeSchema
from schemas.defect import (
    Session as SessionSchema,
    SessionRead as SessionReadSchema,
    DefectRecordCreate as DefectRecordCreateSchema,
    DefectRecordRead as DefectRecordReadSchema,
)

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

router = APIRouter(prefix="/api/v1", tags=["Core"])

# --- 现有接口 ---

@router.get("/stations", response_model=List[StationSchema])
def get_stations(db: Session = Depends(get_db)):
    return db.query(Station).all()

@router.get("/defect-types", response_model=List[DefectTypeSchema])
def get_defect_types(db: Session = Depends(get_db)):
    return db.query(DefectType).all()

@router.post("/sessions", response_model=SessionReadSchema)
def create_session(session_data: SessionSchema, db: Session = Depends(get_db)):
    # 操作员名称 → ID: 已存在则取, 不存在则创建
    operator_id = session_data.operator_id
    if operator_id is None:
        user = db.query(User).filter(User.name == session_data.operator_name).first()
        if user:
            operator_id = user.id
        else:
            new_user = User(name=session_data.operator_name)
            db.add(new_user)
            db.flush()
            operator_id = new_user.id
    # 清除 operator_name (它不是 DB 字段)
    data = session_data.model_dump(exclude={"operator_name"})
    data["operator_id"] = operator_id
    new_session = SessionModel(**data)
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session

@router.post("/records/ok", response_model=DefectRecordReadSchema)
def create_ok_record(record_data: DefectRecordCreateSchema, db: Session = Depends(get_db)):
    """快速 OK 记录接口 - 不需要选择不良类型"""
    data = record_data.model_dump()
    data["defect_type_id"] = None
    try:
        new_record = DefectRecord(**data)
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    return new_record

@router.post("/records", response_model=DefectRecordReadSchema)
def create_record(record_data: DefectRecordCreateSchema, db: Session = Depends(get_db)):
    new_record = DefectRecord(**record_data.model_dump())
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record

# --- 任务 1.6: 不良类型管理接口 ---

@router.post("/defect-types", response_model=DefectTypeSchema)
def add_defect_type(defect_data: DefectTypeSchema, db: Session = Depends(get_db)):
    # 检查代码是否已存在
    existing = db.query(DefectType).filter(DefectType.code == defect_data.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Defect type code already exists.")
    
    new_type = DefectType(**defect_data.model_dump())
    db.add(new_type)
    db.commit()
    db.refresh(new_type)
    return new_type

@router.put("/defect-types/{type_id}", response_model=DefectTypeSchema)
def update_defect_type(type_id: int, defect_data: DefectTypeSchema, db: Session = Depends(get_db)):
    db_type = db.query(DefectType).filter(DefectType.id == type_id).first()
    if not db_type:
        raise HTTPException(status_code=404, detail="Defect type not found.")
    
    # 更新字段
    db_type.code = defect_data.code
    db_type.name = defect_data.name
    
    db.commit()
    db.refresh(db_type)
    return db_type

@router.delete("/defect-types/{type_id}")
def delete_defect_type(type_id: int, db: Session = Depends(get_db)):
    db_type = db.query(DefectType).filter(DefectType.id == type_id).first()
    if not db_type:
        raise HTTPException(status_code=404, detail="Defect type not found.")
    
    # 检查是否已被记录引用 (预防逻辑)
    count = db.query(DefectRecord).filter(
        DefectRecord.defect_type_id.isnot(None),
        DefectRecord.defect_type_id == type_id
    ).count()
    if count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete defect type as it is linked to existing records.")
    
    db.delete(db_type)
    db.commit()
    return {"message": "Successfully deleted"}

# --- 认证接口 ---
from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str
    user_id: int
    username: str

@router.post("/auth/login", response_model=LoginResponse)
async def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.name == data.username).first()
    if not user or not user.password or not pwd_context.verify(data.password, str(user.password)):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    # 生成简单 token (实际项目应使用 JWT)
    token = f"Bearer {user.id}:{user.name}"
    return LoginResponse(token=token, user_id=user.id, username=user.name)

# 初始化默认 admin 用户
@router.post("/auth/init-default-user")
async def init_default_user(db: Session = Depends(get_db)):
    """初始化默认管理员用户（仅用于开发环境）"""
    user = db.query(User).filter(User.name == "admin").first()
    if user:
        if user.password:
            return {"message": "admin 用户已存在", "user_id": user.id}
        # 设置密码
        user.password = pwd_context.hash("admin123")
        db.commit()
        return {"message": "admin 用户已初始化", "user_id": user.id}
    else:
        new_user = User(name="admin", password=pwd_context.hash("admin123"))
        db.add(new_user)
        db.commit()
        return {"message": "admin 用户已创建", "user_id": new_user.id}

@router.post("/auth/logout")
async def logout():
    return {"message": "已登出"}
