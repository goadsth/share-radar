"""适配器公共工具：统一的字段映射、缓存包装、降级逻辑。"""
import time
from typing import Any, Callable, Awaitable

from .. import config
from ..cache import memory_cache, save_snapshot, load_all_snapshots


async def fetch_with_cache(
    panel: str,
    source: str,
    fetcher: Callable[[], Awaitable[list[dict]]],
    fallback: Callable[[], list[dict]],
    ttl: int = config.TTL_SNAPSHOT,
) -> dict:
    """统一的数据获取流程：内存缓存 -> 真实数据源 -> 快照兜底 -> mock。

    Args:
        panel: 板块 key
        source: 数据源名称（东方财富/同花顺/...）
        fetcher: 异步获取真实数据的函数
        fallback: 同步生成 mock 数据的函数
        ttl: 内存缓存时长

    Returns:
        {"source": ..., "data": [...], "updated": ts, "live": bool}
    """
    cache_key = f"{panel}:{source}"
    cached = memory_cache.get(cache_key)
    if cached is not None:
        return cached

    live = False
    data: list[dict] = []
    try:
        data = await fetcher()
        if data:
            data = data[: config.PAGE_SIZE]
            save_snapshot(panel, source, data)
            live = True
    except Exception:
        data = []

    # 真实数据失败 -> 尝试 SQLite 快照
    if not data:
        snaps = load_all_snapshots(panel)
        if source in snaps:
            data = snaps[source]["data"]
            live = False  # 标记为非实时
        else:
            # 最后兜底：mock
            data = fallback()

    result = {
        "source": source,
        "data": data,
        "updated": time.time(),
        "live": live,
    }
    memory_cache.set(cache_key, result, ttl)
    return result
