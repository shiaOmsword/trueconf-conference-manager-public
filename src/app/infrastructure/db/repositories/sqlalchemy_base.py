from __future__ import annotations

from typing import Generic, Type, TypeVar

from sqlalchemy import Select, func, inspect, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.db import Base
from .base import AbstractRepository, Page

TModel = TypeVar("TModel", bound=Base)
TId = TypeVar("TId")


class SqlAlchemyRepository(AbstractRepository[TModel, TId], Generic[TModel, TId]):
    model: Type[TModel]

    def __init__(self, session: AsyncSession):
        self.session = session

    # -------- hooks (опционально переопределяй) --------
    async def before_create(self, obj: TModel) -> None: ...
    async def after_create(self, obj: TModel) -> None: ...

    async def before_update(self, obj: TModel) -> None: ...
    async def after_update(self, obj: TModel) -> None: ...

    async def before_delete(self, obj: TModel) -> None: ...
    async def after_delete(self, obj: TModel) -> None: ...

    def base_query(self) -> Select[tuple[TModel]]:
        return select(self.model)

    def default_order_by(self):
        """
        Дефолтный порядок: по первому PK-колонке.
        Это спасает от "рандомной" пагинации.
        """
        mapper = inspect(self.model)
        pk_cols = mapper.primary_key
        return pk_cols[0] if pk_cols else None

    # -------- CRUD --------
    async def get(self, id: TId) -> TModel | None:
        return await self.session.get(self.model, id)

    async def create(self, obj: TModel) -> TModel:
        await self.before_create(obj)
        self.session.add(obj)
        await self.after_create(obj)
        return obj

    async def update(self, obj: TModel) -> TModel:
        await self.before_update(obj)
        obj = await self.session.merge(obj)  # безопасно для detached
        await self.after_update(obj)
        return obj

    async def delete(self, obj: TModel) -> None:
        await self.before_delete(obj)
        await self.session.delete(obj)
        await self.after_delete(obj)

    async def list_page(self, *, limit: int = 100, offset: int = 0) -> Page[TModel]:
        q = self.base_query()
        order_col = self.default_order_by()
        if order_col is not None:
            q = q.order_by(order_col)

        q = q.limit(limit).offset(offset)
        res = await self.session.execute(q)
        items = list(res.scalars().all())

        total_q = select(func.count()).select_from(self.base_query().subquery())
        total = int((await self.session.execute(total_q)).scalar_one())

        return Page(items=items, total=total, limit=limit, offset=offset)
    
    
    async def list_page_table(
        self,
        *,
        base: Select,                        # уже готовый select(self.model) или другой stmt
        limit: int,
        offset: int,
        order_by=None,                       # колонка/выражение SQLAlchemy
    ) -> tuple[list[TModel], int]:
        total_stmt = select(func.count()).select_from(base.subquery())
        total = int((await self.session.execute(total_stmt)).scalar_one())

        stmt = base
        if order_by is not None:
            stmt = stmt.order_by(order_by)

        stmt = stmt.limit(limit).offset(offset)
        res = await self.session.execute(stmt)
        items = list(res.scalars().all())

        return items, total