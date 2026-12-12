import time
from functools import lru_cache

import httpx
from timezonefinder import TimezoneFinder

# Nominatim (OpenStreetMap) usage rules: identify your app, max 1 request per second,
# no search-as-you-type, cache results. Put a real contact email in USER_AGENT.
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "AstroApp/0.1 (learning project; contact: mp6264072@gmail.com)"

_tf = TimezoneFinder()          # load once; it is slow to create
_last_call = 0.0


def timezone_for(lat: float, lon: float):
    """Coordinates -> timezone name like 'Asia/Kolkata' (None if not found)."""
    return _tf.timezone_at(lat=lat, lng=lon)


def _geocode(query: str) -> list:
    """Ask OpenStreetMap for matching places. Waits so we never exceed 1 request/second."""
    global _last_call
    wait = 1.0 - (time.monotonic() - _last_call)
    if wait > 0:
        time.sleep(wait)
    _last_call = time.monotonic()
    r = httpx.get(
        NOMINATIM_URL,
        params={"q": query, "format": "json", "limit": 5},
        headers={"User-Agent": USER_AGENT},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


@lru_cache(maxsize=500)
def search_places(query: str) -> tuple:
    """Place name -> up to 5 matches with coordinates and timezone."""
    results = []
    for item in _geocode(query):
        lat, lon = float(item["lat"]), float(item["lon"])
        tz = timezone_for(lat, lon)
        if tz is None:
            continue
        results.append({
            "name": item["display_name"],
            "latitude": lat,
            "longitude": lon,
            "timezone": tz,
        })
    return tuple(results)