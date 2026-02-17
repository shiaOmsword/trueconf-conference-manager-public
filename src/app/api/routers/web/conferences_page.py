from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from app.core.templates import templates
from app.infrastructure.db.pagination import PageParams

from app.api.deps import get_conference_service
from app.application.services.conferences.conferences_service import ConferenceService
from app.infrastructure.db.repositories.conferences.conferences_filer_schemas import ConferencesTableFilter
from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceCreateIn, ConferenceUpdateIn
router = APIRouter(prefix="/conferences", tags=["conferences"])

@router.get("", response_class=HTMLResponse)
async def get_conferences_page(
    request: Request,
):  
    return templates.TemplateResponse(
        "/conferences/conferences_page.html",
        {"request": request, "title": "Conferences"},
    )
    
@router.get("/table", response_class=HTMLResponse)
async def get_conferences_table(
    request: Request,
    filter: ConferencesTableFilter = Depends(),
    page: PageParams = Depends(),
    svc: ConferenceService = Depends(get_conference_service),
):
    result = await svc.get_conferences_table_page(filter=filter, page=page)
    return templates.TemplateResponse(
        "/conferences/_conferences_table_inner.html",
        {
            "request": request, 
            **result.to_template_ctx(items_key="conferences"),
            "filter": filter,
        },
    )    

@router.get("/create",response_class=HTMLResponse)
async def get_modal_form_for_create(
    request: Request,
    svc: ConferenceService = Depends(get_conference_service)
):
    return templates.TemplateResponse(
        "/conferences/_conferences_form.html",
        {
            "request" : request,
            "title_form" : "Создание конференции",
            "conf" : None,
            "action": "/ui/conferences",
        },
    )
    
@router.get("/{conf_id}/edit",response_class=HTMLResponse)
async def get_modal_form_for_edit(
    request: Request,
    conf_id: str,
    svc: ConferenceService = Depends(get_conference_service)
):
    conf = await svc.get_conference(conf_id)
    return templates.TemplateResponse(
        "/conferences/_conferences_form.html", 
        {
            "request" : request,
            "conf" : conf,
            "title_form" : "Редактирование конференции",
            "action": f"/ui/conferences/{conf_id}",
        },
    )


@router.post("", response_class=HTMLResponse)
async def send_new_conference(
    request: Request,
    svc: ConferenceService = Depends(get_conference_service),
    payload: ConferenceCreateIn = Depends(ConferenceCreateIn.as_form),
    filter: ConferencesTableFilter = Depends(),
    page: PageParams = Depends(),
):
    await svc.create_conference(payload=payload)
    result = await svc.get_conferences_table_page(filter=filter, page=page)
    resp = templates.TemplateResponse(
        "/conferences/_conferences_table_inner.html",
        {
            "request" : request,
            **result.to_template_ctx(items_key="conferences"),
        },
    )
    
    resp.headers["HX-Trigger"] = "closeModal"
    return resp

@router.put("/{conf_id}", response_class=HTMLResponse)
async def send_edit_conference(
    request: Request,
    conf_id: str,
    svc: ConferenceService = Depends(get_conference_service),
    payload: ConferenceUpdateIn = Depends(ConferenceUpdateIn.as_form),
    filter: ConferencesTableFilter = Depends(),
    page: PageParams = Depends(),    
):
    await svc.update_conference(c_id=conf_id, payload=payload)
    result = await svc.get_conferences_table_page(filter=filter, page=page)
    resp = templates.TemplateResponse(
        "/conferences/_conferences_table_inner.html",
        {
            "request" : request,
            **result.to_template_ctx(items_key="conferences"),
        },
    )
    
    resp.headers["HX-Trigger"] = "closeModal"
    return resp    

@router.delete("/{conf_id}/delete", response_class=HTMLResponse)
async def send_delete_conference(
    request: Request,
    conf_id:str,
    svc: ConferenceService = Depends(get_conference_service),
    filter: ConferencesTableFilter = Depends(),
    page: PageParams = Depends(),
):
    await svc.delete_conference(c_id=conf_id,)
    result = await svc.get_conferences_table_page(filter=filter, page=page)
    resp = templates.TemplateResponse(
        "/conferences/_conferences_table_inner.html",
        {
            "request" : request,
            **result.to_template_ctx(items_key="conferences"),
        },
    )
    return resp    


@router.get("/{conf_id}/edit-chooser", response_class=HTMLResponse)
async def get_edit_chooser(
    request: Request,
    conf_id: str,
):
    return templates.TemplateResponse(
        "/conferences/_conferences_edit_chooser.html",
        {
            "request": request,
            "conf_id": conf_id,
        },
    )
    