"""Composição da aplicação: a única parte que conhece todas as camadas."""

import logging

import uvicorn
from fastapi import FastAPI

from starti_cms_api import __version__
from starti_cms_api.api import health
from starti_cms_api.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    is_production = settings.environment == "production"
    app = FastAPI(
        title="StartTI CMS API",
        version=__version__,
        # A documentação interativa só existe fora de produção.
        docs_url=None if is_production else "/docs",
        redoc_url=None,
        openapi_url=None if is_production else "/openapi.json",
    )
    app.include_router(health.router)
    return app


app = create_app()


def run() -> None:
    """Desenvolvimento local com recarga: `uv run starti-cms-api`."""
    uvicorn.run("starti_cms_api.main:app", host="127.0.0.1", port=5090, reload=True)
