from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import date, timedelta
from statistics import mean

from app.services.weather_service import archive, forecast


async def _safe_archive(lat, lon, start, end):
    try:
        return await archive(lat, lon, start, end)
    except Exception:
        return {"daily": []}


async def climate_brief(lat: float, lon: float) -> dict:
    today = date.today()
    window_end = today - timedelta(days=5)
    window_start = window_end - timedelta(days=30)

    hist_jobs = []
    years = range(today.year - 6, today.year)
    for year in years:
        try:
            s = window_start.replace(year=year)
            e = window_end.replace(year=year)
        except ValueError:
            s = date(year, window_start.month, 28)
            e = date(year, window_end.month, 28)
        hist_jobs.append(_safe_archive(lat, lon, s, e))

    this_job = _safe_archive(lat, lon, window_start, window_end)
    ytd_job = _safe_archive(lat, lon, date(today.year, 1, 1), window_end)
    ytd_last_job = _safe_archive(
        lat, lon, date(today.year - 1, 1, 1), window_end.replace(year=today.year - 1)
    )
    last_year_job = _safe_archive(
        lat, lon, today.replace(year=today.year - 1) - timedelta(days=5), window_end.replace(year=today.year - 1)
    )
    fx_job = forecast(lat, lon, days=7)

    gathered = await asyncio.gather(*hist_jobs, this_job, ytd_job, ytd_last_job, last_year_job, fx_job)
    hist_chunks = gathered[: len(hist_jobs)]
    this, ytd, ytd_last, last_year, fx = gathered[len(hist_jobs) :]
    _ = last_year

    def _stats(daily):
        if not daily:
            return None
        rains = [d.get("precipitation_sum") or 0 for d in daily]
        tmax = [d.get("temperature_2m_max") for d in daily if d.get("temperature_2m_max") is not None]
        tmin = [d.get("temperature_2m_min") for d in daily if d.get("temperature_2m_min") is not None]
        return {
            "rain_sum": round(sum(rains), 1),
            "rain_days": sum(1 for r in rains if r >= 2.5),
            "tmax_avg": round(mean(tmax), 1) if tmax else None,
            "tmin_avg": round(mean(tmin), 1) if tmin else None,
            "tmax_abs": round(max(tmax), 1) if tmax else None,
            "tmin_abs": round(min(tmin), 1) if tmin else None,
            "n": len(daily),
        }

    normals = [ _stats(c.get("daily") or []) for c in hist_chunks ]
    normals = [n for n in normals if n]
    normal = None
    if normals:
        normal = {
            "rain_sum": round(mean(n["rain_sum"] for n in normals), 1),
            "rain_days": round(mean(n["rain_days"] for n in normals), 1),
            "tmax_avg": round(mean(n["tmax_avg"] for n in normals if n["tmax_avg"] is not None), 1),
            "tmin_avg": round(mean(n["tmin_avg"] for n in normals if n["tmin_avg"] is not None), 1),
        }

    current_window = _stats((this or {}).get("daily") or [])

    ytd_s = _stats(ytd.get("daily") or [])
    ytd_l = _stats(ytd_last.get("daily") or [])

    monthly = _monthly(ytd.get("daily") or [])
    anomaly = None
    if current_window and normal and normal["rain_sum"]:
        anomaly = {
            "rain_pct": round(100 * (current_window["rain_sum"] - normal["rain_sum"]) / normal["rain_sum"], 1),
            "tmax_delta": round(current_window["tmax_avg"] - normal["tmax_avg"], 2)
            if current_window.get("tmax_avg") and normal.get("tmax_avg")
            else None,
        }

    series = []
    for n in normals:
        series.append(n)

    return {
        "window": {"start": window_start.isoformat(), "end": window_end.isoformat()},
        "current_30d": current_window,
        "normal_30d_10y": normal,
        "anomaly": anomaly,
        "ytd": ytd_s,
        "ytd_last_year": ytd_l,
        "monthly_ytd": monthly,
        "outlook_7d": [
            {
                "time": d.get("time"),
                "tmax": d.get("temperature_2m_max"),
                "tmin": d.get("temperature_2m_min"),
                "rain": d.get("precipitation_sum"),
            }
            for d in (fx.get("daily") or [])[:7]
        ],
        "narrative": _narrative(current_window, normal, anomaly, ytd_s, ytd_l),
    }


def _monthly(daily: list[dict]) -> list[dict]:
    bucket = defaultdict(lambda: {"rain": 0.0, "tmax": [], "tmin": []})
    for d in daily:
        key = (d.get("time") or "")[:7]
        if not key:
            continue
        bucket[key]["rain"] += d.get("precipitation_sum") or 0
        if d.get("temperature_2m_max") is not None:
            bucket[key]["tmax"].append(d["temperature_2m_max"])
        if d.get("temperature_2m_min") is not None:
            bucket[key]["tmin"].append(d["temperature_2m_min"])
    out = []
    for k in sorted(bucket):
        b = bucket[k]
        out.append(
            {
                "month": k,
                "rain": round(b["rain"], 1),
                "tmax": round(mean(b["tmax"]), 1) if b["tmax"] else None,
                "tmin": round(mean(b["tmin"]), 1) if b["tmin"] else None,
            }
        )
    return out


def _narrative(cur, normal, anomaly, ytd, ytd_last) -> str:
    bits = []
    if cur and normal and anomaly:
        sign = "wetter" if anomaly["rain_pct"] > 10 else "drier" if anomaly["rain_pct"] < -10 else "near-normal"
        bits.append(
            f"The last 30 days received {cur['rain_sum']} mm versus a 10-year normal of {normal['rain_sum']} mm "
            f"({anomaly['rain_pct']:+.0f}%, {sign})."
        )
        if anomaly.get("tmax_delta") is not None:
            bits.append(f"Daytime temperatures ran {anomaly['tmax_delta']:+.1f}°C versus the 10-year mean.")
    if ytd and ytd_last and ytd_last["rain_sum"]:
        pct = 100 * (ytd["rain_sum"] - ytd_last["rain_sum"]) / ytd_last["rain_sum"]
        bits.append(
            f"Year-to-date rainfall is {ytd['rain_sum']} mm against {ytd_last['rain_sum']} mm at this date last year "
            f"({pct:+.0f}%)."
        )
    if not bits:
        bits.append("Climate archive is still warming up for this point. Forecast outlook is shown below.")
    return " ".join(bits)
