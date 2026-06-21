"""快讯舆情适配器：财联社/新华财经快讯。"""
import time
from typing import Any

from .. import config, fallback
from ..akshare_client import run_ak, df_to_records
from ._base import fetch_with_cache

PANEL = "news"


async def _fetch_cailian() -> list[dict]:
    """财联社电报。"""
    df = await run_ak("stock_info_global_em")
    records = df_to_records(df)
    result = []
    for i, r in enumerate(records[:config.PAGE_SIZE]):
        ts = _parse_time(r.get("发布时间", r.get("时间", "")))
        result.append({
            "title": str(r.get("标题", r.get("内容", ""))),
            "content": str(r.get("内容", ""))[:200],
            "source": "财联社",
            "time": ts,
            "important": _is_important(r.get("标题", "")),
        })
    return result


async def fetch_all() -> dict[str, dict]:
    return {
        "财联社": await fetch_with_cache(
            PANEL, "财联社", _fetch_cailian, fallback.mock_news, ttl=config.TTL_NEWS
        ),
        "新华财经": await fetch_with_cache(
            PANEL, "新华财经", _fetch_cailian, fallback.mock_news, ttl=config.TTL_NEWS
        ),
    }


def _parse_time(v: Any) -> int:
    """把 '2024-01-01 12:00:00' 转成时间戳。"""
    if not v:
        return int(time.time())
    try:
        from datetime import datetime
        return int(datetime.strptime(str(v)[:19], "%Y-%m-%d %H:%M:%S").timestamp())
    except Exception:
        return int(time.time())


def _is_important(title: str) -> bool:
    keywords = ["利好", "重大", "突破", "涨停", "政策", "央行", "财政"]
    return any(k in str(title) for k in keywords)
