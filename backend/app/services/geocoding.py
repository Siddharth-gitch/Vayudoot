from __future__ import annotations

from app.config import get_settings
from app.data.indian_locations import CITIES, find_place
from app.services.http import get_json

settings = get_settings()


async def geocode(q: str, lang: str = "en") -> dict | None:
    local = find_place(q)
    if local:
        return {
            "name": local["name"],
            "state": local.get("state"),
            "country": "India",
            "lat": local["lat"],
            "lon": local["lon"],
            "source": "gazetteer",
        }
    try:
        data = await get_json(
            f"{settings.open_meteo_geocode_url}/search",
            {"name": q, "count": 5, "language": lang[:2], "format": "json"},
        )
        results = data.get("results") or []
        # prefer India
        results.sort(key=lambda r: 0 if r.get("country_code") == "IN" else 1)
        if not results:
            return None
        r = results[0]
        return {
            "name": r.get("name"),
            "state": r.get("admin1"),
            "country": r.get("country"),
            "lat": r.get("latitude"),
            "lon": r.get("longitude"),
            "source": "open-meteo",
        }
    except Exception:
        return None


async def reverse(lat: float, lon: float) -> dict:
    nearest = None
    best = 1e18
    for c in CITIES:
        d = (c["lat"] - lat) ** 2 + (c["lon"] - lon) ** 2
        if d < best:
            best = d
            nearest = c
    if nearest and best < 0.25:
        return {
            "name": nearest["name"],
            "state": nearest["state"],
            "country": "India",
            "lat": lat,
            "lon": lon,
            "source": "reverse-gazetteer",
        }
    try:
        data = await get_json(
            f"{settings.open_meteo_geocode_url}/reverse",
            {"latitude": lat, "longitude": lon, "language": "en"},
        )
        # open-meteo reverse may not exist on all versions; handle both
        if data.get("name"):
            return {
                "name": data.get("name"),
                "state": data.get("admin1"),
                "country": data.get("country"),
                "lat": lat,
                "lon": lon,
                "source": "open-meteo-reverse",
            }
    except Exception:
        pass
    return {
        "name": nearest["name"] if nearest else f"{lat:.2f},{lon:.2f}",
        "state": nearest["state"] if nearest else None,
        "country": "India",
        "lat": lat,
        "lon": lon,
        "source": "fallback",
    }
