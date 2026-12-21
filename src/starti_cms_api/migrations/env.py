"""Ambiente do Alembic. A URL vem do Config montado em infrastructure/migrations.py ou de CMS_DATABASE_URL."""

from alembic import context
from sqlalchemy import create_engine

from starti_cms_api.config import get_settings
from starti_cms_api.infrastructure.database import Base

config = context.config
url = config.get_main_option("sqlalchemy.url") or get_settings().database_url

engine = create_engine(url)
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
