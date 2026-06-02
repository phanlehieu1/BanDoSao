import importlib.util
import sys
from unittest.mock import Mock

import httpx
import pytest
import timezonefinder

from app import geocoding


NOMINATIM_SEARCH_URL = "https://nominatim.openstreetmap.org/search"


@pytest.fixture(autouse=True)
def reset_nominatim_rate_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        geocoding, "_last_nominatim_request_at", 0.0, raising=False
    )


def mock_response(payload: list[dict[str, str]]) -> Mock:
    response = Mock()
    response.json.return_value = payload
    return response


def test_resolve_timezone_returns_paris_timezone() -> None:
    assert geocoding.resolve_timezone(48.8566, 2.3522) == "Europe/Paris"


def test_resolve_timezone_raises_clear_error_when_timezone_is_not_found(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    finder = Mock()
    finder.timezone_at.return_value = None
    monkeypatch.setattr(geocoding, "_timezone_finder", finder, raising=False)

    with pytest.raises(ValueError, match="TIMEZONE_NOT_FOUND"):
        geocoding.resolve_timezone(0.0, -140.0)


def test_search_place_sends_user_agent_and_returns_at_most_five_results(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = [
        {
            "display_name": f"Ho Chi Minh City result {index}",
            "lat": "10.7758439",
            "lon": "106.7017555",
        }
        for index in range(6)
    ]
    get = Mock(return_value=mock_response(payload))
    monkeypatch.setattr(geocoding.httpx, "get", get, raising=False)
    monkeypatch.setattr(
        geocoding.settings, "nominatim_user_agent", "ban-do-sao-test/1.0"
    )

    results = geocoding.search_place("Ho Chi Minh City")

    get.assert_called_once_with(
        NOMINATIM_SEARCH_URL,
        params={"q": "Ho Chi Minh City", "format": "json", "limit": 5},
        headers={"User-Agent": "ban-do-sao-test/1.0"},
        timeout=10.0,
    )
    assert len(results) == 5
    assert results[0].display_name == "Ho Chi Minh City result 0"
    assert results[0].lat == pytest.approx(10.7758439)
    assert results[0].lng == pytest.approx(106.7017555)
    assert results[0].tz == "Asia/Ho_Chi_Minh"


def test_search_place_returns_empty_list_for_network_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = httpx.Request("GET", NOMINATIM_SEARCH_URL)
    get = Mock(side_effect=httpx.ConnectError("offline", request=request))
    monkeypatch.setattr(geocoding.httpx, "get", get, raising=False)

    assert geocoding.search_place("Paris") == []


def test_search_place_skips_network_for_blank_query(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    get = Mock()
    monkeypatch.setattr(geocoding.httpx, "get", get, raising=False)

    assert geocoding.search_place("   ") == []
    get.assert_not_called()


def test_search_place_rate_limits_nominatim_requests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    get = Mock(return_value=mock_response([]))
    sleep = Mock()
    times = iter([100.0, 100.25])
    monkeypatch.setattr(geocoding.httpx, "get", get, raising=False)
    monkeypatch.setattr(geocoding, "monotonic", lambda: next(times), raising=False)
    monkeypatch.setattr(geocoding, "sleep", sleep, raising=False)

    geocoding.search_place("Paris")
    geocoding.search_place("London")

    sleep.assert_called_once_with(pytest.approx(0.75))


def test_timezone_finder_is_initialized_once_at_module_load(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    instances = []

    class FakeTimezoneFinder:
        def __init__(self) -> None:
            instances.append(self)

        def timezone_at(self, *, lng: float, lat: float) -> str:
            return "Europe/Paris"

    monkeypatch.setattr(timezonefinder, "TimezoneFinder", FakeTimezoneFinder)
    module_name = "app._geocoding_singleton_probe"
    spec = importlib.util.spec_from_file_location(module_name, geocoding.__file__)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, module_name, module)

    spec.loader.exec_module(module)
    module.resolve_timezone(48.8566, 2.3522)
    module.resolve_timezone(10.7758439, 106.7017555)

    assert len(instances) == 1
