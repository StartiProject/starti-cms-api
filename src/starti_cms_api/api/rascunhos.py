"""Fila de revisão da curadoria. Por enquanto só lista; a geração dos rascunhos chega na US-20."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from starti_cms_api.api.auth import Curator, require_curator
from starti_cms_api.infrastructure.database import Rascunho, get_session

router = APIRouter(prefix="/api/rascunhos", tags=["rascunhos"])


class RascunhoResponse(BaseModel):
    id: UUID
    tipo: str
    titulo: str
    status: str
    criado_em: datetime


class PaginaDeRascunhosResponse(BaseModel):
    itens: list[RascunhoResponse]
    pagina: int
    tamanho: int
    total: int


@router.get("")
def listar_rascunhos(
    _curator: Annotated[Curator, Depends(require_curator)],
    session: Annotated[Session, Depends(get_session)],
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamanho: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginaDeRascunhosResponse:
    total = session.scalar(select(func.count()).select_from(Rascunho)) or 0
    rascunhos = session.scalars(
        select(Rascunho).order_by(Rascunho.criado_em.desc(), Rascunho.id).offset((pagina - 1) * tamanho).limit(tamanho)
    ).all()
    return PaginaDeRascunhosResponse(
        itens=[
            RascunhoResponse(id=r.id, tipo=r.tipo, titulo=r.titulo, status=r.status, criado_em=r.criado_em)
            for r in rascunhos
        ],
        pagina=pagina,
        tamanho=tamanho,
        total=total,
    )
