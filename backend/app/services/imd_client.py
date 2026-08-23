"""Official IMD API adapter.

`api.imd.gov.in` requires an issued key (401 without it). When `IMD_API_KEY`
is present, Vayudoot prefers district warnings, nowcast and city forecast
from IMD and only falls back to the NWP warning engine if a call fails.

Until MoES issues a key for the SIH team, the product stays live on
Open-Meteo NWP using the *same published IMD thresholds* (rain classes,
heat/cold wave, colour protocol).
"""

from __future__ import annotations

from app.config import get_settings
from app.services.http import get_json

settings = get_settings()


def enabled() -> bool:
    return bool(settings.imd_api_key)


def _headers() -> dict:
    return {"X-API-KEY": settings.imd_api_key, "Authorization": f"Bearer {settings.imd_api_key}"}


async def _get(path: str, params: dict | None = None):
    if not enabled():
        return None
    try:
        return await get_json(f"{settings.imd_api_base}{path}", params or {})
    except Exception:
        return None


async def district_warnings(district_id: int | None = None):
    q = {"id": district_id} if district_id else None
    return await _get("/districtwarning", q)


async def district_nowcast(district_id: int | None = None):
    q = {"id": district_id} if district_id else None
    return await _get("/districtnowcast", q)


async def city_forecast(station_id: int | None = None):
    q = {"id": station_id} if station_id else None
    return await _get("/cityforecast", q)


async def cyclone_track():
    return await _get("/cyclonetrack") if False else await _get("/cyclone_track")
