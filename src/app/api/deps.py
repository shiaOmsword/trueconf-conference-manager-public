# app/api/deps.py
from fastapi import Depends, Request
from redis.asyncio import Redis
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
import logging 

from app.infrastructure.trueconf.token_provider import TrueConfTokenProvider
from app.infrastructure.trueconf.client import TrueConfClient
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway

from app.infrastructure.db.db import get_session  # если уже есть
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.application.services.groups.groups_service import GroupService  # твой новый сервис

from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.application.services.users.users_service import UserService

from app.infrastructure.cache.freshness import FreshnessCache
from app.infrastructure.cache.policy import CachePolicy
from app.core.config import Settings

from app.application.services.users.provider import build_user_service
from app.application.services.groups.provider import build_group_service


def get_redis(request: Request) -> Redis:
    return request.app.state.redis

def get_http(request: Request) -> httpx.AsyncClient:
    return request.app.state.http

def get_session_for_di(session: AsyncSession = Depends(get_session)) -> AsyncSession:
    return session

def get_trueconf_client(
    redis: Redis = Depends(get_redis),
    http: httpx.AsyncClient = Depends(get_http),
) -> TrueConfClient:
    provider = TrueConfTokenProvider(redis=redis)
    return TrueConfClient(token_provider=provider, http=http)  

def get_uow(session: AsyncSession = Depends(get_session_for_di)) -> UnitOfWork:
    return UnitOfWork(session)  

def get_settings() -> Settings:
    return Settings()

def get_logger() -> logging.Logger:
    return logging.getLogger("app")

def get_freshness_cache(redis: Redis = Depends(get_redis)) -> FreshnessCache:
    return FreshnessCache(redis)

def get_cache_policy(freshness: FreshnessCache = Depends(get_freshness_cache)) -> CachePolicy:
    return CachePolicy(freshness)

def get_trueconf_groups_gateway(tc_client: TrueConfClient = Depends(get_trueconf_client)) -> TrueConfGroupsGateway:
    return TrueConfGroupsGateway(tc_client)

def get_group_repository(session: AsyncSession = Depends(get_session_for_di)) -> GroupRepository:
    return GroupRepository(session)

def get_group_service(
    settings: Settings = Depends(get_settings),
    uow: UnitOfWork = Depends(get_uow),
    cache: CachePolicy = Depends(get_cache_policy),
    freshness: FreshnessCache = Depends(get_freshness_cache),
    redis: Redis = Depends(get_redis),
    logger: logging.Logger = Depends(get_logger),
    
    tc_groups: TrueConfGroupsGateway = Depends(get_trueconf_groups_gateway),
    repo: GroupRepository  = Depends(get_group_repository),
) -> GroupService:
    return build_group_service(
        settings=settings, 
        uow=uow, 
        cache=cache,
        freshness=freshness,
        redis=redis, 
        logger=logger,
        repo=repo, 
        tc_groups=tc_groups, 
    )

def get_user_repository(session: AsyncSession = Depends(get_session_for_di)) -> UserRepository:
    return UserRepository(session)

def get_trueconf_users_gateway(tc_client: TrueConfClient = Depends(get_trueconf_client)) -> TrueConfUsersGateway:
    return TrueConfUsersGateway(tc_client)

def get_user_service(
    settings: Settings = Depends(get_settings),
    repo: UserRepository = Depends(get_user_repository),
    uow: UnitOfWork = Depends(get_uow),
    tc_users: TrueConfUsersGateway = Depends(get_trueconf_users_gateway),
    tc_groups: TrueConfGroupsGateway = Depends(get_trueconf_groups_gateway),
    cache: CachePolicy = Depends(get_cache_policy),
    freshness: FreshnessCache = Depends(get_freshness_cache),
    redis: Redis = Depends(get_redis),
    logger: logging.Logger = Depends(get_logger),
) -> UserService:
    return build_user_service(
        settings=settings,
        repo=repo,
        uow=uow,
        tc_users=tc_users,
        tc_groups=tc_groups,
        cache=cache,
        freshness=freshness,
        redis=redis,
        logger=logger,
    )

from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository
from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.application.services.conferences.conferences_service import ConferenceService
from app.application.services.conferences.provider import build_conference_service
def get_conference_repo(session: AsyncSession = Depends(get_session_for_di)) -> ConferenceRepository:
    return ConferenceRepository(session)

def get_trueconf_conf_gateway(tc_client: TrueConfClient = Depends(get_trueconf_client)) -> TrueConfConferencesGateway:
    return TrueConfConferencesGateway(tc_client)

def get_conference_service(
    settings: Settings = Depends(get_settings),
    uow: UnitOfWork = Depends(get_uow),
    cache: CachePolicy = Depends(get_cache_policy),
    freshness: FreshnessCache = Depends(get_freshness_cache),
    redis: Redis = Depends(get_redis),
    logger: logging.Logger = Depends(get_logger),
    tc_confernces: TrueConfConferencesGateway = Depends(get_trueconf_conf_gateway),
    repo: ConferenceRepository = Depends(get_conference_repo),
) -> ConferenceService:
    return build_conference_service(
        settings=settings,
        uow=uow,
        cache=cache,
        freshness=freshness,
        redis=redis,
        logger=logger,
        tc_conferences=tc_confernces,
        repo=repo,
    )
    
from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository
from app.infrastructure.trueconf.gateways.invitations_gateway import TrueConfInvitationsGateway
from app.application.services.invitations.invitations_service import InvitationService
from app.application.services.invitations.provider import build_invitation_service

def get_invitation_repo(session: AsyncSession = Depends(get_session_for_di)) -> InvitationRepository:
    return InvitationRepository(session)

def get_trueconf_get_invitation_repo_gateway(tc_client: TrueConfClient = Depends(get_trueconf_client)) -> TrueConfInvitationsGateway:
    return TrueConfInvitationsGateway(tc_client) 

def get_invitation_service(
    settings: Settings = Depends(get_settings),
    uow: UnitOfWork = Depends(get_uow),
    cache: CachePolicy = Depends(get_cache_policy),
    freshness: FreshnessCache = Depends(get_freshness_cache),
    redis: Redis = Depends(get_redis),
    logger: logging.Logger = Depends(get_logger),
    tc_invitations: TrueConfInvitationsGateway = Depends(get_trueconf_get_invitation_repo_gateway),
    repo: InvitationRepository = Depends(get_invitation_repo),
    user_svc: UserService = Depends(get_user_service), 
    
) -> InvitationService:
    return build_invitation_service(
        settings=settings,
        uow=uow,
        cache=cache,
        freshness=freshness,
        redis=redis,
        logger=logger,
        tc_invitations=tc_invitations,
        repo=repo,
        user_svc=user_svc, 
    )