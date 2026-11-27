"""代理探测：环境变量优先，注册表兜底，任何平台都不应抛异常。"""

from __future__ import annotations

import urllib.request

import pytest

from infra.core import network

ENV_KEYS = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch):
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(urllib.request, "getproxies_environment", dict)
    yield


def test_env_proxy_wins(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        urllib.request, "getproxies_environment", lambda: {"https": "http://127.0.0.1:7890"}
    )
    monkeypatch.setattr(
        urllib.request, "getproxies_registry", lambda: {"https": "wrong"}, raising=False
    )

    assert network.get_proxy() == "http://127.0.0.1:7890"


def test_https_before_http(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        urllib.request,
        "getproxies_environment",
        lambda: {"http": "http://a:1", "https": "http://b:2"},
    )

    assert network.get_proxy() == "http://b:2"


def test_registry_fallback(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        urllib.request,
        "getproxies_registry",
        lambda: {"http": "http://127.0.0.1:1080"},
        raising=False,
    )

    assert network.get_proxy() == "http://127.0.0.1:1080"


def test_missing_registry_reader_is_safe(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delattr(urllib.request, "getproxies_registry", raising=False)

    assert network.get_proxy() is None


def test_registry_error_is_swallowed(monkeypatch: pytest.MonkeyPatch):
    def boom() -> dict[str, str]:
        raise OSError("registry unavailable")

    monkeypatch.setattr(urllib.request, "getproxies_registry", boom, raising=False)

    assert network.get_proxy() is None


def test_registry_non_dict_is_ignored(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(urllib.request, "getproxies_registry", lambda: None, raising=False)

    assert network.get_proxy() is None
