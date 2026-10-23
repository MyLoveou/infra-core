from __future__ import annotations

import re

from infra.core.errors import InvalidParamsError

_IDENTIFIER = re.compile(r"^[A-Za-z0-9_-]{1,128}$")


def require_identifier(value: str, name: str = "id") -> str:
    text = (value or "").strip()
    if not _IDENTIFIER.fullmatch(text):
        raise InvalidParamsError(f"invalid {name}: expected 1-128 letters, digits, '_' or '-'")
    return text


def require_text(value: str, name: str, *, max_length: int = 200) -> str:
    text = (value or "").strip()
    if not text:
        raise InvalidParamsError(f"{name} is required")
    if len(text) > max_length:
        raise InvalidParamsError(f"{name} is too long (max {max_length})")
    return text
