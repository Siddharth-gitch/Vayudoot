from __future__ import annotations

import asyncio

from app.services.weather_service import forecast

MODELS = [
    {"id": "best_match", "name": "Multi-model blend", "agency": "Open-Meteo", "horizon": 16},
    {"id": "gfs_seamless", "name": "NOAA GFS", "agency": "NOAA / NCEP", "horizon": 16},
    {"id": "ecmwf_ifs025", "name": "ECMWF IFS 0.25°", "agency": "ECMWF", "horizon": 10},
    {"id": "icon_seamless", "name": "DWD ICON", "agency": "Deutscher Wetterdienst", "horizon": 8},
]


async def compare_models(lat: float, lon: float, days: int = 7) -> dict:
    async def one(m):
        try:
            data = await forecast(lat, lon, model=m["id"], days=days)
            daily = data.get("daily") or []
            return {
                **m,
                "ok": True,
                "current": data.get("current"),
                "daily": [
                    {
                        "time": d.get("time"),
                        "tmax": d.get("temperature_2m_max"),
                        "tmin": d.get("temperature_2m_min"),
                        "rain": d.get("precipitation_sum"),
                        "wind": d.get("wind_speed_10m_max"),
                        "code": d.get("weather_code"),
                    }
                    for d in daily[:days]
                ],
            }
        except Exception as e:
            return {**m, "ok": False, "error": str(e), "daily": []}

    results = await asyncio.gather(*[one(m) for m in MODELS])
    # consensus
    days_map: dict[str, list] = {}
    for r in results:
        if not r.get("ok"):
            continue
        for d in r["daily"]:
            days_map.setdefault(d["time"], []).append(d)

    consensus = []
    for day, rows in days_map.items():
        rains = [x["rain"] for x in rows if x.get("rain") is not None]
        tmaxs = [x["tmax"] for x in rows if x.get("tmax") is not None]
        tmins = [x["tmin"] for x in rows if x.get("tmin") is not None]
        consensus.append(
            {
                "time": day,
                "rain_mean": round(sum(rains) / len(rains), 1) if rains else None,
                "rain_spread": round(max(rains) - min(rains), 1) if rains else None,
                "tmax_mean": round(sum(tmaxs) / len(tmaxs), 1) if tmaxs else None,
                "tmin_mean": round(sum(tmins) / len(tmins), 1) if tmins else None,
                "models": len(rows),
                "rain_agreement": _agreement(rains, 5.0) if rains else None,
            }
        )
    return {"models": results, "consensus": consensus}


def _agreement(vals: list[float], tol: float) -> float:
    if not vals:
        return 0.0
    mean = sum(vals) / len(vals)
    ok = sum(1 for v in vals if abs(v - mean) <= tol)
    return round(100.0 * ok / len(vals), 0)
