from __future__ import annotations

import urllib.request
from typing import Any

import httpx


def get_proxy() -> str | None:
    """读取系统代理 URL（环境变量优先，其次 Windows 注册表；跨平台安全）。"""
    env = urllib.request.getproxies_environment()
    for key in ("https", "http"):
        value = env.get(key)
        if value:
            return value
    registry = _registry_proxies()
    for key in ("https", "http"):
        value = registry.get(key)
        if value:
            return value
    return None


def _registry_proxies() -> dict[str, str]:
    """读 Windows 注册表代理；非 Windows 平台或读取失败时返回空字典。

    `urllib.request.getproxies_registry` 只在 Windows 上存在，容器里直接调用会 AttributeError；
    调用本身也可能因权限或注册表不可用抛异常，因此一律降级为空。
    """
    reader = getattr(urllib.request, "getproxies_registry", None)
    if reader is None:
        return {}
    try:
        proxies = reader()
    except Exception:
        return {}
    return proxies if isinstance(proxies, dict) else {}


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
