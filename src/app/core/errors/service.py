# app/errors/service.py
from .base import AppError

class ServiceError(AppError):
    pass

class ValidationError(ServiceError):
    def __init__(self, message: str, details=None):
        super().__init__(
            code="SERVICE.VALIDATION",
            message=message,
            http_status=422,
            details=details,
        )
