"""Fixtures: PostgreSQL real (pgvector) via Testcontainers, como nos testes da API .NET. Precisa de Docker."""

import time
from collections.abc import Callable, Iterator
from typing import Any
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient
from testcontainers.community.postgres import PostgresContainer

from starti_cms_api.config import Settings, get_settings
from starti_cms_api.infrastructure.migrations import upgrade_to_head
from starti_cms_api.main import create_app

SIGNING_KEY = "chave-de-teste-com-pelo-menos-32-bytes!!"

TokenFactory = Callable[..., str]


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    with PostgresContainer("pgvector/pgvector:pg17", driver="psycopg") as postgres:
        url = postgres.get_connection_url()
        upgrade_to_head(url)
        yield url


@pytest.fixture
def client(database_url: str) -> Iterator[TestClient]:
    app = create_app()
    settings = Settings(environment="test", database_url=database_url, jwt_signing_key=SIGNING_KEY)
    app.dependency_overrides[get_settings] = lambda: settings
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def make_token() -> TokenFactory:
    def make(role: str = "curator", key: str = SIGNING_KEY, expires_in: int = 900, **overrides: Any) -> str:
        now = int(time.time())
        claims: dict[str, Any] = {
            "sub": str(uuid4()),
            "name": "Curadoria",
            "role": role,
            "iss": "startti",
            "aud": "startti",
            "iat": now,
            "exp": now + expires_in,
        } | overrides
        return jwt.encode(claims, key, algorithm="HS256")

    return make
