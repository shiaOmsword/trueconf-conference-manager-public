#!/usr/bin/env bash
set -e

echo "Waiting for database..."

echo "Applying migrations..."
alembic upgrade head

echo "Starting application..."
exec uvicorn app.main:app --host "${HOST:-0.0.0.0}" --port "${PORT:-8000}" --reload


