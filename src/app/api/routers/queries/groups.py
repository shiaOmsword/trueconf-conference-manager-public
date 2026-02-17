from fastapi import APIRouter, Depends
from app.api.deps import get_group_service
from app.application.services.groups.groups_service import GroupService
from app.infrastructure.db.repositories.groups.schemas_groups import GroupCreate, GroupOut

router = APIRouter(prefix="/groups", tags=["groups"])

@router.post("", response_model=GroupOut)
async def create_group(
    payload: GroupCreate,
    svc: GroupService = Depends(get_group_service),
):
    return await svc.create_group(payload)

@router.get("/{group_id}", response_model=GroupOut)
async def get_group(
    group_id: str,
    svc: GroupService = Depends(get_group_service),
):
    return await svc.get_group(group_id)

@router.get("", response_model=list[GroupOut])
async def get_groups_list(
    svc: GroupService = Depends(get_group_service),
):
    return await svc.get_groups_list()