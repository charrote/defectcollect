from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SessionCreate(BaseModel):
    operator_name: Optional[str] = None
    operator_id: Optional[int] = None
    station_id: Optional[int] = None
    shift_code: str

# Alias for import compatibility
Session = SessionCreate
SessionSchema = SessionCreate

class SessionRead(SessionCreate):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

SessionReadSchema = SessionRead

class DefectRecordCreate(BaseModel):
    user_id: int
    station_id: Optional[int] = None
    shift_code: str
    material_code: Optional[str] = None
    defect_type_id: Optional[int] = None
    defect_qty: int = 1
    photo_url: Optional[str] = None

DefectRecordCreateSchema = DefectRecordCreate

class DefectRecordRead(DefectRecordCreate):
    id: int
    status: int
    created_at: datetime

    class Config:
        from_attributes = True
