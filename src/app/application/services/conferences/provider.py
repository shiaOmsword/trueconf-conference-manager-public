import logging
from redis.asyncio import Redis
from app.core.config import Settings
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.cache.freshness import FreshnessCache
from app.infrastructure.cache.policy import CachePolicy

from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository
from app.infrastructure.db.repositories.conferences.queries.conferences_table_query import ConferencesTableQuery

from app.application.services.conferences.conferences_service import ConferenceService

from app.application.services.conferences.projection_writer import ConferencesProjectionWriter
from app.application.services.conferences.post_effects import ConferencesPostEffects
from app.application.services.conferences.policies.refresh_on_empty_policy import RefreshOnEmptyConferencesPolicy

from app.application.services.conferences.use_cases.get_conference import GetConferenceUseCase
from app.application.services.conferences.use_cases.list_conferences import ListConferenceUseCase
from app.application.services.conferences.use_cases.list_table_page_conferences import GetConferencesTablePageUseCase

from app.application.services.conferences.use_cases.create_conference import CreateConferenceUseCase
from app.application.services.conferences.use_cases.delete_conference import DeleteConferenceUseCase
from app.application.services.conferences.use_cases.edit_conference import UpdateConferenceUseCase
def build_conference_service(
    *,
    settings: Settings,
    repo: ConferenceRepository,
    uow: UnitOfWork,
    tc_conferences: TrueConfConferencesGateway,
    cache: CachePolicy,
    freshness: FreshnessCache,
    redis: Redis,
    logger: logging.Logger,
) -> ConferenceService:
    writer = ConferencesProjectionWriter(uow=uow, repo=repo)
    effects = ConferencesPostEffects (
        freshness=freshness,
        redis=redis,
        ttl_item=settings.cache_ttl.conferences_item,
        ttl_list=settings.cache_ttl.conferences_list,
    )
    
    get_uc = GetConferenceUseCase(repo=repo, tc_conferences=tc_conferences, cache=cache, writer=writer, ttl_item=settings.cache_ttl.conferences_item)
    list_uc = ListConferenceUseCase(repo=repo, tc_conferences=tc_conferences, cache=cache, writer=writer, ttl_list=settings.cache_ttl.conferences_list)

    query = ConferencesTableQuery(repo=repo) 
    refresh_policy = RefreshOnEmptyConferencesPolicy(tc_conferences=tc_conferences, writer=writer, freshness=freshness,ttl_list=settings.cache_ttl.conferences_list)
    table_uc = GetConferencesTablePageUseCase(query=query, refresh_policy=refresh_policy)    
    
    create_uc = CreateConferenceUseCase(tc_confs=tc_conferences, writer=writer, effects=effects) 
    delete_uc = DeleteConferenceUseCase(repo=repo, writer=writer, tc_confs=tc_conferences,effects=effects)
    update_uc = UpdateConferenceUseCase(repo=repo, tc_confs=tc_conferences, writer=writer, effects=effects)
    
    return ConferenceService(
        get_uc=get_uc,
        list_uc=list_uc,
        table_uc=table_uc,
        create_uc=create_uc,
        update_uc=update_uc,
        delete_uc=delete_uc
    )