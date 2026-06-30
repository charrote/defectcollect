from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func, Boolean
from sqlalchemy.orm import relationship
from .base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    password = Column(String(255), nullable=True)  # hash 存储，初始为空

class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False)  # 如：AP-01
    name = Column(String(50), nullable=False)  # 如：外观 1 号机

class DefectType(Base):
    __tablename__ = "defect_types"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False)  # 如：CR (裂纹)
    name = Column(String(100), nullable=False)  # 如：裂纹 (Cracking)

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    operator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    shift_code = Column(String(20), nullable=False)  # 白/夜
    is_active = Column(Boolean, default=True)  # 是否处于激活状态
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系映射
    operator = relationship("User")
    station = relationship("Station")

class DefectRecord(Base):
    __tablename__ = "defect_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    shift_code = Column(String(20), nullable=False)  # 班次
    material_code = Column(String(100), nullable=True)  # 批次/料号 (选填)
    defect_type_id = Column(Integer, ForeignKey("defect_types.id"), nullable=True)
    defect_qty = Column(Integer, default=1, nullable=False)
    photo_url = Column(String(500), nullable=True)
    status = Column(Integer, default=1, nullable=False)  # 1:已录入, 2:已审核
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系映射
    user = relationship("User")
    station = relationship("Station")
    defect_type = relationship("DefectType")
