from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel
class CacheTTL(BaseModel):
    groups_item: int = 120
    groups_list: int = 60
    users_item: int = 120
    users_list: int = 60
    conferences_item: int = 60
    conferences_list: int = 30
    invitations_item: int = 120
    invitations_list: int = 60
    
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8",
        extra="ignore",
        )

    app_name: str
    app_env: str
    log_level: str

    # TrueConf
    trueconf_base_url: str
    trueconf_oauth_token_url: str
    trueconf_client_id: str
    trueconf_client_secret: str
    
    trueconf_verify_ssl: bool = True
    trueconf_ca_bundle: str | None = None
    trueconf_token_cache_key: str
    trueconf_token_lock_key: str
    
    trueconf_admins_id: set[str]

    # Network
    http_timeout_s: float = 15.0

    # Redis
    redis_url: str
    cache_ttl: CacheTTL = CacheTTL()
    
    #postgres
    database_url: str

settings = Settings()
