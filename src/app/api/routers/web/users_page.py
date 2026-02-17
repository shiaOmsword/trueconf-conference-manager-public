from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import RedirectResponse, HTMLResponse

from app.api.deps import get_user_service, get_group_service
from app.application.services.users.users_service import UserService
from app.application.services.groups.groups_service import GroupService
from app.core.templates import templates
from app.infrastructure.db.repositories.users.users_schemas import UserCreate, UserPatchIn
from app.infrastructure.db.repositories.users.users_filter_schemas import UsersTableFilter
from app.infrastructure.db.pagination import PageParams

import logging
log = logging.getLogger("ui.users")

router = APIRouter(prefix="/users", tags=["users"])

class UserRouterDeps:
    def __init__(
        self,
        *,
        request: Request,
        filter: UsersTableFilter = Depends(),
        page: PageParams = Depends(),
        svc: UserService = Depends(get_user_service),
    ):
        self.request = request
        self.filter = filter
        self.page = page
        self.svc = svc   
        
        
@router.get("/table", response_class=HTMLResponse)
async def get_users_table(
    deps: UserRouterDeps = Depends(),
):
    result = await deps.svc.get_users_table_page(filter=deps.filter, page=deps.page)
    return templates.TemplateResponse(
        "/users/_users_table_inner.html",
        {"request": deps.request, **result.to_template_ctx(items_key="users"), "filter": deps.filter},
    )
    
@router.get("",  response_class=HTMLResponse)
async def get_users_list(
    request: Request,
    g_svc: GroupService = Depends(get_group_service),
):
    groups = await g_svc.get_groups_list()
    return  templates.TemplateResponse(
        "/users/users_page.html",
        {"request": request, "groups" : groups, "title": "Пользователи"},
    )

@router.get("/new", response_class=HTMLResponse)
async def get_user_new(
    request: Request,
    groups_svc: GroupService = Depends(get_group_service),
):
    groups = await groups_svc.get_groups_list()
    return templates.TemplateResponse(
        "users/_users_form.html",
        {
            "request":request, 
            "user": None, 
            "action" : "/ui/users/create",
            "groups": groups,
        }
    )
    
@router.get("/{user_id}/edit", response_class=HTMLResponse)
async def get_users_data_for_edit(
    user_id: str,
    deps: UserRouterDeps = Depends(),
    groups_svc: GroupService = Depends(get_group_service),
):
    user = await deps.svc.get_user(user_id)
    groups = await groups_svc.get_groups_list()
    return templates.TemplateResponse(
        "/users/_users_form.html",
        {
            "request" : deps.request, 
            "user" : user, 
            "action" : f"/ui/users/{user_id}",
            "groups": groups,
            
        },
    )    
    
@router.post("/create", response_class=HTMLResponse)
async def create_user(
    payload: UserCreate = Depends(UserCreate.as_form),
    deps: UserRouterDeps = Depends(),
):
    try: 
        await deps.svc.create_user(payload=payload)
        result = await deps.svc.get_users_table_page(filter=deps.filter, page=deps.page)

        resp = templates.TemplateResponse(
            "/users/_users_table_inner.html",
            {"request": deps.request, **result.to_template_ctx(items_key="users"), "filter": deps.filter},
        )
        resp.headers["HX-Trigger"] = "closeModal"
        return resp
    except Exception:
        log.exception("UI create_user failed")
        raise

@router.put("/{user_id}", response_class=HTMLResponse)
async def update_user(
    user_id: str,
    payload: UserPatchIn = Depends(UserPatchIn.as_form),
    deps: UserRouterDeps = Depends(),
):
    await deps.svc.edit_user(user_id=user_id, payload=payload)
    result = await deps.svc.get_users_table_page(filter=deps.filter, page=deps.page)

    resp = templates.TemplateResponse(
        "/users/_users_table_inner.html",
        {"request": deps.request, **result.to_template_ctx(items_key="users"), "filter": deps.filter},
    )
    resp.headers["HX-Trigger"] = "closeModal"
    return resp

    
@router.delete("/{user_id}/delete", response_class=HTMLResponse)
async def delete_user(
    user_id: str,
    deps: UserRouterDeps = Depends(),
):
    await deps.svc.delete_user(user_id=user_id)
    result = await deps.svc.get_users_table_page(filter=deps.filter, page=deps.page)
    return templates.TemplateResponse(
        "/users/_users_table_inner.html",
        {"request": deps.request, **result.to_template_ctx(items_key="users"), "filter": deps.filter},
    )
    
@router.get("/search", response_class=HTMLResponse)
async def search_users_autocomplete(
    request: Request,
    conf_id: str = Query(...),
    filter: UsersTableFilter = Depends(),
    svc: UserService = Depends(get_user_service),
):
    users = await svc.search_user(filter=filter)
    
    return templates.TemplateResponse(
        "/invitations/_user_search_results.html",
        {
            "request": request, 
            "users": users, 
            "conf_id": conf_id
        },
    )