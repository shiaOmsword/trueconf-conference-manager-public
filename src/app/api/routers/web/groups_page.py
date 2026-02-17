from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, HTMLResponse

from app.api.deps import get_group_service
from app.application.services.groups.groups_service import GroupService
from app.infrastructure.db.repositories.groups.schemas_groups import GroupCreate, GroupPatchIn
from app.core.templates import templates
from app.core.constants import GroupRights
from app.infrastructure.db.repositories.groups.groups_filter_schemas import GroupsTableFilter
from app.infrastructure.db.pagination import PageParams

router = APIRouter(prefix="/groups", tags=["groups"])

@router.get("", response_class=HTMLResponse)
async def get_groups_list(
    request: Request,
):  
    return  templates.TemplateResponse(
        "/groups/groups_page.html",
        {"request": request, "title": "Groups"},
    )
        
@router.get("/table", response_class=HTMLResponse)
async def get_groups_table(
    request: Request,
    filter: GroupsTableFilter = Depends(),
    page: PageParams = Depends(),
    svc: GroupService = Depends(get_group_service),
):
    result = await svc.get_groups_table_page(filter=filter, page=page)
    return templates.TemplateResponse(
        "/groups/_groups_table_inner.html",
        {
            "request": request, 
            **result.to_template_ctx(items_key="groups"),
            "filter": filter,
        },
    )
    
@router.get("/new", response_class=HTMLResponse)
async def get_groups_new(
    request: Request,
):
    return templates.TemplateResponse(
        "/groups/_groups_form.html",
        {
            "request": request, 
            "group": None, 
            "action": "/ui/groups",
            "rights": GroupRights,
        },
    )
    
@router.get("/{group_id}/edit", response_class=HTMLResponse)
async def get_groups_edit(
    group_id: str,
    request: Request, 
    svc: GroupService = Depends(get_group_service)
):
    group = await svc.get_group(group_id)
    return templates.TemplateResponse(
        "/groups/_groups_form.html",
        {
            "request": request, 
            "group": group, 
            "action": f"/ui/groups/{group_id}",
            "rights": GroupRights,
            },
    )      
    
@router.post("", response_class=HTMLResponse)
async def create_group(
    request: Request, 
    payload: GroupCreate = Depends(GroupCreate.as_form),
    filter: GroupsTableFilter = Depends(),
    page: PageParams = Depends(),
    svc: GroupService = Depends(get_group_service),
):
    await svc.create_group(payload=payload)
    result = await svc.get_groups_table_page(filter=filter, page=page)
    resp = templates.TemplateResponse(
        "/groups/_groups_table_inner.html",
        {
            "request": request, 
            **result.to_template_ctx(items_key="groups"),
            "filter": filter,
        },
    )
    resp.headers["HX-Trigger"] = "closeModal"
    # + тут же можно пульнуть SSE событие, чтобы другие обновились
    return resp

@router.put("/{group_id}", response_class=HTMLResponse)
async def update_group(
    group_id: str, 
    request: Request, 
    payload: GroupPatchIn = Depends(GroupPatchIn.as_form),
    filter: GroupsTableFilter = Depends(),
    page: PageParams = Depends(),
    svc: GroupService = Depends(get_group_service)
):
    await svc.edit_group(group_id=group_id, payload=payload)
    result = await svc.get_groups_table_page(filter=filter, page=page)
    resp = templates.TemplateResponse(
        "/groups/_groups_table_inner.html",
        {
            "request": request, 
            **result.to_template_ctx(items_key="groups"),
            "filter": filter,
        },
    )
    
    resp.headers["HX-Trigger"] = "closeModal"
    return resp    

@router.delete("/{group_id}/delete", response_class=HTMLResponse)
async def delete_group(
    group_id: str,
    request: Request,
    filter: GroupsTableFilter = Depends(),
    page: PageParams = Depends(),
    svc: GroupService = Depends (get_group_service)
):
    await svc.delete_group(group_id=group_id)
    result = await svc.get_groups_table_page(filter=filter, page=page)
    return templates.TemplateResponse(
        "/groups/_groups_table_inner.html",
        {
            "request": request, 
            **result.to_template_ctx(items_key="groups"),
            "filter": filter,
        },
    )
    

    