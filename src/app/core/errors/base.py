# app/errors/base.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Mapping, Optional

@dataclass
class AppError(Exception):
    code: str                 # "REPO.GROUP.NOT_FOUND", "TC.AUTH.INVALID_TOKEN" ...
    message: str              # человекочитаемо
    http_status: int = 400    # дефолт
    details: Optional[Mapping[str, Any]] = None
    cause: Optional[BaseException] = None

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"
