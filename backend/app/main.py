"""FastAPI 主入口。

开发：uvicorn app.main:app --reload --port 8000
生产（Docker）：容器内直接 uvicorn --host 0.0.0.0 --port $PORT
"""
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .api import router as api_router
from .cache import init_db
from .scheduler import start_scheduler, stop_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("share_radar")

# 生产环境前端构建产物路径（Docker 构建阶段放入此目录）
FRONTEND_DIST = Path(os.getenv("FRONTEND_DIST", "../frontend/dist"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动时初始化数据库和定时任务。"""
    init_db()
    start_scheduler()
    logger.info("Share Radar backend started")
    yield
    await stop_scheduler()
    logger.info("Share Radar backend stopped")


app = FastAPI(
    title="Share Radar API",
    description="多源热股与题材雷达",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS（开发环境允许前端 dev server 跨域）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API 路由（必须在静态文件挂载之前）
app.include_router(api_router)


@app.get("/health")
async def health() -> dict:
    return {"status": "healthy"}


# ========== 生产环境：托管前端静态文件 ==========
if FRONTEND_DIST.exists() and FRONTEND_DIST.is_dir():
    # 挂载前端构建产物的 assets 子目录
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
        logger.info("Frontend assets mounted from %s", assets_dir)

    # 所有非 API、非静态路径 → 返回 index.html（SPA 路由）
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        index_path = FRONTEND_DIST / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return {"error": "frontend not built"}


@app.get("/")
async def root() -> dict:
    """API 根端点（如果没有挂载前端静态文件时显示）。"""
    return {"name": "Share Radar API", "status": "ok", "docs": "/docs"}
