"""缓存层：内存 TTL 缓存 + SQLite 持久化快照。

- 内存缓存：实时行情/榜单数据，带 TTL，进程内共享
- SQLite：盘后快照，进程重启后仍可用，作为接口降级时的兜底数据
"""
import json
import sqlite3
import threading
import time
from typing import Any, Optional

from . import config


# ---------- 内存 TTL 缓存 ----------
class TTLCache:
    """简易线程安全的 TTL 缓存。"""

    def __init__(self) -> None:
        self._store: dict[str, tuple[float, Any]] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            item = self._store.get(key)
            if item is None:
                return None
            expire_at, value = item
            if time.time() > expire_at:
                self._store.pop(key, None)
                return None
            return value

    def set(self, key: str, value: Any, ttl: int) -> None:
        with self._lock:
            self._store[key] = (time.time() + ttl, value)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


memory_cache = TTLCache()


# ---------- SQLite 持久化 ----------
_db_lock = threading.Lock()


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """初始化快照表。"""
    with _db_lock, _get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS snapshots (
                panel    TEXT NOT NULL,
                source   TEXT NOT NULL,
                payload  TEXT NOT NULL,
                updated  REAL NOT NULL,
                PRIMARY KEY (panel, source)
            )
            """
        )
        conn.commit()


def save_snapshot(panel: str, source: str, payload: Any) -> None:
    """保存某板块某数据源的快照。"""
    with _db_lock, _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO snapshots (panel, source, payload, updated)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(panel, source) DO UPDATE SET
                payload = excluded.payload,
                updated = excluded.updated
            """,
            (panel, source, json.dumps(payload, ensure_ascii=False), time.time()),
        )
        conn.commit()


def load_snapshot(panel: str, source: str) -> Optional[tuple[Any, float]]:
    """读取快照，返回 (payload, updated_timestamp)，无则 None。"""
    with _db_lock, _get_conn() as conn:
        row = conn.execute(
            "SELECT payload, updated FROM snapshots WHERE panel=? AND source=?",
            (panel, source),
        ).fetchone()
    if row is None:
        return None
    return json.loads(row["payload"]), row["updated"]


def load_all_snapshots(panel: str) -> dict[str, dict]:
    """读取某板块下所有数据源的快照，返回 {source: {data, updated}}。"""
    result: dict[str, dict] = {}
    with _db_lock, _get_conn() as conn:
        rows = conn.execute(
            "SELECT source, payload, updated FROM snapshots WHERE panel=?",
            (panel,),
        ).fetchall()
    for row in rows:
        result[row["source"]] = {
            "data": json.loads(row["payload"]),
            "updated": row["updated"],
        }
    return result
