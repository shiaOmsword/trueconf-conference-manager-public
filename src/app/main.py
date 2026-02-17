from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi import Request
from fastapi.responses import JSONResponse, HTMLResponse
from app.core.errors.trueconf import TrueConfUpstreamError

from contextlib import asynccontextmanager
import httpx
from redis.asyncio import Redis

from app.core.config import settings
from app.core.errors.base import AppError
from app.api.exception_handlers import app_error_handler

from app.api.routers.events import router as events_router

from app.api.routers.queries.groups import router as groups_api_router
from app.api.routers.web.groups_page import router as groups_page_router

from app.api.routers.queries.users import router as users_api_router
from app.api.routers.web.users_page import router as users_page_router

from app.api.routers.web.conferences_page import router as conferences_page_router
from app.api.routers.web.invitations_page import router as invitations_page
from app.api.routers.web.automation_page import router as orchestrator_page
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = Redis.from_url(settings.redis_url, decode_responses=False)

    app.state.http = httpx.AsyncClient(
        base_url=settings.trueconf_base_url.rstrip("/"),
        timeout=settings.http_timeout_s,
        verify=settings.trueconf_ca_bundle if settings.trueconf_verify_ssl else False,
    )
    try:
        yield
    finally:
        await app.state.http.aclose()
        await app.state.redis.aclose()

            
BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="TrueConf Conference Manager",lifespan=lifespan)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.add_exception_handler(AppError, app_error_handler)

app.include_router(events_router)

app.include_router(groups_api_router, prefix="/api")
app.include_router(users_api_router, prefix="/api")
app.include_router(groups_page_router, prefix="/ui")
app.include_router(users_page_router, prefix="/ui")
app.include_router(conferences_page_router, prefix="/ui")
app.include_router(invitations_page, prefix="/ui")
app.include_router(orchestrator_page, prefix="/ui")


@app.exception_handler(TrueConfUpstreamError)
async def trueconf_upstream_handler(request: Request, exc: TrueConfUpstreamError):
    # если это UI (htmx) — вернём HTML
    if request.url.path.startswith("/ui/"):
        # коротко и по делу, можно красивее шаблоном
        return HTMLResponse(
            status_code=400 if 400 <= exc.status < 500 else 502,
            content=f"""
            <div class="alert alert-danger mb-0">
              TrueConf error ({exc.status}): {exc.body}
            </div>
            """,
        )

    # если это API — вернём JSON
    return JSONResponse(
        status_code=400 if 400 <= exc.status < 500 else 502,
        content={"error": "TC.UPSTREAM", "status": exc.status, "body": exc.body},
    )