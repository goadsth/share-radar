#!/usr/bin/env bash
# Share Radar 本地一键启动脚本
# 用法：./dev.sh
# 会同时启动后端（uvicorn :8000）和前端（vite :5173）

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

# 把用户级 Python bin 加入 PATH（uvicorn/fastapi 可能装在这里）
export PATH="$HOME/Library/Python/3.9/bin:$HOME/.local/bin:$PATH"

# 清理函数：退出时杀掉所有子进程
cleanup() {
    echo ""
    echo "🛑 正在停止所有服务..."
    [[ -n "$BACKEND_PID" ]] && kill "$BACKEND_PID" 2>/dev/null
    [[ -n "$FRONTEND_PID" ]] && kill "$FRONTEND_PID" 2>/dev/null
    wait 2>/dev/null
    echo "✅ 已停止"
}
trap cleanup EXIT INT TERM

# 检查端口是否被占用
check_port() {
    if lsof -iTCP:"$1" -sTCP:LISTEN -n -P >/dev/null 2>&1; then
        echo "⚠️  端口 $1 已被占用，请先释放"
        return 1
    fi
}

echo "🔍 检查环境..."
check_port 8000 || exit 1
check_port 5173 || exit 1

# 检查后端依赖
echo "📦 检查后端依赖..."
cd "$BACKEND"
if ! python3 -c "import fastapi, uvicorn, akshare, httpx, apscheduler" 2>/dev/null; then
    echo "安装后端依赖..."
    pip3 install -r requirements.txt
fi

# 检查前端依赖
echo "📦 检查前端依赖..."
cd "$FRONTEND"
if [ ! -d node_modules ]; then
    echo "安装前端依赖..."
    npm install
fi

echo ""
echo "🚀 启动后端 (http://127.0.0.1:8000) ..."
cd "$BACKEND"
uvicorn app.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

# 等待后端就绪
echo "⏳ 等待后端启动..."
for i in $(seq 1 20); do
    if curl -s http://127.0.0.1:8000/health >/dev/null 2>&1; then
        echo "✅ 后端已就绪"
        break
    fi
    sleep 1
done

echo ""
echo "🚀 启动前端 (http://localhost:5173) ..."
cd "$FRONTEND"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "================================================"
echo "🎉 Share Radar 已启动！"
echo ""
echo "   📊 前端界面:  http://localhost:5173"
echo "   🔌 后端 API:  http://127.0.0.1:8000"
echo "   📖 API 文档:  http://127.0.0.1:8000/docs"
echo ""
echo "   按 Ctrl+C 停止所有服务"
echo "================================================"
echo ""

wait
