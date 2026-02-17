from __future__ import annotations

from typing import Callable, Generic, Optional, TypeVar, Protocol

from app.infrastructure.db.pagination import PageParams, PageResult

TFilter = TypeVar("TFilter")
TOut = TypeVar("TOut")
TRow = TypeVar("TRow")  # ORM model type (например ConferenceDB, GroupDB и т.п.)


class PageRepoProtocol(Protocol[TFilter, TRow]):
    async def list_table_page(
        self,
        *,
        filter: TFilter,
        limit: int,
        offset: int,
    ) -> tuple[list[TRow], int]:
        ...


class TableQuery(Generic[TFilter, TRow, TOut]):
    def __init__(
        self,
        *,
        repo: PageRepoProtocol[TFilter, TRow],
        mapper: Callable[[TRow], Optional[TOut]],
    ):
        self.repo = repo
        self.mapper = mapper

    async def fetch(
        self,
        *,
        filter: TFilter,
        page: PageParams,
    ) -> PageResult[TOut]:
        rows, total = await self.repo.list_table_page(
            filter=filter, limit=page.limit, offset=page.offset
        )
        items = [x for x in (self.mapper(r) for r in rows) if x is not None]
        return PageResult.from_items_total(items=items, total=total, params=page)
