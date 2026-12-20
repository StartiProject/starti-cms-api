from pathlib import Path

from fastapi.testclient import TestClient

from starti_cms_api import __version__
from starti_cms_api.main import create_app


def test_health_responde_ok_com_a_versao() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "starti-cms-api",
        "version": __version__,
        "environment": "development",
    }


def test_versao_do_pacote_igual_ao_arquivo_version() -> None:
    version_file = Path(__file__).parents[1] / "VERSION"

    assert version_file.read_text().strip() == __version__
