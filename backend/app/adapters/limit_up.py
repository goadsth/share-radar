"""连板天梯适配器：东财涨停板池。"""
from typing import Any

from .. import config, fallback
from ..akshare_client import run_ak, df_to_records
from ._base import fetch_with_cache

PANEL = "limit_up"


async def _fetch_zt_pool() -> list[dict]:
    """东方财富涨停板池（当日所有涨停股）。"""
    df = await run_ak("stock_zt_pool_em", date=_today())
    records = df_to_records(df)
    # 按连板数降序
    records = sorted(records, key=lambda x: _safe_num(x.get("连板数", 1)), reverse=True)
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        result.append({
            "rank": i + 1,
            "code": str(r.get("代码", "")),
            "name": str(r.get("名称", "")),
            "price": _safe_num(r.get("最新价", 0)),
            "change_pct": _safe_num(r.get("涨跌幅", 10)),
            "boards": int(_safe_num(r.get("连板数", 1))),
            "amount": _safe_num(r.get("成交额", 0)) / 1e8,  # 转亿元
        })
    return result


async def fetch_all() -> dict[str, dict]:
    return {
        "东方财富": await fetch_with_cache(
            PANEL, "东方财富", _fetch_zt_pool, fallback.mock_limit_up
        ),
        "同花顺": await fetch_with_cache(
            PANEL, "同花顺", _fetch_zt_pool, fallback.mock_limit_up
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
