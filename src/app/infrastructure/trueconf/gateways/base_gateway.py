from __future__ import annotations

from typing import Any, Iterable

from app.infrastructure.trueconf.client import TrueConfClient
from app.core.errors.trueconf import TrueConfUpstreamError


class TrueConfBaseGateway:
    """
    Общий gateway-слой:
    - единая обработка {"error": {...}}
    - единая распаковка объектов из оберток {"user": {...}} / {"group": {...}} / ...
    - единая проверка структуры
    """
    
    def __init__(self, tc: TrueConfClient):
        self.tc = tc

    def _raise_if_error(self, res: dict, *, ctx: str) -> None:
        if isinstance(res, dict) and "error" in res:
            err = res["error"] or {}
            raise TrueConfUpstreamError(
                status=err.get("code", 500),
                body=res,
            )

    def _unwrap_obj(
        self,
        res: dict,
        *,
        ctx: str,
        keys: str | Iterable[str] = (),
        require_id: bool = True,
    ) -> dict:
        """
        keys: какие ключи пробовать для распаковки, например ("user",) или ("group", "conference")
        Если keys пустой — считаем, что объект лежит прямо в res.
        """
        self._raise_if_error(res, ctx=ctx)

        if isinstance(keys, str):
            keys = (keys,)

        obj: Any = res
        for k in keys:
            if isinstance(res, dict) and k in res:
                obj = res.get(k)
                break

        if not isinstance(obj, dict):
            raise ValueError(f"Unexpected TrueConf response in {ctx}: {res}")

        if require_id and "id" not in obj:
            raise ValueError(f"Unexpected TrueConf response (no id) in {ctx}: {res}")

        return obj

    def _unwrap_list(self, res: dict, *, ctx: str, key: str) -> list[dict]:
        self._raise_if_error(res, ctx=ctx)

        items = res.get(key)
        if not isinstance(items, list):
            raise ValueError(f"Unexpected TrueConf response for {ctx}: {res}")

        # оставим как есть; при желании можно отфильтровать только dict
        return items
