"""一周涨停适配器：东财强势股池。"""
from typing import Any

from .. import config, fallback
from ..akshare_client import run_ak, df_to_records
from ._base import fetch_with_cache

PANEL = "weekly_zt"


async def _fetch_strong_pool() -> list[dict]:
    """东方财富强势股池（连续多日上涨/涨停）。"""
    df = await run_ak("stock_zt_pool_strong_em", date=_today())
    records = df_to_records(df)
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        result.append({
            "rank": i + 1,
            "code": str(r.get("代码", "")),
            "name": str(r.get("名称", "")),
            "price": _safe_num(r.get("最新价", 0)),
            "change_pct": _safe_num(r.get("涨跌幅", 0)),
            "amount": _safe_num(r.get("成交额", 0)) / 1e8,
        })
    return result


async def fetch_all() -> dict[str, dict]:
    return {
        "东方财富": await fetch_with_cache(
            PANEL, "东方财富", _fetch_strong_pool, fallback.mock_weekly_zt
        ),
        "同花顺": await fetch_with_cache(
            PANEL, "同花顺", _fetch_strong_pool, fallback.mock_weekly_zt
        ),
    }


def _today() -> str:
    from datetime import datetime
    return datetime.now().strftime("%Y%m%d")


def _safe_num(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0
