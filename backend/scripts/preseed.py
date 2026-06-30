import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.base import engine
from models.core import User, Station, DefectType
from sqlalchemy.orm import Session

def preseed():
    db = Session(engine)
    try:
        if not db.query(User).filter_by(name="张三").first():
            db.add(User(name="张三"))
        if not db.query(User).filter_by(name="李四").first():
            db.add(User(name="李四"))

        if not db.query(Station).filter_by(code="A01").first():
            db.add(Station(code="A01", name="外观检 1 号机"))
        if not db.query(Station).filter_by(code="A02").first():
            db.add(Station(code="A02", name="外观检 2 号机"))
        if not db.query(Station).filter_by(code="B01").first():
            db.add(Station(code="B01", name="外观检 3 号机"))

        defects = [
            ("CR", "裂纹 (Cracking)"),
            ("CP", "缺口 (Chipping)"),
            ("BR", "破损 (Breakage)"),
            ("OX", "氧化 (Oxidation)"),
            ("DM", "尺寸超差 (Dimension)"),
            ("CO", "颜色异常 (Color)"),
            ("EL", "电极缺陷 (Electrode)"),
            ("CN", "脏污 (Contamination)"),
        ]
        for code, name in defects:
            if not db.query(DefectType).filter_by(code=code).first():
                db.add(DefectType(code=code, name=name))

        db.commit()
        print("✅ 预置完成")
        print(f"   操作员: {db.query(User).count()} 人")
        print(f"   工位:   {db.query(Station).count()} 个")
        print(f"   不良类型: {db.query(DefectType).count()} 项")
    finally:
        db.close()

if __name__ == "__main__":
    preseed()
