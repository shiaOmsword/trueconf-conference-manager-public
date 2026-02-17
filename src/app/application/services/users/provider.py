import logging
from redis.asyncio import Redis

from app.core.config import Settings
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway
from app.infrastructure.cache.freshness import FreshnessCache
from app.infrastructure.cache.policy import CachePolicy

from app.application.services.users.projection_writer import UsersProjectionWriter
from app.application.services.users.post_effects import UsersPostEffects
from app.application.services.users.user_group_syncer import UserGroupSyncer

from app.application.services.users.use_cases.create_user import CreateUserUseCase
from app.application.services.users.use_cases.update_user import UpdateUserUseCase
from app.application.services.users.use_cases.delete_user import DeleteUserUseCase
from app.application.services.users.use_cases.get_user import GetUserUseCase
from app.application.services.users.use_cases.list_users import ListUsersUseCase
from app.application.services.users.use_cases.search_user import SearchUserUseCase
from app.application.services.users.use_cases.get_users_table_page import GetUsersTablePageUseCase
from app.application.services.users.queries.users_table_query import UsersTableQuery
from app.application.services.users.policies.refresh_on_empty_policy import RefreshOnEmptyUsersPolicy
from app.application.services.users.users_service import UserService

def build_user_service(
    *,
    settings: Settings,
    repo: UserRepository,
    uow: UnitOfWork,
    tc_users: TrueConfUsersGateway,
    tc_groups: TrueConfGroupsGateway,
    cache: CachePolicy,
    freshness: FreshnessCache,
    redis: Redis,
    logger: logging.Logger,
) -> UserService:
    writer = UsersProjectionWriter(uow=uow, repo=repo)
    effects = UsersPostEffects(
        freshness=freshness,
        redis=redis,
        ttl_item=settings.cache_ttl.users_item,
        ttl_list=settings.cache_ttl.users_list,
    )
    syncer = UserGroupSyncer(users_tc=tc_users, groups_tc=tc_groups)

    create_uc = CreateUserUseCase(logger=logger, uow=uow, repo=repo, tc_users=tc_users, syncer=syncer, effects=effects)
    update_uc = UpdateUserUseCase(repo=repo, syncer=syncer, tc_users=tc_users, writer=writer, effects=effects)
    delete_uc = DeleteUserUseCase(uow=uow, repo=repo, tc_users=tc_users, effects=effects)

    get_uc = GetUserUseCase(repo=repo, tc_users=tc_users, cache=cache, writer=writer, ttl_item=settings.cache_ttl.users_item)
    list_uc = ListUsersUseCase(repo=repo, tc_users=tc_users, cache=cache, writer=writer, ttl_list=settings.cache_ttl.users_list)

    query = UsersTableQuery(repo=repo)
    refresh_policy = RefreshOnEmptyUsersPolicy(tc_users=tc_users, writer=writer, freshness=freshness, ttl_list=settings.cache_ttl.users_list)
    table_uc = GetUsersTablePageUseCase(query=query, refresh_policy=refresh_policy)

    search_uc = SearchUserUseCase(repo=repo,tc_users=tc_users, writer=writer)
    return UserService(
        create_uc=create_uc,
        update_uc=update_uc,
        delete_uc=delete_uc,
        get_uc=get_uc,
        list_uc=list_uc,
        table_uc=table_uc,
        search_uc=search_uc
    )
