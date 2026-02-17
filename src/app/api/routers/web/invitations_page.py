from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from app.core.templates import templates
from app.infrastructure.db.pagination import PageParams

from app.api.deps import get_invitation_service
from app.application.services.invitations.invitations_service import InvitationService
from app.infrastructure.db.repositories.invitations.invitations_schemas import InvitationsCreateIn, InvitationUpdateIn, InvitationOut
from app.infrastructure.db.repositories.invitations.invitations_filter_schema import InvitationsTableFilter

router = APIRouter(prefix="/invitations", tags=["invitations"])

@router.get("/{conf_id}", response_class=HTMLResponse)
async def get_invitations_page(
    conf_id:str,
    request: Request,
    svc: InvitationService = Depends(get_invitation_service),
):  
    res = await svc.get_invitations_list(conf_id)
    return templates.TemplateResponse(
        "/invitations/_invitations_form.html",
        {"request": request, "title": "Invitations", "participants": res, "conf_id":conf_id},
    ) 
    
@router.get("/{conf_id}/invitations", response_class=HTMLResponse)
async def get_invitations_list(
    conf_id:str,
    request: Request,
    svc: InvitationService = Depends(get_invitation_service),
):  
    res = await svc.get_invitations_list(conf_id)
    return templates.TemplateResponse(
        "/invitations/_invitations_list.html",
        {"request": request, "participants": res, "conf_id":conf_id},
    )     
    

@router.post("/{conf_id}/invitations/new")
async def add_user_to_conference(
    request: Request,
    conf_id: str,
    user_id: str,  
    svc: InvitationService = Depends(get_invitation_service),
):  
    await svc.add_user_to_conference(conf_id=conf_id, user_id=user_id)
    participants = await svc.get_invitations_list(conf_id)
    return templates.TemplateResponse(
        "/invitations/_invitations_list.html",
        {
            "request" : request,
            "participants": participants, 
            "conf_id": conf_id
        },
    )
    
@router.delete("/{conf_id}/invitations/{invitation_id}")
async def delete_user_invitation(
    request: Request,
    conf_id: str,
    invitation_id: str,  
    svc: InvitationService = Depends(get_invitation_service),    
):
    await svc.delete_user_invitation(conf_id=conf_id,tc_user_id=invitation_id)
    participants = await svc.get_invitations_list(conf_id)
    return templates.TemplateResponse(
        "/invitations/_invitations_list.html",
        {"request": request, "participants": participants, "conf_id": conf_id},
    )