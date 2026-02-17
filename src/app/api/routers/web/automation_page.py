from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, HTMLResponse

from app.core.templates import templates
from app.application.services.use_cases.auto_create_conference import (
    AutoCreateAndFillConferenceUseCase,
    get_manager_service,
    ManagerService,
)
from app.application.services.use_cases.conference_ff_schema import ConferenceInfo

router = APIRouter()

def get_use_case(svc: ManagerService = Depends(get_manager_service)) -> AutoCreateAndFillConferenceUseCase:
    return AutoCreateAndFillConferenceUseCase(svc)

@router.get("/orchestrator/", response_class=HTMLResponse)
async def orchestrator_page(request: Request):
    return templates.TemplateResponse(
        "automation/orchestrator_page.html",
        {
            "request": request,
            "title": "Автосборка конференции"
        }
    )
    
@router.post("/orchestrator/create", response_class=HTMLResponse)
async def orchestrate_create(
    request : Request,
    data: ConferenceInfo,
    uc: AutoCreateAndFillConferenceUseCase = Depends(get_use_case),
):
    result = await uc.create_fullfill_conference(data)
    # тут уже ты решаешь: вернуть JSON, или отрендерить Jinja2 partial
    return templates.TemplateResponse(
        "automation/_orchestrator_result.html",
        {
            "request": request,
            "conference_id": result.conference_id,
            "conference_name": result.conference_name,
            "participants": result.participants,
        }
    )