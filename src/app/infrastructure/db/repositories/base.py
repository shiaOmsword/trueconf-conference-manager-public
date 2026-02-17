from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

from app.infrastructure.db.db import Base

TModel = TypeVar("TModel", bound=Base)
TId = TypeVar("TId")


@dataclass(frozen=True)
class Page(Generic[TModel]):
    items: list[TModel]
    total: int
    limit: int
    offset: int


class AbstractRepository(ABC, Generic[TModel, TId]):
    @abstractmethod
    async def get(self, id: TId) -> TModel | None: ...

    @abstractmethod
    async def create(self, obj: TModel) -> TModel: ...

    @abstractmethod
    async def update(self, obj: TModel) -> TModel: ...

    @abstractmethod
    async def delete(self, obj: TModel) -> None: ...

    @abstractmethod
    async def list_page(self, *, limit: int, offset: int) -> Page[TModel]: ...
