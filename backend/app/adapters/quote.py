"""实时行情适配器：腾讯 qt.gtimg.cn（已验证 HTTP 200）+ 新浪兜底。

腾讯接口格式：
    v_sh600519="1~贵州茅台~600519~1800.00~1790.00~1795.00~..."
字段以 ~ 分隔，索引：
    1: 名称, 2: 代码, 3: 当前价, 4: 昨收, 5: 今开, 6: 成交量(手),
    30: 涨跌, 32: 涨跌幅, 33: 最高, 34: 最低
"""
import time
from typing import Any

from .. import config, fallback
from ..http_client import fetch_text
from ..cache import memory_cache


async def fetch_quotes(codes: list[str]) -> list[dict]:
    """批量获取实时行情。

    Args:
        codes: 股票代码列表，例如 ["600519", "000001"]
    Returns:
        行情列表
    """
    if not codes:
        return []

    cache_key = f"quote:{','.join(codes)}"
    cached = memory_cache.get(cache_key)
    if cached is not None:
        return cached

    # 优先腾讯
    data = await _fetch_tencent(codes)
    if not data:
        # 兜底新浪
        data = await _fetch_sina(codes)
    if not data:
        data = fallback.mock_quote(codes)

    memory_cache.set(cache_key, data, config.TTL_REALTIME)
    return data


async def _fetch_tencent(codes: list[str]) -> list[dict]:
    """腾讯行情。code 需加 sh/sz 前缀。"""
    prefixed = [_prefix(c) for c in codes]
    url = f"https://qt.gtimg.cn/q={','.join(prefixed)}"
    text = await fetch_text(url)
    if not text:
        return []
    return _parse_tencent(text)


async def _fetch_sina(codes: list[str]) -> list[dict]:
    """新浪行情兜底。"""
    prefixed = [_prefix(c) for c in codes]
    url = f"https://hq.sinajs.cn/list={','.join(prefixed)}"
    text = await fetch_text(url, headers=config.HEADERS["sina"])
    if not text:
        return []
    return _parse_sina(text)


def _prefix(code: str) -> str:
    """6 位代码加交易所前缀。"""
    code = code.zfill(6)
    if code.startswith(("60", "68", "9")):
        return f"sh{code}"
    return f"sz{code}"


def _parse_tencent(text: str) -> list[dict]:
    """解析腾讯行情返回。"""
    result = []
    for line in text.strip().split("\n"):
        line = line.strip()
        if "=" not in line or "~" not in line:
            continue
        try:
            content = line.split('="', 1)[1].rstrip('";')
            parts = content.split("~")
            if len(parts) < 35:
                continue
            result.append({
                "code": parts[2],
                "name": parts[1],
                "price": _safe(parts[3]),
                "prev_close": _safe(parts[4]),
                "open": _safe(parts[5]),
                "change": _safe(parts[31]),
                "change_pct": _safe(parts[32]),
                "high": _safe(parts[33]),
                "low": _safe(parts[34]),
                "volume": _safe(parts[6]) * 100,  # 手 -> 股
                "updated": int(time.time()),
                "source": "腾讯",
            })
        except Exception:
            continue
    return result


def _parse_sina(text: str) -> list[dict]:
    """解析新浪行情返回。"""
    result = []
    for line in text.strip().split("\n"):
        line = line.strip()
        if "=" not in line:
            continue
        try:
            code = line.split("=")[0].split("_")[-1]
            content = line.split('="')[1].rstrip('";')
            parts = content.split(",")
            if len(parts) < 10:
                continue
            price = _safe(parts[3])
            prev_close = _safe(parts[2])
            change = round(price - prev_close, 2) if price and prev_close else 0
            change_pct = round(change / prev_close * 100, 2) if prev_close else 0
            result.append({
                "code": code[2:] if code.startswith(("sh", "sz")) else code,
                "name": parts[0],
                "price": price,
                "prev_close": prev_close,
                "open": _safe(parts[1]),
                "change": change,
                "change_pct": change_pct,
                "high": _safe(parts[4]),
                "low": _safe(parts[5]),
                "volume": _safe(parts[8]),
                "updated": int(time.time()),
                "source": "新浪",
            })
        except Exception:
            continue
    return result


def _safe(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0
