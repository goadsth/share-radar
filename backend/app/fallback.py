"""降级数据（mock）：所有适配器在真实数据源不可用时返回的兜底数据。

数据风格对齐截图：AI 算力/半导体/高速连接主线。
仅用于本地调试和接口展示，非真实行情。
"""
import time
from typing import Any

# 共享的个股池（对齐截图主线：AI 硬件 + 半导体国产替代 + 高速连接）
_STOCK_POOL = [
    ("601138", "工业富联"),
    ("300308", "中际旭创"),
    ("300502", "新易盛"),
    ("688256", "寒武纪"),
    ("000977", "浪潮信息"),
    ("300476", "胜宏科技"),
    ("002463", "沪电股份"),
    ("002130", "沃尔核材"),
    ("002600", "领益智造"),
    ("002371", "北方华创"),
    ("688981", "中芯国际"),
    ("600418", "江淮汽车"),
]


def _stock(code: str, name: str, **extra: Any) -> dict:
    """构造个股数据。"""
    base = {
        "code": code,
        "name": name,
        "price": round(10 + (int(code[:3]) % 100) + (hash(name) % 1000) / 10, 2),
        "change_pct": round(((hash(name + code) % 1000) - 400) / 100, 2),
    }
    base.update(extra)
    return base


def mock_hot_stocks() -> list[dict]:
    """平台热股榜（降级）。"""
    return [
        {"rank": i + 1, **_stock(c, n, hot_score=100 - i * 7)}
        for i, (c, n) in enumerate(_STOCK_POOL[:10])
    ]


def mock_themes() -> list[dict]:
    """热门题材榜（降级）。"""
    themes = [
        ("AI算力", 5.23), ("光模块", 4.87), ("PCB概念", 4.12),
        ("半导体", 3.56), ("国产芯片", 3.21), ("CPO概念", 2.98),
        ("液冷服务器", 2.65), ("高速连接", 2.34), ("存储芯片", 1.87),
        ("脑机接口", 1.45),
    ]
    return [
        {"rank": i + 1, "name": name, "change_pct": pct,
         "leaders": [_STOCK_POOL[i % len(_STOCK_POOL)][1]]}
        for i, (name, pct) in enumerate(themes)
    ]


def mock_limit_up() -> list[dict]:
    """连板天梯（降级）。"""
    boards = [
        (5, "中际旭创", "300308"), (4, "新易盛", "300502"),
        (3, "寒武纪", "688256"), (3, "胜宏科技", "300476"),
        (2, "沪电股份", "002463"), (2, "沃尔核材", "002130"),
        (2, "工业富联", "601138"), (1, "浪潮信息", "000977"),
    ]
    return [
        {"rank": i + 1, "boards": b, "name": n, "code": c,
         "price": round(20 + b * 5, 2), "change_pct": 10.0}
        for i, (b, n, c) in enumerate(boards)
    ]


def mock_weekly_zt() -> list[dict]:
    """一周涨停统计（降级）。"""
    return [
        {"rank": i + 1, "name": n, "code": c, "zt_count": (10 - i),
         "change_pct": round(15 + i * 2, 2)}
        for i, (c, n) in enumerate(_STOCK_POOL[:8])
    ]


def mock_hot_money() -> list[dict]:
    """游资雷达/龙虎榜（降级）。"""
    seats = ["炒股养家", "章盟主", "赵老哥", "作手新一", "佛山系", "欢乐海"]
    return [
        {"rank": i + 1, "name": n, "code": c, "seat": seats[i % len(seats)],
         "net_buy": round(-3000 + i * 1500, 0)}
        for i, (c, n) in enumerate(_STOCK_POOL[:8])
    ]


def mock_capital_flow() -> list[dict]:
    """资金异动榜（降级）。"""
    return [
        {"rank": i + 1, "name": n, "code": c,
         "net_flow": round((hash(n) % 100000) - 50000, 0) / 100,
         "change_pct": round(((hash(n + c) % 1000) - 400) / 100, 2)}
        for i, (c, n) in enumerate(_STOCK_POOL[:10])
    ]


def mock_news() -> list[dict]:
    """快讯舆情（降级）。"""
    items = [
        ("半导体设备国产化提速，产业链订单饱满", "财联社"),
        ("AI算力需求持续高景气，光模块板块走强", "财联社"),
        ("央行：保持流动性合理充裕", "新华财经"),
        ("财政部发布最新减税降费政策", "新华财经"),
        ("液冷技术成数据中心新趋势", "财联社"),
        ("国产芯片突破，相关概念股活跃", "财联社"),
        ("存储芯片价格回暖，厂商盈利改善", "新华财经"),
    ]
    now = time.time()
    return [
        {"title": t, "source": s, "time": int(now - i * 600),
         "important": i < 3}
        for i, (t, s) in enumerate(items)
    ]


def mock_quote(codes: list[str]) -> list[dict]:
    """个股实时行情（降级）。"""
    code_map = dict(_STOCK_POOL)
    result = []
    for code in codes:
        name = code_map.get(code, "未知")
        result.append(_stock(code, name))
    return result
