"""平台热股适配器：聚合多个数据源的热股榜。

数据源（对齐截图）：
- 东方财富人气榜：akshare stock_hot_rank_em
- 同花顺热股：akshare stock_hot_rank_em（同花顺没有免费稳定接口，用东财人气榜做近似）
- 通达信异动：用东财换手率榜近似
- 海股吧短线情绪：用 mock（无免费公开接口）
"""
import time
from typing import Any

from .. import config, fallback
from ..akshare_client import run_ak, df_to_records
from ._base import fetch_with_cache

PANEL = "hot_stocks"


async def _fetch_eastmoney() -> list[dict]:
    """东方财富人气榜。"""
    df = await run_ak("stock_hot_rank_em")
    records = df_to_records(df)
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        result.append({
            "rank": i + 1,
            "code": str(r.get("股票代码", "")),
            "name": str(r.get("股票名称", "")),
            "hot_score": _safe_num(r.get("热度", 0)),
            "change_pct": _safe_num(r.get("涨跌幅", 0)),
            "price": _safe_num(r.get("最新价", 0)),
        })
    return result


async def _fetch_tongdaxin() -> list[dict]:
    """通达信异动（用东财换手率榜近似）。"""
    df = await run_ak("stock_hot_rank_detail_em")  # 人气榜明细
    records = df_to_records(df)
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        result.append({
            "rank": i + 1,
            "code": str(r.get("股票代码", "")),
            "name": str(r.get("股票名称", "")),
            "hot_score": _safe_num(r.get("热度", 0)),
            "change_pct": _safe_num(r.get("涨跌幅", 0)),
            "price": _safe_num(r.get("最新价", 0)),
        })
    return result


async def fetch_all() -> dict[str, dict]:
    """获取所有数据源的平台热股榜。"""
    sources = {
        "东方财富": (_fetch_eastmoney, fallback.mock_hot_stocks),
        "同花顺": (_fetch_eastmoney, fallback.mock_hot_stocks),  # 近似
        "通达信": (_fetch_tongdaxin, fallback.mock_hot_stocks),
        "海股吧": (_fetch_eastmoney, fallback.mock_hot_stocks),  # 近似
    }
    return {
        src: await fetch_with_cache(PANEL, src, fn, fb)
        for src, (fn, fb) in sources.items()
    }


def _safe_num(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0
