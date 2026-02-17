FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app



#RUN apt-get update && apt-get install -y --no-install-recommends \
#    curl \
#  && rm -rf /var/lib/apt/lists/*

# 1) Сначала копируем весь проект (чтобы src существовал)
COPY . /app

# 2) Потом ставим зависимости
RUN pip install -U pip && pip install -e ".[dev]"

RUN chmod +x /app/docker/entrypoint.sh

EXPOSE 8000