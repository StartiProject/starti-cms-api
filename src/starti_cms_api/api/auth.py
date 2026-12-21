"""Autenticação pelo JWT da API .NET (ADR 0016). Este serviço só valida; quem emite é a API."""

import logging
from dataclasses import dataclass
from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from starti_cms_api.config import Settings, get_settings

logger = logging.getLogger(__name__)

_bearer = HTTPBearer(auto_error=False)
_unauthorized = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Sessão ausente ou expirada.",
    headers={"WWW-Authenticate": "Bearer"},
)

CURATOR_ROLE = "curator"


@dataclass(frozen=True)
class Curator:
    user_id: UUID
    name: str


def require_curator(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> Curator:
    if credentials is None or settings.jwt_signing_key is None:
        raise _unauthorized
    try:
        claims = jwt.decode(
            credentials.credentials,
            settings.jwt_signing_key.get_secret_value(),
            algorithms=["HS256"],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
        user_id = UUID(str(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError) as error:
        # Só o tipo do erro vai para o log: o token nunca.
        logger.info("Token recusado: %s", type(error).__name__)
        raise _unauthorized from None
    if claims.get("role") != CURATOR_ROLE:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito à curadoria.")
    return Curator(user_id=user_id, name=str(claims.get("name", "")))
