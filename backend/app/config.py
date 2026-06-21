"""应用配置。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# SQLite 数据库路径（盘后快照存储）
DB_PATH = os.getenv("SHARE_RADAR_DB", str(BASE_DIR / "data" / "radar.db"))
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# 缓存 TTL（秒）
TTL_REALTIME = 60        # 实时行情缓存 1 分钟
TTL_SNAPSHOT = 3600      # 快照榜单缓存 1 小时
TTL_NEWS = 30            # 快讯缓存 30 秒

# 每个板块展示的股票数量上限
PAGE_SIZE = 12

# 交易时间（用于判断是否盘中）
TRADING_HOURS = (9, 15)  # 9:00 - 15:00

# 默认信息源展示顺序（对齐截图：东财/同花顺/通达信/海股吧）
SOURCE_ORDER = ["东方财富", "同花顺", "通达信", "海股吧"]

# 各板块中文名（对齐截图分类标签）
PANEL_TITLES = {
    "hot_stocks": "平台热股",
    "themes": "热门题材",
    "limit_up": "连板天梯",
    "weekly_zt": "一周涨停",
    "hot_money": "游资雷达",
    "capital_flow": "资金异动",
    "news": "快讯舆情",
    "watchlist": "自选关注",
}

# 数据源请求头（部分接口需要 Referer 才能访问）
HEADERS = {
    "eastmoney": {
        "Referer": "https://quote.eastmoney.com",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    },
    "sina": {
        "Referer": "https://finance.sina.com.cn",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    },
}

# 是否启用 akshare（可通过环境变量关闭，便于纯 mock 调试）
ENABLE_AKSHARE = os.getenv("ENABLE_AKSHARE", "1") == "1"
