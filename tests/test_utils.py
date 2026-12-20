from unittest.mock import patch, MagicMock

from utils import COUNTRIES, timestamp_to_str, get_top_earthquakes


def _fake_response(status, features=None):
    fake = MagicMock()
    fake.status_code = status
    fake.json.return_value = {"features": features or []}
    return fake


def _event(mag):
    return {"properties": {"mag": mag}}


def test_tel_aviv_is_configured():
    assert "Tel Aviv, Israel" in COUNTRIES


def test_every_country_has_required_keys():
    for name, cfg in COUNTRIES.items():
        assert set(cfg) == {"lat", "lon", "radius"}, name


def test_coordinates_are_valid():
    for name, cfg in COUNTRIES.items():
        assert -90 <= cfg["lat"] <= 90, name
        assert -180 <= cfg["lon"] <= 180, name
        assert cfg["radius"] > 0, name


def test_timestamp_to_str_epoch():
    assert timestamp_to_str(0) == "1970-01-01 00:00:00"


def test_timestamp_to_str_milliseconds():
    assert timestamp_to_str(1700000000000) == "2023-11-14 22:13:20"


def test_top_earthquakes_sorted_and_limited():
    events = [_event(2.0), _event(5.5), _event(3.1), _event(4.2)]
    with patch("utils.requests.get", return_value=_fake_response(200, events)):
        result = get_top_earthquakes(limit=2)
    assert [e["properties"]["mag"] for e in result] == [5.5, 4.2]


def test_top_earthquakes_returns_empty_on_api_error():
    with patch("utils.requests.get", return_value=_fake_response(500)):
        assert get_top_earthquakes() == []


def test_top_earthquakes_empty_features():
    with patch("utils.requests.get", return_value=_fake_response(200, [])):
        assert get_top_earthquakes() == []
