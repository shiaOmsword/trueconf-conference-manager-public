# app/api/exception_handlers.py
import uuid
from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.errors.base import AppError

async def app_error_handler(request: Request, exc: AppError):
    trace_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())

    # тут же логируешь exc.code, exc.details, exc.cause, trace_id
    return JSONResponse(
        status_code=exc.http_status,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
                "trace_id": trace_id,
            }
        },
    )
