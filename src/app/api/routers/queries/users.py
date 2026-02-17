from fastapi import APIRouter, Depends, Query

from app.api.deps import get_user_service
from app.application.services.users.users_service import UserService
from app.infrastructure.db.repositories.users.users_schemas import UserCreate, UserOut, UserPatchIn


router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserOut)
async def create_user(
    payload: UserCreate = Depends(UserCreate.as_form),
    svc: UserService = Depends(get_user_service),
):
    return await svc.create_user(payload)


@router.get("/{user_id}", response_model=UserOut)
async def get_user(
    user_id: str,
    svc: UserService = Depends(get_user_service),
):
    return await svc.get_user(user_id)


@router.put("/{user_id}", response_model=UserOut)
async def edit_user(
    user_id: str,
    payload: UserPatchIn = Depends(UserPatchIn.as_form),
    svc: UserService = Depends(get_user_service),
):
    return await svc.edit_user(user_id, payload)


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    svc: UserService = Depends(get_user_service),
):
    return await svc.delete_user(user_id)


@router.post("/{user_id}/disconnect")
async def disconnect_user(
    user_id: str,
    svc: UserService = Depends(get_user_service),
):
    return await svc.disconnect_user(user_id)


@router.get("", response_model=list[UserOut])
async def get_users_list(
    svc: UserService = Depends(get_user_service),
):
    return await svc.get_users_list()
