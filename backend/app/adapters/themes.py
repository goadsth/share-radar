"""热门题材适配器：东财概念板块涨幅榜。"""
from typing import Any

from .. import config, fallback
from ..akshare_client import run_ak, df_to_records
from ._base import fetch_with_cache

PANEL = "themes"


async def _fetch_concept_board() -> list[dict]:
    """东方财富概念板块涨幅榜。"""
    df = await run_ak("stock_board_concept_name_em")
    records = df_to_records(df)
    # 按涨跌幅降序
    records = sorted(records, key=lambda x: _safe_num(x.get("涨跌幅", 0)), reverse=True)
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        result.append({
            "rank": i + 1,
            "name": str(r.get("板块名称", "")),
            "code": str(r.get("板块代码", "")),
            "change_pct": _safe_num(r.get("涨跌幅", 0)),
            "leaders": _parse_leaders(r.get("领涨股票", "")),
            "leader_change": _safe_num(r.get("领涨股票-涨跌幅", 0)),
        })
    return result


async def fetch_all() -> dict[str, dict]:
    return {
        "东方财富": await fetch_with_cache(
            PANEL, "东方财富", _fetch_concept_board, fallback.mock_themes
        ),
        "同花顺": await fetch_with_cache(
            PANEL, "同花顺", _fetch_concept_board, fallback.mock_themes
        ),
        "通达信": await fetch_with_cache(
            PANEL, "通达信", _fetch_concept_board, fallback.mock_themes
        ),
        "海股吧": await fetch_with_cache(
            PANEL, "海股吧", _fetch_concept_board, fallback.mock_themes
        ),
    }


def _safe_num(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def _parse_leaders(v: Any) -> list[str]:
    if not v:
        return []
    return [s.strip() for s in str(v).split(",") if s.strip()][:3]
