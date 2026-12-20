"""Saúde do serviço, usada pelo compose, pelo deploy e pelo monitoramento."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from starti_cms_api import __version__
from starti_cms_api.config import Settings, get_settings

router = APIRouter(tags=["saúde"])


class HealthResponse(BaseModel):
    status: Literal["ok"]
    service: str
    version: str
    environment: str


@router.get("/health")
def health(settings: Annotated[Settings, Depends(get_settings)]) -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="starti-cms-api",
        version=__version__,
        environment=settings.environment,
    )
