"""定时任务：盘后抓取榜单快照，盘中刷新榜顶。

策略（混合模式）：
- 盘中（9:30-15:00）每 2 分钟刷新热股榜/资金流（实时类）
- 盘后（15:30）抓一次全部板块快照存 SQLite
- 非交易日不执行
"""
import asyncio
import logging
from datetime import datetime
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from .adapters import ADAPTERS
from .cache import memory_cache

logger = logging.getLogger("share_radar.scheduler")
_scheduler: Optional[AsyncIOScheduler] = None


def _is_trading_time() -> bool:
    """判断当前是否为 A 股交易时段（周一至周五 9:30-11:30, 13:00-15:00）。"""
    now = datetime.now()
    if now.weekday() >= 5:  # 周末
        return False
    t = now.hour * 100 + now.minute
    return 930 <= t <= 1130 or 1300 <= t <= 1500


async def _refresh_snapshot_panel(panel: str) -> None:
    """刷新某板块的快照（清除缓存让其重新抓取）。"""
    if panel not in ADAPTERS:
        return
    try:
        # 清除该板块所有源的内存缓存
        for key in [k for k in memory_cache._store if k.startswith(f"{panel}:")]:
            memory_cache._store.pop(key, None)
        adapter = ADAPTERS[panel]
        await adapter.fetch_all()
        logger.info("snapshot refreshed: %s", panel)
    except Exception as e:
        logger.warning("refresh %s failed: %s", panel, e)


async def _refresh_realtime_panels() -> None:
    """盘中实时刷新：热股榜 + 资金流。"""
    if not _is_trading_time():
        return
    await _refresh_snapshot_panel("hot_stocks")
    await _refresh_snapshot_panel("capital_flow")


async def _refresh_all_snapshots() -> None:
    """盘后全量刷新所有快照板块。"""
    snapshot_panels = ["hot_stocks", "themes", "limit_up", "weekly_zt",
                       "hot_money", "capital_flow", "news"]
    for panel in snapshot_panels:
        await _refresh_snapshot_panel(panel)


def start_scheduler() -> AsyncIOScheduler:
    """启动定时任务。"""
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    _scheduler = AsyncIOScheduler()

    # 盘中每 2 分钟刷新实时类板块
    _scheduler.add_job(
        _refresh_realtime_panels,
        CronTrigger(minute="*/2"),
        id="realtime",
        max_instances=1,
    )

    # 盘后 15:30 全量刷新快照
    _scheduler.add_job(
        _refresh_all_snapshots,
        CronTrigger(hour=15, minute=30, day_of_week="mon-fri"),
        id="eod_snapshot",
        max_instances=1,
    )

    _scheduler.start()
    logger.info("scheduler started")
    return _scheduler


async def stop_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
