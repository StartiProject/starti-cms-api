"""Configuração lida do ambiente (variáveis com prefixo CMS_). Segredos nunca ficam no código."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CMS_", env_file=".env", extra="ignore")

    environment: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # Banco próprio (startti_cms) no mesmo PostgreSQL da API: os serviços não dividem tabelas.
    database_url: str = "postgresql+psycopg://startti:startti@localhost:5432/startti_cms"
    apply_migrations_on_startup: bool = False

    # O mesmo JWT da API .NET (ADR 0016): HS256 com a chave dela (Jwt__SigningKey), emissor e audiência iguais.
    # Sem chave configurada, toda rota protegida responde 401.
    jwt_signing_key: SecretStr | None = None
    jwt_issuer: str = "startti"
    jwt_audience: str = "startti"


@lru_cache
def get_settings() -> Settings:
    return Settings()
