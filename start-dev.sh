#!/usr/bin/env bash
# ============================================================================
# defectcollect - 前后端本地开发启动脚本
# 用途：一键启动后端 (FastAPI/Uvicorn) + 前端 (Vite) 用于测试开发
# ============================================================================

set -euo pipefail

# ---------- 配色 ----------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

info()    { echo -e "${GREEN}[INFO]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}    $*"; }
error()   { echo -e "${RED}[ERROR]${NC}   $*"; }
header()  { echo -e "\n${CYAN}═══ $* ═══${NC}\n"; }

# ---------- 根目录 ----------
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend/pad"
DASHBOARD_DIR="$SCRIPT_DIR/frontend/dashboard"
PC_ADMIN_DIR="$SCRIPT_DIR/frontend/pc-admin"
VENV_DIR="$SCRIPT_DIR/venv"

BACKEND_PORT=8101
FRONTEND_PORT=8100  # PAD 前端
DASHBOARD_PORT=8200
PC_ADMIN_PORT=8300
PIDS=()

# ---------- 清理函数 ----------
cleanup() {
    warn "收到中断信号，正在停止进程 ..."
    for pid in "${PIDS[@]}"; do
        if kill -0 "$pid" 2>/dev/null; then
            kill "$pid" 2>/dev/null || true
        fi
    done
    # 等待子进程结束
    sleep 1
    for pid in "${PIDS[@]}"; do
        if kill -0 "$pid" 2>/dev/null; then
            kill -9 "$pid" 2>/dev/null || true
        fi
    done
    echo ""
    info "全部进程已停止。"
    exit 0
}
trap cleanup INT TERM

# ---------- 检查依赖 ----------
header "依赖检查"

# Python / venv
if [[ ! -d "$VENV_DIR" ]]; then
    error "虚拟环境不存在: $VENV_DIR"
    echo "请先运行: python3 -m venv venv && source venv/bin/activate && pip install -r backend/requirements.txt"
    exit 1
fi
VENV_PYTHON="$VENV_DIR/bin/python"
if ! "$VENV_PYTHON" -c "import fastapi" 2>/dev/null; then
    warn "FastAPI 未安装，正在自动安装依赖 ..."
    "$VENV_DIR/bin/pip" install -r "$BACKEND_DIR/requirements.txt" -q
fi

# Node / node_modules
if ! command -v node &>/dev/null; then
    error "Node.js 未安装，请先安装 Node.js (建议 18+)"
    exit 1
fi
if [[ ! -d "$FRONTEND_DIR/node_modules" ]]; then
    warn "前端 node_modules 不存在，正在安装依赖 ..."
    (cd "$FRONTEND_DIR" && npm install)
fi

# ---------- 端口检测与清理 ----------
# 检查端口是否被占用，如果被占用则自动 kill 掉占用进程
check_and_kill_port() {
    local port=$1
    local label=$2
    if lsof -i :"$port" -sTCP:LISTEN &>/dev/null; then
        warn "端口 $port ($label) 已被占用，正在清理..."
        local pids
        pids=$(lsof -i :"$port" -sTCP:LISTEN -t 2>/dev/null)
        if [[ -n "$pids" ]]; then
            for pid in $pids; do
                warn "  终止进程 PID=$pid ($(ps -p $pid -o comm= 2>/dev/null || echo 'unknown'))"
                kill "$pid" 2>/dev/null || true
            done
            # 等待进程退出
            sleep 1
            for pid in $pids; do
                if kill -0 "$pid" 2>/dev/null; then
                    warn "  强制终止 PID=$pid"
                    kill -9 "$pid" 2>/dev/null || true
                fi
            done
            # 再等一下确保端口释放
            sleep 0.5
        fi
        # 最终确认端口已释放
        if lsof -i :"$port" -sTCP:LISTEN &>/dev/null; then
            error "端口 $port 清理失败，请手动释放"
            exit 1
        fi
        info "端口 $port 已释放"
    fi
}

check_and_kill_port "$BACKEND_PORT" "后端 (FastAPI)"
check_and_kill_port "$FRONTEND_PORT" "PAD 前端 (Vite)"
check_and_kill_port "$DASHBOARD_PORT" "大屏前端 (Vite)"
check_and_kill_port "$PC_ADMIN_PORT" "管理端 (Vite)"

# ---------- 启动后端 ----------
header "启动后端"
info "目录: $BACKEND_DIR"
info "地址: http://localhost:$BACKEND_PORT"
info "API 文档: http://localhost:$BACKEND_PORT/docs"
info "健康检查: http://localhost:$BACKEND_PORT/health"

cd "$BACKEND_DIR"
$VENV_DIR/bin/uvicorn main:app --host 0.0.0.0 --port "$BACKEND_PORT" --reload &
BACKEND_PID=$!
PIDS+=($BACKEND_PID)
info "后端 PID: $BACKEND_PID"

# 等待后端就绪
echo -n "  等待后端就绪"
for i in $(seq 1 30); do
    if curl -s http://localhost:$BACKEND_PORT/health &>/dev/null; then
        echo " ✓"
        break
    fi
    echo -n "."
    sleep 0.3
done
if ! curl -s http://localhost:$BACKEND_PORT/health &>/dev/null; then
    error "后端启动超时"
    cleanup
fi

# ---------- 启动大屏前端 ----------
header "启动大屏前端"
info "目录: $DASHBOARD_DIR"
info "地址: http://localhost:$DASHBOARD_PORT"

cd "$DASHBOARD_DIR"
if [[ -d "node_modules" ]]; then
    npm run dev &
    DASHBOARD_PID=$!
    PIDS+=($DASHBOARD_PID)
    info "大屏前端 PID: $DASHBOARD_PID"

    # 等待大屏前端就绪
    echo -n "  等待大屏前端就绪"
    for i in $(seq 1 60); do
        if curl -s http://localhost:$DASHBOARD_PORT &>/dev/null; then
            echo " ✓"
            break
        fi
        echo -n "."
        sleep 0.3
    done
    if ! curl -s http://localhost:$DASHBOARD_PORT &>/dev/null; then
        warn "大屏前端启动较慢或无直接 HTML 响应（Vite 可能仍在工作）"
    fi
else
    warn "大屏前端 node_modules 不存在，跳过启动"
fi

# ---------- 启动管理端 ----------
header "启动管理端"
info "目录: $PC_ADMIN_DIR"
info "地址: http://localhost:$PC_ADMIN_PORT"

cd "$PC_ADMIN_DIR"
if [[ -d "node_modules" ]]; then
    npm run dev &
    PC_ADMIN_PID=$!
    PIDS+=($PC_ADMIN_PID)
    info "管理端 PID: $PC_ADMIN_PID"

    # 等待管理端就绪
    echo -n "  等待管理端就绪"
    for i in $(seq 1 60); do
        if curl -s http://localhost:$PC_ADMIN_PORT &>/dev/null; then
            echo " ✓"
            break
        fi
        echo -n "."
        sleep 0.3
    done
    if ! curl -s http://localhost:$PC_ADMIN_PORT &>/dev/null; then
        warn "管理端启动较慢或无直接 HTML 响应（Vite 可能仍在工作）"
    fi
else
    warn "管理端 node_modules 不存在，跳过启动"
fi

# ---------- 启动 PAD 前端 ----------
header "启动 PAD 前端"
info "目录: $FRONTEND_DIR"
info "地址: http://localhost:$FRONTEND_PORT"

cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!
PIDS+=($FRONTEND_PID)
info "PAD 前端 PID: $FRONTEND_PID"

# 等待 PAD 前端就绪
echo -n "  等待 PAD 前端就绪"
for i in $(seq 1 60); do
    if curl -s http://localhost:$FRONTEND_PORT &>/dev/null; then
        echo " ✓"
        break
    fi
    echo -n "."
    sleep 0.3
done
if ! curl -s http://localhost:$FRONTEND_PORT &>/dev/null; then
    warn "PAD 前端启动较慢或无直接 HTML 响应（Vite 可能仍在工作）"
fi

# ---------- 运行完毕 ----------
header "开发环境已启动"
echo ""
echo "  ${CYAN}┌───────────────────────────────────────────────────────────┐${NC}"
echo "  ${CYAN}│  服务访问地址                                             │${NC}"
echo "  ${CYAN}├───────────────────────────────────────────────────────────┤${NC}"
echo "  ${CYAN}│${NC}  后端服务 (FastAPI)         http://localhost:$BACKEND_PORT        ${CYAN}│${NC}"
echo "  ${CYAN}│${NC}  API 文档 (Swagger)         http://localhost:$BACKEND_PORT/docs     ${CYAN}│${NC}"
echo "  ${CYAN}│${NC}  健康检查                   http://localhost:$BACKEND_PORT/health    ${CYAN}│${NC}"
echo "  ${CYAN}│${NC}  WebSocket 推送端点         ws://localhost:$BACKEND_PORT/ws/dashboard ${CYAN}│${NC}"
echo "  ${CYAN}│${NC}  大屏前端 (Dashboard)       http://localhost:$DASHBOARD_PORT      ${CYAN}│${NC}"
echo "  ${CYAN}│${NC}  管理端 (PC Admin)          http://localhost:$PC_ADMIN_PORT     ${CYAN}│${NC}"
echo "  ${CYAN}│${NC}  PAD 前端 (作业端)          http://localhost:$FRONTEND_PORT      ${CYAN}│${NC}"
echo "  ${CYAN}└───────────────────────────────────────────────────────────┘${NC}"
echo ""
echo "  ${YELLOW}进程:${NC}  后端 PID=$BACKEND_PID, 大屏 PID=$DASHBOARD_PID, 管理端 PID=$PC_ADMIN_PID, PAD 前端 PID=$FRONTEND_PID"
echo "  ${YELLOW}停止:${NC}  Ctrl+C"
echo ""
echo "  日志输出："
echo "    - 后端输出：上方控制台 (Uvicorn reload 模式)"
echo "    - 大屏前端输出：上方控制台 (Vite dev server)"
echo "    - 管理端输出：上方控制台 (Vite dev server)"
echo "    - PAD 前端输出：上方控制台 (Vite dev server)"
echo ""
info "按 Ctrl+C 停止所有服务"

# 等待所有后台进程
wait
