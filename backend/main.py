from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import json
from models.base import SessionLocal
from models.core import User, Station, DefectType, Session as SessionModel, DefectRecord
from schemas.defect import Session as SessionSchema
from schemas.station import Station as StationSchema, DefectType as DefectTypeSchema
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

# --- 数据库连接 ---
# 注意：SessionLocal 包含引擎配置

# --- WebSocket 管理 ---
class ConnectionManager:
    def __init__(self):
        # 存储所有连接的大屏客户端
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        # 向所有连接的大屏客户端推送数据
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                # 如果某些连接断开但未从列表中移除，忽略它
                pass

# 实例化全局管理器
manager = ConnectionManager()

# --- FastAPI 初始化 ---
app = FastAPI(
    title="MLCC 外观检数字化采集系统 API",
    description="后端服务接口，负责数据采集、实时推送及管理后台",
    version="v1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 数据库依赖 ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- 基础路由 ---
@app.get("/")
async def root():
    return {"message": "MLCC 数字化采集系统 API 运行中"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "v1.0.0"}

# --- WebSocket 路由 ---
@app.websocket("/ws/dashboard")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # 保持连接活跃，接收客户端可能发送的消息（虽然现在主要是推送）
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# --- 核心业务路由导入 ---
# 我们将使用 include_router 来组合路由
from api.core_v1 import router as core_router
app.include_router(core_router)

# --- 统计路由 ---
from api.stats_v1 import router as stats_router
app.include_router(stats_router)

# --- 记录筛选与聚合统计路由 (任务 2.5, 2.6) ---
from api.records_v1 import router as records_v1_router
app.include_router(records_v1_router)

# --- 广播逻辑 Hook ---
# 注意：为了让 core_v1 中的记录插入能触发广播，
# 我们可以重写/装饰核心录入接口，或者通过中间件处理。
# 这里我们采用最直接的策略：在 core_v1 中显式调用 manager.broadcast

# --- 启动入口 ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8101)
