"""SQLAlchemy: modelos e sessão por requisição."""

from collections.abc import Iterator
from datetime import datetime
from functools import lru_cache
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from sqlalchemy import DateTime, Engine, String, Text, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from starti_cms_api.config import Settings, get_settings


class Base(DeclarativeBase):
    pass


class Rascunho(Base):
    """Conteúdo gerado pela IA esperando revisão da curadoria. A geração chega na US-20."""

    __tablename__ = "rascunhos"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    tipo: Mapped[str] = mapped_column(String(40))
    titulo: Mapped[str] = mapped_column(String(200))
    corpo: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="pendente")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


@lru_cache
def _engine(database_url: str) -> Engine:
    return create_engine(database_url, pool_pre_ping=True)


def get_engine(settings: Settings) -> Engine:
    return _engine(settings.database_url)


def get_session(settings: Annotated[Settings, Depends(get_settings)]) -> Iterator[Session]:
    with sessionmaker(get_engine(settings))() as session:
        yield session
