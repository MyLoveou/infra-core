from __future__ import annotations

import urllib.request
from typing import Any

import httpx


def get_proxy() -> str | None:
    """读取系统代理 URL（环境变量 → Windows 注册表）。"""
    env = urllib.request.getproxies_environment()
    for key in ("https", "http"):
        value = env.get(key)
        if value:
            return value
    reg = getattr(urllib.request, "getproxies_registry", dict)()
    for key in ("https", "http"):
        value = reg.get(key)
        if value:
            return value
    return None


def default_client(**kwargs: Any) -> httpx.AsyncClient:
    """创建兼容系统代理的异步客户端。"""
    proxy = get_proxy()
    if proxy:
        kwargs.setdefault("transport", httpx.AsyncHTTPTransport(proxy=proxy))
    kwargs.setdefault("trust_env", True)
    headers = dict(kwargs.get("headers") or {})
    headers.setdefault("Accept-Encoding", "gzip, deflate")
    kwargs["headers"] = headers
    return httpx.AsyncClient(**kwargs)
