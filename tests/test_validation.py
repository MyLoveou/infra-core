import pytest

from infra.core.config import Settings
from infra.core.errors import InvalidParamsError
from infra.core.validation import require_identifier, require_text


def test_identifier_accepts_safe_values():
    assert require_identifier("12345", "book_id") == "12345"
    assert require_identifier("novel-1_2", "book_id") == "novel-1_2"


@pytest.mark.parametrize("value", ["", "../x", "a/b", "a?b", "a" * 129])
def test_identifier_rejects_unsafe_values(value):
    with pytest.raises(InvalidParamsError):
        require_identifier(value, "book_id")


def test_text_is_trimmed_and_bounded():
    assert require_text("  hello  ", "q") == "hello"
    with pytest.raises(InvalidParamsError):
        require_text("   ", "q")
    with pytest.raises(InvalidParamsError):
        require_text("x" * 201, "q")


def test_service_defaults_to_loopback():
    assert Settings().service.host == "127.0.0.1"
