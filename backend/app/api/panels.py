"""API 路由集合：8 个板块统一通过 /api/panels/{panel} 访问。"""
from fastapi import APIRouter, Query

from ..adapters import ADAPTERS
from ..adapters import quote as quote_adapter
from .. import config

router = APIRouter(prefix="/api", tags=["panels"])


@router.get("/panels")
async def list_panels() -> dict:
    """列出所有板块（给前端渲染标签栏）。"""
    return {
        "panels": [
            {"key": k, "title": v}
            for k, v in config.PANEL_TITLES.items()
        ],
        "sources": config.SOURCE_ORDER,
    }


@router.get("/panels/{panel}")
async def get_panel(panel: str) -> dict:
    """获取某板块所有数据源的数据。

    Args:
        panel: 板块 key（hot_stocks/themes/...）
    """
    if panel not in ADAPTERS:
        return {"error": "unknown panel", "panel": panel}
    adapter = ADAPTERS[panel]
    data = await adapter.fetch_all()
    return {
        "panel": panel,
        "title": config.PANEL_TITLES.get(panel, panel),
        "sources": list(data.values()),
    }


@router.get("/quote")
async def get_quote(codes: str = Query(..., description="逗号分隔的股票代码")) -> dict:
    """批量获取实时行情。

    用法：/api/quote?codes=600519,000001
    """
    code_list = [c.strip() for c in codes.split(",") if c.strip()]
    data = await quote_adapter.fetch_quotes(code_list)
    return {"quotes": data}
