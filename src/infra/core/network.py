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
    """创建默认异步 HTTP 客户端，自动读取系统代理。"""
    proxy = get_proxy()
    if "transport" not in kwargs:
        kwargs["transport"] = httpx.AsyncHTTPTransport(proxy=proxy, retries=2)
    kwargs.setdefault("trust_env", True)
    kwargs.setdefault("timeout", httpx.Timeout(15.0, connect=5.0))
    kwargs.setdefault("limits", httpx.Limits(max_connections=50, max_keepalive_connections=20))
    headers = dict(kwargs.get("headers") or {})
    headers.setdefault("Accept-Encoding", "gzip, deflate")
    kwargs["headers"] = headers
    return httpx.AsyncClient(**kwargs)
