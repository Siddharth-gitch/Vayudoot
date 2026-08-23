from __future__ import annotations

from datetime import date, timedelta

from app.config import get_settings
from app.data.wmo_codes import describe
from app.services.http import get_json

settings = get_settings()

CURRENT = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "is_day",
    "precipitation",
    "rain",
    "weather_code",
    "cloud_cover",
    "pressure_msl",
    "surface_pressure",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "visibility",
]
HOURLY = [
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "apparent_temperature",
    "precipitation_probability",
    "precipitation",
    "rain",
    "showers",
    "weather_code",
    "pressure_msl",
    "cloud_cover",
    "visibility",
    "evapotranspiration",
    "et0_fao_evapotranspiration",
    "vapour_pressure_deficit",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "soil_temperature_0cm",
    "soil_moisture_0_to_1cm",
    "uv_index",
    "is_day",
    "cape",
]
DAILY = [
    "weather_code",
    "temperature_2m_max",
    "temperature_2m_min",
    "apparent_temperature_max",
    "apparent_temperature_min",
    "sunrise",
    "sunset",
    "uv_index_max",
    "precipitation_sum",
    "rain_sum",
    "precipitation_hours",
    "precipitation_probability_max",
    "wind_speed_10m_max",
    "wind_gusts_10m_max",
    "wind_direction_10m_dominant",
    "shortwave_radiation_sum",
    "et0_fao_evapotranspiration",
]


def _zip_series(block: dict) -> list[dict]:
    if not block or "time" not in block:
        return []
    times = block["time"]
    keys = [k for k in block if k != "time"]
    rows = []
    for i, t in enumerate(times):
        row = {"time": t}
        for k in keys:
            vals = block.get(k) or []
            row[k] = vals[i] if i < len(vals) else None
        rows.append(row)
    return rows


async def forecast(lat: float, lon: float, model: str = "best_match", days: int = 14) -> dict:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ",".join(CURRENT),
        "hourly": ",".join(HOURLY),
        "daily": ",".join(DAILY),
        "timezone": settings.timezone,
        "forecast_days": min(max(days, 1), 16),
        "models": model,
        "wind_speed_unit": "kmh",
    }
    data = await get_json(f"{settings.open_meteo_url}/forecast", params)
    current = data.get("current") or {}
    code = current.get("weather_code") or 0
    return {
        "lat": data.get("latitude", lat),
        "lon": data.get("longitude", lon),
        "elevation": data.get("elevation"),
        "timezone": data.get("timezone"),
        "model": model,
        "current": {**current, "condition": describe(code)},
        "hourly": _zip_series(data.get("hourly") or {}),
        "daily": _enrich_daily(_zip_series(data.get("daily") or {})),
        "units": {
            "current": data.get("current_units"),
            "hourly": data.get("hourly_units"),
            "daily": data.get("daily_units"),
        },
    }


def _enrich_daily(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        r = dict(r)
        r["condition"] = describe(r.get("weather_code") or 0)
        out.append(r)
    return out


async def air_quality(lat: float, lon: float) -> dict:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "european_aqi,pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,uv_index,dust",
        "hourly": "pm2_5,pm10,european_aqi,uv_index,ozone,nitrogen_dioxide",
        "timezone": settings.timezone,
        "forecast_days": 4,
    }
    data = await get_json(f"{settings.open_meteo_air_url}/air-quality", params)
    cur = data.get("current") or {}
    aqi = cur.get("european_aqi")
    return {
        "current": cur,
        "hourly": _zip_series(data.get("hourly") or {}),
        "band": aqi_band(aqi),
    }


def aqi_band(aqi: float | None) -> dict:
    if aqi is None:
        return {"label": "Unknown", "hi": "अज्ञात", "level": 0, "color": "#8AA4B5"}
    v = float(aqi)
    if v <= 20:
        return {"label": "Good", "hi": "अच्छा", "level": 1, "color": "#3CB371"}
    if v <= 40:
        return {"label": "Fair", "hi": "संतोषजनक", "level": 2, "color": "#8FBC4A"}
    if v <= 60:
        return {"label": "Moderate", "hi": "मध्यम", "level": 3, "color": "#F5A623"}
    if v <= 80:
        return {"label": "Poor", "hi": "खराब", "level": 4, "color": "#E07A3D"}
    if v <= 100:
        return {"label": "Very Poor", "hi": "बहुत खराब", "level": 5, "color": "#E85D4C"}
    return {"label": "Severe", "hi": "गंभीर", "level": 6, "color": "#7B2D26"}


async def marine(lat: float, lon: float) -> dict | None:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "wave_height,wave_direction,wave_period,wind_wave_height,swell_wave_height,sea_surface_temperature",
        "hourly": "wave_height,wave_direction,wave_period,wind_wave_height,swell_wave_height",
        "timezone": settings.timezone,
        "forecast_days": 7,
    }
    try:
        data = await get_json(f"{settings.open_meteo_marine_url}/marine", params)
        return {"current": data.get("current") or {}, "hourly": _zip_series(data.get("hourly") or {})}
    except Exception:
        return None


async def flood(lat: float, lon: float) -> dict | None:
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "river_discharge,river_discharge_mean,river_discharge_max",
        "forecast_days": 16,
    }
    try:
        data = await get_json(f"{settings.open_meteo_flood_url}/flood", params)
        return {"daily": _zip_series(data.get("daily") or {})}
    except Exception:
        return None


async def archive(lat: float, lon: float, start: date, end: date) -> dict:
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean,precipitation_sum,rain_sum,wind_speed_10m_max",
        "timezone": settings.timezone,
    }
    data = await get_json(f"{settings.open_meteo_archive_url}/archive", params)
    return {"daily": _zip_series(data.get("daily") or {})}


async def climate_projection(lat: float, lon: float) -> dict | None:
    start = date.today()
    end = date(start.year + 20, 12, 31)
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": date(start.year, 1, 1).isoformat(),
        "end_date": end.isoformat(),
        "models": "EC_Earth3P_HR",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
    }
    try:
        data = await get_json(f"{settings.open_meteo_climate_url}/climate", params)
        return {"daily": _zip_series(data.get("daily") or {})[:400]}
    except Exception:
        return None


def heat_index_c(temp_c: float | None, rh: float | None) -> float | None:
    if temp_c is None or rh is None:
        return None
    t = temp_c * 9 / 5 + 32
    r = rh
    hi = (
        -42.379
        + 2.04901523 * t
        + 10.14333127 * r
        - 0.22475541 * t * r
        - 0.00683783 * t * t
        - 0.05481717 * r * r
        + 0.00122874 * t * t * r
        + 0.00085282 * t * r * r
        - 0.00000199 * t * t * r * r
    )
    return round((hi - 32) * 5 / 9, 1)


def rain_class(mm: float | None) -> str:
    if mm is None:
        return "unknown"
    if mm < 0.1:
        return "dry"
    if mm < 2.5:
        return "very_light"
    if mm < 15.6:
        return "light"
    if mm < 64.5:
        return "moderate"
    if mm < 115.6:
        return "heavy"
    if mm < 204.5:
        return "very_heavy"
    return "extremely_heavy"


def last_n_hours(hourly: list[dict], n: int = 24) -> list[dict]:
    return hourly[:n]


def slice_hours(hourly: list[dict], start_iso: str | None = None, hours: int = 24) -> list[dict]:
    if not hourly:
        return []
    if not start_iso:
        return hourly[:hours]
    idx = 0
    for i, row in enumerate(hourly):
        if row["time"] >= start_iso:
            idx = i
            break
    return hourly[idx : idx + hours]


def today_iso() -> str:
    return date.today().isoformat()


def add_days(n: int) -> str:
    return (date.today() + timedelta(days=n)).isoformat()
