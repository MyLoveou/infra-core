from infra.core.errors import PoolExhaustedError, UnauthorizedError, ok


def test_ok_default():
    assert ok() == {"code": 0, "message": "ok", "data": {}}


def test_error_codes():
    assert PoolExhaustedError.code == 10003
    assert UnauthorizedError.code == 10002
