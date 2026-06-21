# ============================================================
# Share Radar - 多阶段 Docker 构建
# Stage 1: Node 构建 React 前端
# Stage 2: Python 运行 FastAPI 后端 + 托管前端静态文件
# ============================================================

# ---------- Stage 1: 构建前端 ----------
FROM node:20-alpine AS frontend-builder

WORKDIR /build/frontend
COPY frontend/package*.json ./
RUN npm ci --production=false
COPY frontend/ ./
RUN npm run build

# ---------- Stage 2: 后端 + 静态文件 ----------
FROM python:3.11-slim

WORKDIR /app

# 系统依赖（akshare 需要的编译工具）
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc g++ && \
    rm -rf /var/lib/apt/lists/*

# Python 依赖
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 后端代码
COPY backend/app/ ./app/

# 从 Stage 1 复制前端构建产物
COPY --from=frontend-builder /build/frontend/dist ./frontend-dist/

# 环境变量
ENV FRONTEND_DIST=/app/frontend-dist
ENV PYTHONUNBUFFERED=1
ENV PORT=10000
ENV ENABLE_AKSHARE=1

EXPOSE 10000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "10000"]
