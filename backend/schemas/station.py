from pydantic import BaseModel
from typing import Optional

class StationBase(BaseModel):
    code: str
    name: str

class Station(StationBase):
    id: int

    class Config:
        from_attributes = True

class DefectTypeBase(BaseModel):
    code: str
    name: str

class DefectType(DefectTypeBase):
    id: int

    class Config:
        from_attributes = True
