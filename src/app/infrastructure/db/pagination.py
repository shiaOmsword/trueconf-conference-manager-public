from __future__ import annotations

import math
from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel

T = TypeVar("T")


class PageParams(BaseModel):
    page: int = Query(default=1, ge=1)
    page_size: int = Query(default=20, ge=1, le=200)

    @property
    def limit(self) -> int:
        return self.page_size

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class PageResult(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int
    has_prev: bool
    has_next: bool
    prev_page: int | None = None
    next_page: int | None = None

    @classmethod
    def from_items_total(cls, *, items: list[T], total: int, params: PageParams) -> "PageResult[T]":
        pages = max(1, math.ceil(total / params.page_size)) if total else 1

        # clamp page to [1..pages] (если кто-то руками напишет page=999)
        page = min(max(params.page, 1), pages)

        has_prev = page > 1
        has_next = page < pages

        return cls(
            items=items,
            total=total,
            page=page,
            page_size=params.page_size,
            pages=pages,
            has_prev=has_prev,
            has_next=has_next,
            prev_page=(page - 1) if has_prev else None,
            next_page=(page + 1) if has_next else None,
        )

    def to_template_ctx(self, *, items_key: str = "items") -> dict:
        """
        Удобно для Jinja: можно назвать items_key как хочешь ("users", "groups", ...)
        """
        data = self.model_dump()
        items = data.pop("items")
        data[items_key] = items
        return data
