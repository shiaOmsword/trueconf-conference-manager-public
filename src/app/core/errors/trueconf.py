# app/errors/trueconf.py
from .base import AppError

class TrueConfError(AppError):
    pass

class TrueConfAuthError(TrueConfError):
    def __init__(self, message="TrueConf auth error", details=None, cause=None):
        super().__init__(
            code="TC.AUTH",
            message=message,
            http_status=502,   # часто удобнее как bad gateway, т.к. внешняя система
            details=details,
            cause=cause,
        )

class TrueConfUpstreamError(Exception):
    def __init__(
        self,
        *,
        status: int,
        body: object,
        trace_id: str | None = None,
        ctx: str | None = None,
    ):
        self.status = status
        self.body = body
        self.trace_id = trace_id
        self.ctx = ctx
        super().__init__(f"TC.UPSTREAM: status={status} ctx={ctx}")
