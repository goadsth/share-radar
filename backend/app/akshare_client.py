"""akshare 封装：把同步的 akshare 调用包成异步，统一异常处理。

akshare 是同步阻塞的爬虫库，放到线程池里执行避免阻塞事件循环。
所有调用失败时返回 None，由适配器层做降级。
"""
import asyncio
from typing import Any, Callable, Optional

from . import config

_akshare_module = None


def _get_akshare():
    """惰性加载 akshare（启动慢，且可能未安装）。"""
    global _akshare_module
    if _akshare_module is not None:
        return _akshare_module
    if not config.ENABLE_AKSHARE:
        return None
    try:
        import akshare as ak  # noqa: WPS433
        _akshare_module = ak
        return ak
    except Exception:
        return None


async def run_ak(func_name: str, *args: Any, **kwargs: Any) -> Optional[Any]:
    """异步执行 akshare 的某个函数。

    Args:
        func_name: akshare 中的函数名，例如 "stock_hot_rank_em"
    Returns:
        函数返回值（通常是 pandas DataFrame）；失败返回 None
    """
    ak = _get_akshare()
    if ak is None:
        return None
    func: Optional[Callable] = getattr(ak, func_name, None)
    if func is None:
        return None
    loop = asyncio.get_event_loop()

    def _call():
        try:
            return func(*args, **kwargs)
        except Exception:
            return None

    return await loop.run_in_executor(None, _call)


def df_to_records(df) -> list[dict]:
    """把 pandas DataFrame 转成 record list，失败返回空列表。"""
    if df is None:
        return []
    try:
        return df.to_dict(orient="records")
    except Exception:
        return []
