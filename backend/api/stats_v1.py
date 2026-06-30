from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.base import SessionLocal
from models.core import DefectRecord, Session as SessionModel
from schemas.defect import DefectRecordRead

router = APIRouter(prefix="/api/v1", tags=["Stats"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/records/stats/{session_id}", response_model=dict)
def get_session_stats(session_id: int, db: Session = Depends(get_db)):
    """获取当前 Session 的统计数据：总检数、良品数、不良数、良率"""
    # 先验证 session 是否存在
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # 查询该 session 下的所有记录
    total = db.query(func.count(DefectRecord.id)).filter(
        DefectRecord.user_id == session.operator_id,
        DefectRecord.station_id == session.station_id,
        DefectRecord.shift_code == session.shift_code,
        DefectRecord.created_at >= session.created_at
    ).scalar() or 0
    
    # 良数（OK 记录，defect_type_id 为空）
    ok_count = db.query(func.count(DefectRecord.id)).filter(
        DefectRecord.user_id == session.operator_id,
        DefectRecord.station_id == session.station_id,
        DefectRecord.shift_code == session.shift_code,
        DefectRecord.defect_type_id.is_(None),
        DefectRecord.created_at >= session.created_at
    ).scalar() or 0
    
    # 不良数（NG 记录，defect_type_id 非空）
    ng_count = total - ok_count
    yield_rate = round((ok_count / total * 100), 1) if total > 0 else 100.0
    
    return {
        "total": total,
        "ok": ok_count,
        "ng": ng_count,
        "yield_rate": yield_rate
    }
