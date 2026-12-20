from unittest.mock import patch, MagicMock

import pytest

from app import create_app


@pytest.fixture(name="client")
def client_fixture():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def _fake_usgs_response(status=200):
    fake = MagicMock()
    fake.status_code = status
    fake.json.return_value = {
        "features": [
            {
                "properties": {"mag": 4.5, "place": "Test Place", "time": 1700000000000, "type": "earthquake"},
                "geometry": {"coordinates": [34.78, 32.08, 10]},
            }
        ]
    }
    return fake


def test_telaviv_earthquakes_success(client):
    with patch("dashboard.requests.get", return_value=_fake_usgs_response()):
        response = client.get("/telaviv-earthquakes")
    data = response.get_json()
    assert response.status_code == 200
    assert data["count"] == 1
    assert data["events"][0]["magnitude"] == 4.5
    assert data["events"][0]["coordinates"]["depth"] == 10


def test_telaviv_earthquakes_api_error(client):
    with patch("dashboard.requests.get", return_value=_fake_usgs_response(status=500)):
        response = client.get("/telaviv-earthquakes")
    assert response.status_code == 500
