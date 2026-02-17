import logging
from redis.asyncio import Redis
from app.core.config import Settings
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.cache.freshness import FreshnessCache
from app.infrastructure.cache.policy import CachePolicy


from app.infrastructure.trueconf.gateways.invitations_gateway import TrueConfInvitationsGateway

from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository
from app.infrastructure.db.repositories.invitations.queries.invitations_table_query import InvitationsTableQuery

from app.application.services.invitations.invitations_service import InvitationService
from app.application.services.invitations.projection_writer import InvitationsProjectionWriter
from app.application.services.invitations.post_effects import InvitationsPostEffects
from app.application.services.invitations.policies.refresh_on_empty_policy import RefreshOnEmptyInvitationsPolicy

from app.application.services.invitations.use_cases.get_invitation import GetInvitationUseCase
from app.application.services.invitations.use_cases.list_invitations import ListInvitationUseCase
from app.application.services.invitations.use_cases.list_table_invitations import GetInvitationsTablePageUseCase
from app.application.services.invitations.use_cases.create_invitation import CreateInvitationUseCase
from app.application.services.invitations.use_cases.delete_invitation import DeleteInvitationUseCase
from app.application.services.users.users_service import UserService
def build_invitation_service(
    *,
    settings: Settings,
    uow: UnitOfWork,
    cache: CachePolicy,
    freshness: FreshnessCache,
    redis: Redis,
    logger: logging.Logger,
    repo: InvitationRepository,
    tc_invitations: TrueConfInvitationsGateway,
    user_svc: UserService,
    
) -> InvitationService:
    writer = InvitationsProjectionWriter(uow=uow, repo=repo)
    ttl_item = settings.cache_ttl.invitations_item
    ttl_list = settings.cache_ttl.invitations_list
    effects = InvitationsPostEffects(
        freshness=freshness,
        redis=redis,
        ttl_item =ttl_item,
        ttl_list= ttl_list,
    )
    query = InvitationsTableQuery(repo=repo) 
    refresh_policy = RefreshOnEmptyInvitationsPolicy(
        tc_invitations=tc_invitations,
        writer=writer,
        freshness=freshness,
        ttl_list= ttl_list
    )
    
    get_uc = GetInvitationUseCase(
        repo=repo,
        tc_invitations=tc_invitations,
        cache=cache,
        writer=writer,
        ttl_item=ttl_item
    )
    list_uc = ListInvitationUseCase(
        repo=repo,
        tc_invitations=tc_invitations,
        cache=cache,
        writer=writer,
        ttl_list=ttl_list
    )
    table_uc = GetInvitationsTablePageUseCase(
        query=query,
        refresh_policy=refresh_policy
    )
    
    create_uc = CreateInvitationUseCase(
        repo=repo,
        tc_invitations=tc_invitations,
        cache=cache,
        writer=writer,
        effects=effects,
        user_svc=user_svc,
    )
    
    delete_uc = DeleteInvitationUseCase (
        repo=repo,
        tc_invitations=tc_invitations,
        writer=writer,
        effects=effects,     
    )
    return InvitationService(
        get_uc=get_uc,
        list_uc=list_uc,
        table_uc=table_uc,
        create_uc=create_uc,
        delete_uc= delete_uc
    )