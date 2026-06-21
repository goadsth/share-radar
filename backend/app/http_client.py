"""异步 HTTP 客户端，复用 httpx.AsyncClient。"""
from typing import Optional, Union

import httpx

# 全局共享 client（连接池复用）
_client: Optional[httpx.AsyncClient] = None


def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(timeout=8.0, follow_redirects=True)
    return _client


async def fetch_text(url: str, headers: Optional[dict] = None) -> Optional[str]:
    """GET 请求，返回文本；失败返回 None。"""
    try:
        resp = await get_client().get(url, headers=headers)
        if resp.status_code == 200:
            return resp.text
        return None
    except Exception:
        return None


async def fetch_json(url: str, headers: Optional[dict] = None) -> Optional[Union[dict, list]]:
    """GET 请求，返回 JSON；失败返回 None。"""
    try:
        resp = await get_client().get(url, headers=headers)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception:
        return None
