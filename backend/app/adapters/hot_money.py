"""游资雷达适配器：东财龙虎榜。"""
from typing import Any

from .. import config, fallback
from ..akshare_client import run_ak, df_to_records
from ._base import fetch_with_cache

PANEL = "hot_money"


async def _fetch_lhb() -> list[dict]:
    """东方财富龙虎榜（当日）。"""
    df = await run_ak("stock_lhb_detail_em", date=_today())
    records = df_to_records(df)
    # 按净买入额降序
    records = sorted(records, key=lambda x: _safe_num(x.get("净买额", 0)), reverse=True)
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        result.append({
            "rank": i + 1,
            "code": str(r.get("代码", "")),
            "name": str(r.get("名称", "")),
            "price": _safe_num(r.get("收盘价", 0)),
            "change_pct": _safe_num(r.get("涨跌幅", 0)),
            "net_buy": _safe_num(r.get("净买额", 0)) / 1e4,  # 转万元
            "reason": str(r.get("上榜原因", "")),
        })
    return result


async def fetch_all() -> dict[str, dict]:
    return {
        "东方财富": await fetch_with_cache(
            PANEL, "东方财富", _fetch_lhb, fallback.mock_hot_money
        ),
        "同花顺": await fetch_with_cache(
            PANEL, "同花顺", _fetch_lhb, fallback.mock_hot_money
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
