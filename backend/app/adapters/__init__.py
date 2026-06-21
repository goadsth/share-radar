"""数据源适配器集合。"""
from . import hot_stocks, themes, limit_up, weekly_zt, hot_money, capital_flow, news, quote

# 适配器注册表：panel -> 适配器模块
ADAPTERS = {
    "hot_stocks": hot_stocks,
    "themes": themes,
    "limit_up": limit_up,
    "weekly_zt": weekly_zt,
    "hot_money": hot_money,
    "capital_flow": capital_flow,
    "news": news,
    "quote": quote,
}

__all__ = ["ADAPTERS"]
