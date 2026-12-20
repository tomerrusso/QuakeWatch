import pytest

from app import create_app


@pytest.fixture(name="client")
def client_fixture():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_ping_returns_pong(client):
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.data == b"pong"


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_status_has_expected_fields(client):
    response = client.get("/status")
    data = response.get_json()
    assert response.status_code == 200
    assert data["status"] == "running"


def test_info_has_version(client):
    response = client.get("/info")
    assert response.status_code == 200
    assert "version" in response.get_json()


def test_unknown_route_returns_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
