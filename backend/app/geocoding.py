from threading import Lock
from time import monotonic, sleep

import httpx
from timezonefinder import TimezoneFinder

from .config import settings
from .schemas import PlaceResult


NOMINATIM_SEARCH_URL = "https://nominatim.openstreetmap.org/search"
NOMINATIM_TIMEOUT_SECONDS = 10.0
NOMINATIM_MIN_INTERVAL_SECONDS = 1.0

_timezone_finder = TimezoneFinder()
_nominatim_lock = Lock()
_last_nominatim_request_at = 0.0


def search_place(q: str) -> list[PlaceResult]:
    if not q.strip():
        return []

    try:
        response = _request_nominatim(q)
        response.raise_for_status()
    except httpx.HTTPError:
        return []

    results = []
    for place in response.json()[:5]:
        lat = float(place["lat"])
        lng = float(place["lon"])
        results.append(
            PlaceResult(
                display_name=place["display_name"],
                lat=lat,
                lng=lng,
                tz=resolve_timezone(lat, lng),
            )
        )
    return results


def resolve_timezone(lat: float, lng: float) -> str:
    timezone = _timezone_finder.timezone_at(lng=lng, lat=lat)
    if timezone is None:
        raise ValueError("TIMEZONE_NOT_FOUND")
    return timezone


def _request_nominatim(q: str) -> httpx.Response:
    global _last_nominatim_request_at

    with _nominatim_lock:
        now = monotonic()
        wait_seconds = max(
            0.0,
            NOMINATIM_MIN_INTERVAL_SECONDS - (now - _last_nominatim_request_at),
        )
        if wait_seconds:
            sleep(wait_seconds)
        _last_nominatim_request_at = now + wait_seconds
        return httpx.get(
            NOMINATIM_SEARCH_URL,
            params={"q": q, "format": "json", "limit": 5},
            headers={"User-Agent": settings.nominatim_user_agent},
            timeout=NOMINATIM_TIMEOUT_SECONDS,
        )
