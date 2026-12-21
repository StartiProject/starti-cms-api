"""Composição da aplicação: a única parte que conhece todas as camadas."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from starti_cms_api import __version__
from starti_cms_api.api import health, rascunhos
from starti_cms_api.config import get_settings
from starti_cms_api.infrastructure.migrations import upgrade_to_head


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        # No compose de desenvolvimento o serviço aplica as migrations ao subir; em produção, isso é um passo do deploy.
        if settings.apply_migrations_on_startup:
            upgrade_to_head(settings.database_url)
        yield

    is_production = settings.environment == "production"
    app = FastAPI(
        title="StartTI CMS API",
        version=__version__,
        # A documentação interativa só existe fora de produção.
        docs_url=None if is_production else "/docs",
        redoc_url=None,
        openapi_url=None if is_production else "/openapi.json",
        lifespan=lifespan,
    )
    app.include_router(health.router)
    app.include_router(rascunhos.router)
    return app


app = create_app()


def run() -> None:
    """Desenvolvimento local com recarga: `uv run starti-cms-api`."""
    uvicorn.run("starti_cms_api.main:app", host="127.0.0.1", port=5090, reload=True)
