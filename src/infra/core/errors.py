from __future__ import annotations

from typing import Any


class Code:
    OK = 0
    INVALID_PARAMS = 10001
    UNAUTHORIZED = 10002
    POOL_EXHAUSTED = 10003
    RESOURCE_NOT_FOUND = 10004
    UPSTREAM_ERROR = 10005
    RATE_LIMITED = 10006
    NOT_FOUND = 10007
    METHOD_NOT_ALLOWED = 10008
    INTERNAL_ERROR = 10009


class InfraError(Exception):
    code: int = Code.INVALID_PARAMS
    http_status: int = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidParamsError(InfraError):
    code = Code.INVALID_PARAMS
    http_status = 400


class UnauthorizedError(InfraError):
    code = Code.UNAUTHORIZED
    http_status = 401


class PoolExhaustedError(InfraError):
    code = Code.POOL_EXHAUSTED
    http_status = 503


class ResourceNotFoundError(InfraError):
    code = Code.RESOURCE_NOT_FOUND
    http_status = 404


class UpstreamError(InfraError):
    code = Code.UPSTREAM_ERROR
    http_status = 502


class RateLimitedError(InfraError):
    code = Code.RATE_LIMITED
    http_status = 429


def ok(data: Any = None) -> dict[str, Any]:
    return {"code": Code.OK, "message": "ok", "data": data if data is not None else {}}


def fail(code: int, message: str, data: Any = None) -> dict[str, Any]:
    return {"code": code, "message": message, "data": data if data is not None else {}}
