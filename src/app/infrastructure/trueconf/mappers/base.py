# app/infrastructure/trueconf/mappers/base.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


class PayloadError(ValueError):
    pass


@dataclass(frozen=True)
class UpsertSpec:
    pk: str                 # имя PK поля в БД/модели (обычно "id")
    columns: tuple[str, ...]  # какие колонки пишем (кроме pk можно тоже включать, не критично)


class TrueConfMapper:
    spec: UpsertSpec

    def normalize(self, data: Mapping[str, Any]) -> dict[str, Any]:
        """Вернуть dict для insert(values=...). Должен включать pk."""
        raise NotImplementedError
