#!/bin/bash
# MomentVault Gallery - Start Script

echo "🚀 启动 MomentVault..."

# Kill existing processes
kill $(lsof -t -i :8000) 2>/dev/null
kill $(lsof -t -i :3000) 2>/dev/null
sleep 1

# Start Backend
echo "📦 启动后端服务..."
cd "$(dirname "$0")/backend"
python3 main.py &
BACKEND_PID=$!
echo "后端 PID: $BACKEND_PID"

# Start Frontend
echo "🎨 启动前端服务..."
cd "$(dirname "$0")/frontend"
npx vite --host 0.0.0.0 --port 3000 &
FRONTEND_PID=$!
echo "前端 PID: $FRONTEND_PID"

sleep 3

echo ""
echo "✅ MomentVault Gallery 已启动！"
echo "   前端: http://localhost:3000"
echo "   后端: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"

# Wait
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" SIGINT SIGTERM
wait
