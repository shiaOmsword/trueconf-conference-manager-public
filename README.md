# TrueConf Conference Manager
## Стек
### Back:
- Python 3.11
- FastAPI
- Postgres 
- httpx (async)
- Redis (кэш OAuth токена)
- SQLAlchemy
- Docker / Docker Compose
- Pydantic v2
- alembic

### Front
- HTMX
- HTMX-SSE
- Alpine
- bootstrap 5
---

## Переменные окружения

Пример — см. `.env.example`

```env
# App
APP_NAME=TrueConf Conference Manager
APP_ENV=local
LOG_LEVEL=INFO

# FastAPI
HOST=0.0.0.0
PORT=8000

# TrueConf
TRUECONF_BASE_URL=https://url.com
TRUECONF_OAUTH_TOKEN_URL=https://url.com/oauth2/v1/token
TRUECONF_CLIENT_ID=12345678
TRUECONF_CLIENT_SECRET=12345678

TRUECONF_VERIFY_SSL=false
TRUECONF_CA_BUNDLE=/app/certs/*.crt

TRUECONF_TOKEN_CACHE_KEY=trueconf:oauth:token
TRUECONF_TOKEN_LOCK_KEY=trueconf:oauth:lock

#Redis
REDIS_URL=redis://redis:6379/0
HTTP_TIMEOUT_S=15

#Postgres
DATABASE_URL=postgresql+asyncpg://user:password@db:5432/app

#TC Admins
TRUECONF_ADMINS_ID = ["adm1","adm2"]

POSTGRES_DB=app
POSTGRES_USER=app
POSTGRES_PASSWORD=change_me

PGADMIN_DEFAULT_EMAIL=admin@local.dev
PGADMIN_DEFAULT_PASSWORD=change_me