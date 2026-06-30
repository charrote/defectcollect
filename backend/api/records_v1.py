"""
PC 管理端 - 数据筛选与聚合统计接口
任务 2.5: PC 后台多维度筛选
任务 2.6: Excel 导出 (复用筛选逻辑)
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, desc
from typing import List, Optional
from datetime import datetime, date
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from models.base import SessionLocal
from models.core import DefectRecord, Station, DefectType, User
from schemas.defect import DefectRecordRead
from schemas.station import Station as StationSchema, DefectType as DefectTypeSchema

router = APIRouter(prefix="/api/v1", tags=["Records"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==================== 数据筛选接口 ====================

@router.get("/records/list", response_model=List[DefectRecordRead])
def list_records(
    station_id: Optional[int] = None,
    user_id: Optional[int] = None,
    defect_type_id: Optional[int] = None,
    shift_code: Optional[str] = None,
    material_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    多维度筛选缺陷记录（支持日期区间、工位、操作员、不良类型、班次、批次号）
    """
    query = db.query(DefectRecord)
    
    # 多条件过滤
    conditions = []
    if station_id:
        conditions.append(DefectRecord.station_id == station_id)
    if user_id:
        conditions.append(DefectRecord.user_id == user_id)
    if defect_type_id:
        conditions.append(DefectRecord.defect_type_id == defect_type_id)
    if shift_code:
        conditions.append(DefectRecord.shift_code == shift_code)
    if material_code:
        conditions.append(DefectRecord.material_code == material_code)
    if start_date:
        conditions.append(DefectRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(DefectRecord.created_at <= datetime.fromisoformat(end_date))
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    # 按时间倒序
    query = query.order_by(DefectRecord.created_at.desc())
    
    # 分页
    records = query.offset(offset).limit(limit).all()
    return records


# ==================== 聚合统计接口 ====================

@router.get("/stats/summary", response_model=dict)
def get_summary_stats(
    station_id: Optional[int] = None,
    shift_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取汇总统计数据（用于仪表盘）
    支持按工位、班次、时间范围筛选
    """
    query = db.query(
        func.count(DefectRecord.id).label('total'),
        func.sum(func.coalesce(DefectRecord.defect_qty, 1)).label('defect_total'),
        func.sum(
            func.case(
                (DefectRecord.defect_type_id.is_(None), 1),
                else_=0
            )
        ).label('ok_count'),
        func.sum(
            func.case(
                (DefectRecord.defect_type_id.isnot(None), 1),
                else_=0
            )
        ).label('ng_count'),
    )
    
    conditions = []
    if station_id:
        conditions.append(DefectRecord.station_id == station_id)
    if shift_code:
        conditions.append(DefectRecord.shift_code == shift_code)
    if start_date:
        conditions.append(DefectRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(DefectRecord.created_at <= datetime.fromisoformat(end_date))
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    result = query.first()
    total = result.total or 0
    ok_count = result.ok_count or 0
    ng_count = result.ng_count or 0
    defect_total = result.defect_total or 0
    yield_rate = round((ok_count / total * 100), 1) if total > 0 else 100.0
    
    return {
        "total": total,
        "ok": ok_count,
        "ng": ng_count,
        "defect_total": defect_total,
        "yield_rate": yield_rate
    }


@router.get("/stats/by_station", response_model=List[dict])
def get_stats_by_station(
    shift_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    按工位分组统计（用于工位对比环形图/柱状图）
    """
    query = db.query(
        DefectRecord.station_id,
        func.count(DefectRecord.id).label('total'),
        func.sum(func.coalesce(DefectRecord.defect_qty, 1)).label('defect_total'),
        func.sum(
            func.case(
                (DefectRecord.defect_type_id.is_(None), 1),
                else_=0
            )
        ).label('ok_count'),
    ).group_by(DefectRecord.station_id)
    
    conditions = []
    if shift_code:
        conditions.append(DefectRecord.shift_code == shift_code)
    if start_date:
        conditions.append(DefectRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(DefectRecord.created_at <= datetime.fromisoformat(end_date))
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    results = query.all()
    return [
        {
            "station_id": r.station_id,
            "total": r.total,
            "ok": r.ok_count,
            "ng": r.defect_total,
            "yield_rate": round((r.ok_count / r.total * 100), 1) if r.total > 0 else 100.0
        }
        for r in results
    ]


@router.get("/stats/by_shift", response_model=List[dict])
def get_stats_by_shift(
    station_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    按班次分组统计（用于白班 vs 夜班对比）
    """
    query = db.query(
        DefectRecord.shift_code,
        func.count(DefectRecord.id).label('total'),
        func.sum(func.coalesce(DefectRecord.defect_qty, 1)).label('defect_total'),
        func.sum(
            func.case(
                (DefectRecord.defect_type_id.is_(None), 1),
                else_=0
            )
        ).label('ok_count'),
    ).group_by(DefectRecord.shift_code)
    
    conditions = []
    if station_id:
        conditions.append(DefectRecord.station_id == station_id)
    if start_date:
        conditions.append(DefectRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(DefectRecord.created_at <= datetime.fromisoformat(end_date))
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    results = query.all()
    return [
        {
            "shift_code": r.shift_code,
            "total": r.total,
            "ok": r.ok_count,
            "ng": r.defect_total,
            "yield_rate": round((r.ok_count / r.total * 100), 1) if r.total > 0 else 100.0
        }
        for r in results
    ]


@router.get("/stats/by_defect_type", response_model=List[dict])
def get_stats_by_defect_type(
    station_id: Optional[int] = None,
    shift_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    按不良类型分组统计（用于帕累托图）
    """
    query = db.query(
        DefectType.code.label('code'),
        DefectType.name.label('name'),
        func.sum(func.coalesce(DefectRecord.defect_qty, 1)).label('count'),
    ).join(DefectType, DefectRecord.defect_type_id == DefectType.id).group_by(DefectType.code)
    
    conditions = []
    if station_id:
        conditions.append(DefectRecord.station_id == station_id)
    if shift_code:
        conditions.append(DefectRecord.shift_code == shift_code)
    if start_date:
        conditions.append(DefectRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(DefectRecord.created_at <= datetime.fromisoformat(end_date))
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    results = query.all()
    return [
        {"code": r.code, "name": r.name, "count": r.count}
        for r in results
    ]


@router.get("/stats/trends", response_model=List[dict])
def get_trends(
    station_id: Optional[int] = None,
    shift_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    interval: str = "hour",  # hour / day
    db: Session = Depends(get_db)
):
    """
    获取时间序列趋势数据（用于趋势图）
    interval: hour(小时粒度) / day(天粒度)
    """
    if interval == "hour":
        date_expr = func.strftime('%Y-%m-%d %H:00:00', DefectRecord.created_at)
    else:
        date_expr = func.strftime('%Y-%m-%d', DefectRecord.created_at)
    
    query = db.query(
        date_expr.label('time'),
        func.count(DefectRecord.id).label('total'),
        func.sum(
            func.case(
                (DefectRecord.defect_type_id.is_(None), 1),
                else_=0
            )
        ).label('ok'),
    ).group_by(date_expr)
    
    conditions = []
    if station_id:
        conditions.append(DefectRecord.station_id == station_id)
    if shift_code:
        conditions.append(DefectRecord.shift_code == shift_code)
    if start_date:
        conditions.append(DefectRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(DefectRecord.created_at <= datetime.fromisoformat(end_date))
    
    if conditions:
        query = query.filter(and_(*conditions))
    
    results = query.all()
    return [
        {
            "time": r.time,
            "total": r.total,
            "ok": r.ok,
            "ng": r.total - r.ok,
            "yield_rate": round((r.ok / r.total * 100), 1) if r.total > 0 else 100.0
        }
        for r in results
    ]


# ==================== Excel 导出接口 (任务 2.6) ====================

def _build_export_query(
    station_id, user_id, defect_type_id, shift_code, material_code,
    start_date, end_date, db
):
    """构建导出用查询（无分页，返回所有匹配记录，带关联信息）"""
    query = db.query(
        DefectRecord.id,
        DefectRecord.material_code,
        Station.code.label('station_code'),
        Station.name.label('station_name'),
        User.name.label('operator_name'),
        DefectRecord.shift_code,
        DefectType.code.label('defect_code'),
        DefectType.name.label('defect_name'),
        DefectRecord.defect_qty,
        DefectRecord.created_at,
    ).outerjoin(Station, DefectRecord.station_id == Station.id
    ).outerjoin(User, DefectRecord.user_id == User.id
    ).outerjoin(DefectType, DefectRecord.defect_type_id == DefectType.id
    )

    conditions = []
    if station_id:
        conditions.append(DefectRecord.station_id == station_id)
    if user_id:
        conditions.append(DefectRecord.user_id == user_id)
    if defect_type_id:
        conditions.append(DefectRecord.defect_type_id == defect_type_id)
    if shift_code:
        conditions.append(DefectRecord.shift_code == shift_code)
    if material_code:
        conditions.append(DefectRecord.material_code == material_code)
    if start_date:
        conditions.append(DefectRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(DefectRecord.created_at <= datetime.fromisoformat(end_date))

    if conditions:
        query = query.filter(and_(*conditions))

    query = query.order_by(DefectRecord.created_at.desc())
    return query


@router.get("/records/export")
def export_records(
    station_id: Optional[int] = None,
    user_id: Optional[int] = None,
    defect_type_id: Optional[int] = None,
    shift_code: Optional[str] = None,
    material_code: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    导出筛选后的明细数据为 Excel 文件
    """
    query = _build_export_query(
        station_id, user_id, defect_type_id, shift_code,
        material_code, start_date, end_date, db
    )
    rows = query.all()

    if not rows:
        raise HTTPException(status_code=404, detail="No records to export")

    # 创建工作簿
    wb = Workbook()
    ws = wb.active
    ws.title = "检验记录"

    # 标题行样式
    title_font = Font(name="微软雅黑", bold=True, size=12)
    header_font = Font(name="微软雅黑", bold=True, size=10)
    header_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    cell_align = Alignment(horizontal="center", vertical="center")

    # 写入标题
    ws.merge_cells('A1:J1')
    ws['A1'] = "MLCC 外观检 - 检验记录明细"
    ws['A1'].font = title_font
    ws['A1'].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 30

    # 表头
    headers = [
        "序号", "记录ID", "批次/料号", "工位", "操作员",
        "班次", "不良类型", "不良数量", "时间", "状态"
    ]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=2, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = cell_align
    ws.row_dimensions[2].height = 25

    # 数据行
    for idx, row in enumerate(rows, 3):
        ws.cell(row=idx, column=1, value=idx - 2).alignment = cell_align
        ws.cell(row=idx, column=2, value=row.id).alignment = cell_align
        ws.cell(row=idx, column=3, value=row.material_code or "").alignment = cell_align
        ws.cell(row=idx, column=4, value=f"{row.station_code} ({row.station_name})" if row.station_name else "-").alignment = cell_align
        ws.cell(row=idx, column=5, value=row.operator_name or "-").alignment = cell_align
        ws.cell(row=idx, column=6, value=row.shift_code).alignment = cell_align
        if row.defect_name:
            ws.cell(row=idx, column=7, value=f"{row.defect_code} - {row.defect_name}").alignment = cell_align
        else:
            ws.cell(row=idx, column=7, value="良品").font = Font(color="2ECC71")
            ws.cell(row=idx, column=7).alignment = cell_align
        ws.cell(row=idx, column=8, value=row.defect_qty).alignment = cell_align
        ws.cell(row=idx, column=9, value=row.created_at.strftime("%Y-%m-%d %H:%M:%S")).alignment = cell_align
        ws.cell(row=idx, column=10, value="已录入").alignment = cell_align

    # 自动列宽
    for col in range(1, 11):
        ws.column_dimensions[chr(64+col)].width = 15

    # 保存到内存
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    # 文件名
    filename = f"检验记录_{date.today().isoformat()}.xlsx"

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
