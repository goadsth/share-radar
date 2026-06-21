"""资金异动适配器：东财个股资金流排名。"""
from typing import Any

from .. import config, fallback
from ..akshare_client import run_ak, df_to_records
from ._base import fetch_with_cache

PANEL = "capital_flow"


async def _fetch_capital_flow() -> list[dict]:
    """东方财富今日个股资金流排名（按主力净流入）。"""
    df = await run_ak("stock_individual_fund_flow_rank", indicator="今日")
    records = df_to_records(df)
    # 去掉空头数据，按主力净流入降序
    records = [
        r for r in records
        if str(r.get("代码", "")).isdigit() and _safe_num(r.get("主力净流入-净额", 0)) != 0
    ]
    records = sorted(
        records,
        key=lambda x: _safe_num(x.get("主力净流入-净额", 0)),
        reverse=True,
    )
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        result.append({
            "rank": i + 1,
            "code": str(r.get("代码", "")),
            "name": str(r.get("名称", "")),
            "price": _safe_num(r.get("最新价", 0)),
            "change_pct": _safe_num(r.get("涨跌幅", 0)),
            "net_flow": _safe_num(r.get("主力净流入-净额", 0)) / 1e8,  # 转亿元
            "net_pct": _safe_num(r.get("主力净流入-净占比", 0)),
        })
    return result


async def fetch_all() -> dict[str, dict]:
    return {
        "东方财富": await fetch_with_cache(
            PANEL, "东方财富", _fetch_capital_flow, fallback.mock_capital_flow
        ),
        "同花顺": await fetch_with_cache(
            PANEL, "同花顺", _fetch_capital_flow, fallback.mock_capital_flow
        ),
    }


def _safe_num(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0
