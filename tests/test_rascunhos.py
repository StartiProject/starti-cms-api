from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete, inspect, text
from sqlalchemy.orm import Session

from starti_cms_api.infrastructure.database import Rascunho
from tests.conftest import TokenFactory


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_sem_token_responde_401(client: TestClient) -> None:
    response = client.get("/api/rascunhos")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "token_args",
    [
        pytest.param({"key": "outra-chave-com-pelo-menos-32-bytes!!!!"}, id="assinatura-errada"),
        pytest.param({"expires_in": -60}, id="expirado"),
        pytest.param({"iss": "outro-emissor"}, id="emissor-errado"),
        pytest.param({"aud": "outra-audiencia"}, id="audiencia-errada"),
    ],
)
def test_token_invalido_responde_401(
    client: TestClient, make_token: TokenFactory, token_args: dict[str, object]
) -> None:
    response = client.get("/api/rascunhos", headers=auth(make_token(**token_args)))

    assert response.status_code == 401


def test_token_sem_assinatura_responde_401(client: TestClient, make_token: TokenFactory) -> None:
    header, payload, _ = make_token().split(".")

    response = client.get("/api/rascunhos", headers=auth(f"{header}.{payload}."))

    assert response.status_code == 401


def test_conta_comum_responde_403(client: TestClient, make_token: TokenFactory) -> None:
    response = client.get("/api/rascunhos", headers=auth(make_token(role="member")))

    assert response.status_code == 403
    assert response.json() == {"detail": "Acesso restrito à curadoria."}


def test_curadoria_ve_a_fila_vazia(client: TestClient, make_token: TokenFactory) -> None:
    response = client.get("/api/rascunhos", headers=auth(make_token()))

    assert response.status_code == 200
    assert response.json() == {"itens": [], "pagina": 1, "tamanho": 20, "total": 0}


def test_fila_paginada_do_mais_novo_para_o_mais_antigo(
    client: TestClient, make_token: TokenFactory, database_url: str
) -> None:
    engine = create_engine(database_url)
    agora = datetime.now(UTC)
    with Session(engine) as session:
        for dias in range(3):
            session.add(
                Rascunho(
                    id=uuid4(),
                    tipo="trilha",
                    titulo=f"Rascunho de {dias} dias",
                    corpo="...",
                    criado_em=agora - timedelta(days=dias),
                )
            )
        session.commit()
    try:
        response = client.get("/api/rascunhos?pagina=1&tamanho=2", headers=auth(make_token()))

        body = response.json()
        assert response.status_code == 200
        assert body["total"] == 3
        assert [item["titulo"] for item in body["itens"]] == ["Rascunho de 0 dias", "Rascunho de 1 dias"]
        assert body["itens"][0]["status"] == "pendente"
        assert "corpo" not in body["itens"][0]
    finally:
        with Session(engine) as session:
            session.execute(delete(Rascunho))
            session.commit()
        engine.dispose()


def test_tamanho_de_pagina_acima_do_limite_responde_422(client: TestClient, make_token: TokenFactory) -> None:
    response = client.get("/api/rascunhos?tamanho=101", headers=auth(make_token()))

    assert response.status_code == 422


def test_migration_cria_a_extensao_vector_e_a_tabela(database_url: str) -> None:
    engine = create_engine(database_url)
    try:
        with engine.connect() as connection:
            extensao = connection.scalar(text("SELECT extname FROM pg_extension WHERE extname = 'vector'"))
            colunas = {coluna["name"] for coluna in inspect(connection).get_columns("rascunhos")}
    finally:
        engine.dispose()

    assert extensao == "vector"
    assert colunas == {"id", "tipo", "titulo", "corpo", "status", "criado_em"}
