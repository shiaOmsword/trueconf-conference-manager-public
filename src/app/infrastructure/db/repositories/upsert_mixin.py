# app/infrastructure/db/repositories/upsert_mixin.py
from __future__ import annotations

from typing import Any, Iterable, Mapping, TypeVar

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import Column

from app.infrastructure.trueconf.mappers.base import TrueConfMapper

TModel = TypeVar("TModel")


class TrueConfUpsertMixin:
    model: type[TModel]
    session: Any

    def _column_names(self) -> set[str]:
        # берем имена колонок SQLAlchemy модели
        return {c.key for c in self.model.__table__.columns}  # type: ignore[attr-defined]

    def _build_set_clause(self, insert_stmt, pk: str, columns: Iterable[str]) -> dict[str, Any]:
        return {col: getattr(insert_stmt.excluded, col) for col in columns if col != pk}

    async def upsert_from_trueconf(self, mapper: TrueConfMapper, data: Mapping[str, Any]) -> TModel:
        row = mapper.normalize(data)

        insert_stmt = insert(self.model).values(row)
        upsert_stmt = (
            insert_stmt.on_conflict_do_update(
                index_elements=[getattr(self.model, mapper.spec.pk)],
                set_=self._build_set_clause(insert_stmt, mapper.spec.pk, mapper.spec.columns),
            )
            .returning(self.model)
        )

        res = await self.session.execute(upsert_stmt)
        return res.scalar_one()

    async def upsert_many_from_trueconf(self, mapper: TrueConfMapper, items: list[Mapping[str, Any]]) -> list[TModel]:
        rows = []
        for item in items:
            try:
                rows.append(mapper.normalize(item))
            except Exception:
                # на твой вкус: либо continue, либо лог + continue, либо raise
                continue

        if not rows:
            return []

        insert_stmt = insert(self.model).values(rows)
        upsert_stmt = (
            insert_stmt.on_conflict_do_update(
                index_elements=[getattr(self.model, mapper.spec.pk)],
                set_=self._build_set_clause(insert_stmt, mapper.spec.pk, mapper.spec.columns),
            )
            .returning(self.model)
        )

        res = await self.session.execute(upsert_stmt)
        return list(res.scalars().all())
