
import logging
from redis.asyncio import Redis
from app.core.config import Settings
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.cache.freshness import FreshnessCache
from app.infrastructure.cache.policy import CachePolicy

from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.application.services.groups.groups_service import GroupService
from app.application.services.groups.projection_writer import GroupsProjectionWriter
from app.application.services.groups.post_effects import GroupsPostEffects

from app.application.services.groups.use_cases.create_group import CreateGroupUseCase
from app.application.services.groups.use_cases.update_group import UpdateGroupUseCase
from app.application.services.groups.use_cases.delete_group import DeleteGroupUseCase
from app.application.services.groups.use_cases.get_group import GetGroupUseCase
from app.application.services.groups.use_cases.list_groups import ListGroupUseCase
from app.application.services.groups.use_cases.get_groups_table_page import GetGroupsTablePageUseCase
from app.application.services.groups.policies.refresh_on_empty_policy import RefreshOnEmptyGroupsPolicy
from app.infrastructure.db.repositories.groups.queries.grous_table_query import GroupsTableQuery
def build_group_service(
    *,
    settings: Settings,
    uow: UnitOfWork,
    cache: CachePolicy,
    freshness: FreshnessCache,
    redis: Redis,
    logger: logging.Logger,
    
    tc_groups: TrueConfGroupsGateway,
    repo: GroupRepository, 
) -> GroupService:
    writer = GroupsProjectionWriter(uow=uow, repo=repo)
    effects = GroupsPostEffects(
        freshness=freshness,
        redis=redis,
        ttl_item=settings.cache_ttl.groups_item,
        ttl_list=settings.cache_ttl.groups_list,
    )
    create_uc = CreateGroupUseCase(uow=uow, repo=repo, tc_groups=tc_groups, groups_projection=writer,effects=effects)
    update_uc = UpdateGroupUseCase(uow=uow, repo=repo, tc_groups=tc_groups, groups_projection=writer,effects=effects)
    delete_uc = DeleteGroupUseCase(uow=uow, repo=repo, tc_groups=tc_groups, groups_projection=writer, effects=effects)    
    get_uc = GetGroupUseCase(repo=repo, tc_groups=tc_groups, cache=cache, writer=writer, ttl_item=settings.cache_ttl.groups_item)
    
    list_uc = ListGroupUseCase(repo=repo, tc_groups=tc_groups, cache=cache, writer=writer, ttl_list=settings.cache_ttl.groups_list)
    
    refresh_policy = RefreshOnEmptyGroupsPolicy(tc_groups=tc_groups, writer=writer, freshness=freshness, ttl_list=settings.cache_ttl.groups_list)
    query = GroupsTableQuery(repo=repo)
    table_uc = GetGroupsTablePageUseCase(query=query, refresh_policy=refresh_policy)
    return GroupService(
        create_uc=create_uc,
        update_uc=update_uc,
        delete_uc=delete_uc,
        get_uc=get_uc,
        list_uc=list_uc,
        table_uc=table_uc,
    )