# app/errors/repo.py
from .base import AppError

class RepoError(AppError):
    pass

class NotFoundError(RepoError):
    def __init__(self, entity: str, entity_id: str):
        super().__init__(
            code=f"REPO.{entity}.NOT_FOUND",
            message=f"{entity} not found",
            http_status=404,
            details={"id": entity_id},
        )

class ConflictError(RepoError):
    def __init__(self, entity: str, field: str, value: str):
        super().__init__(
            code=f"REPO.{entity}.CONFLICT",
            message=f"{entity} conflict by {field}",
            http_status=409,
            details={field: value},
        )
