from __future__ import annotations

from app.data.wmo_codes import describe
from app.services.weather_service import heat_index_c, rain_class


def _lvl(color: str) -> int:
    return {"green": 0, "yellow": 1, "orange": 2, "red": 3}.get(color, 0)


def evaluate(wx: dict, aq: dict | None = None, marine: dict | None = None, flood: dict | None = None) -> list[dict]:
    alerts: list[dict] = []
    daily = wx.get("daily") or []
    hourly = wx.get("hourly") or []
    current = wx.get("current") or {}
    nxt24 = hourly[:24]
    nxt72 = hourly[:72]
    d3 = daily[:3]
    d7 = daily[:7]

    rain24 = sum((h.get("precipitation") or 0) for h in nxt24)
    rain72 = sum((h.get("precipitation") or 0) for h in nxt72)
    max_hr = max((h.get("precipitation") or 0) for h in nxt24) if nxt24 else 0
    gust = max((h.get("wind_gusts_10m") or 0) for h in nxt24) if nxt24 else current.get("wind_gusts_10m") or 0
    wind = max((h.get("wind_speed_10m") or 0) for h in nxt24) if nxt24 else current.get("wind_speed_10m") or 0
    tmax = max((d.get("temperature_2m_max") or -99) for d in d3) if d3 else current.get("temperature_2m")
    tmin = min((d.get("temperature_2m_min") or 99) for d in d3) if d3 else current.get("temperature_2m")
    codes = [h.get("weather_code") or 0 for h in nxt24]
    thunder = any(c >= 95 for c in codes)
    hail = any(c in (96, 99) for c in codes)
    vis = min((h.get("visibility") or 20000) for h in nxt24) if nxt24 else current.get("visibility") or 20000
    cape = max((h.get("cape") or 0) for h in nxt24) if nxt24 else 0
    rh = current.get("relative_humidity_2m")
    temp = current.get("temperature_2m")
    hi = heat_index_c(temp, rh)

    # Rain / flood
    color = "green"
    if rain24 >= 204 or max_hr >= 80:
        color = "red"
    elif rain24 >= 115 or max_hr >= 50:
        color = "orange"
    elif rain24 >= 64 or max_hr >= 25:
        color = "yellow"
    if color != "green":
        alerts.append(
            _a(
                "rainfall",
                color,
                f"{rain_class(rain24).replace('_', ' ').title()} rain expected",
                f"{rain_class(rain24).replace('_', ' ')} वर्षा संभावित",
                f"{rain24:.0f} mm in next 24 h (peak hour {max_hr:.1f} mm). {rain72:.0f} mm over 72 h. "
                "Waterlogging, poor visibility and local landslides possible in hilly terrain.",
                {"rain24": rain24, "peak_hour": max_hr, "rain72": rain72},
            )
        )

    if thunder or cape >= 1500 or hail:
        color = "red" if hail or cape >= 2500 else "orange" if thunder or cape >= 1800 else "yellow"
        alerts.append(
            _a(
                "thunderstorm",
                color,
                "Thunderstorm / lightning" + (" with hail" if hail else ""),
                "आंधी-तूफान / बिजली" + (" व ओलावृष्टि" if hail else ""),
                "Stay indoors, unplug appliances, avoid isolated trees and water bodies. "
                "Halt tower-crane and farm work. CAPE "
                f"{cape:.0f} J/kg indicates "
                + ("extreme" if cape >= 2500 else "strong" if cape >= 1500 else "elevated")
                + " instability.",
                {"cape": cape, "hail": hail},
            )
        )

    # Heat
    if tmax is not None and tmax >= 40:
        color = "red" if tmax >= 45 else "orange" if tmax >= 43 else "yellow"
        alerts.append(
            _a(
                "heatwave",
                color,
                f"Heat stress — max {tmax:.0f}°C",
                f"गर्मी का तनाव — अधिकतम {tmax:.0f}°C",
                f"Maximum {tmax:.0f}°C in the next 3 days"
                + (f", heat index now {hi}°C." if hi else ".")
                + " Avoid outdoor work 11:00–16:00 IST, ORS for labour and livestock, never leave children in vehicles.",
                {"tmax": tmax, "heat_index": hi},
            )
        )
    elif hi and hi >= 41:
        alerts.append(
            _a(
                "heatwave",
                "orange" if hi >= 45 else "yellow",
                f"Dangerous heat index {hi}°C",
                f"खतरनाक हीट इंडेक्स {hi}°C",
                "High humidity is making it feel much hotter than the thermometer. Slow down outdoor activity.",
                {"heat_index": hi},
            )
        )

    if tmin is not None and tmin <= 4:
        color = "red" if tmin <= 2 else "orange"
        alerts.append(
            _a(
                "coldwave",
                color,
                f"Cold wave risk — min {tmin:.0f}°C",
                f"शीत लहर — न्यूनतम {tmin:.0f}°C",
                "Protect seedlings and livestock overnight. Night irrigation can reduce frost burn.",
                {"tmin": tmin},
            )
        )

    if gust and gust >= 50:
        color = "red" if gust >= 90 else "orange" if gust >= 70 else "yellow"
        alerts.append(
            _a(
                "wind",
                color,
                f"Strong winds / squall — gusts {gust:.0f} km/h",
                f"तेज हवा / झंझा — {gust:.0f} किमी/घं",
                "Secure hoardings, tin roofs and standing crop. Coastal craft should remain in harbour if Orange/Red.",
                {"gust": gust, "wind": wind},
            )
        )

    if vis is not None and vis < 1000:
        color = "red" if vis < 200 else "orange" if vis < 500 else "yellow"
        alerts.append(
            _a(
                "fog",
                color,
                f"Reduced visibility {vis:.0f} m",
                f"कम दृश्यता {vis:.0f} मी",
                "Dense fog likely. IFR/LIFR conditions for aviation. Use fog lamps on highways, not high beam.",
                {"visibility": vis},
            )
        )

    if aq:
        band = aq.get("band") or {}
        if band.get("level", 0) >= 4:
            color = "red" if band["level"] >= 6 else "orange" if band["level"] >= 5 else "yellow"
            pm = (aq.get("current") or {}).get("pm2_5")
            alerts.append(
                _a(
                    "air_quality",
                    color,
                    f"Air quality {band.get('label')}",
                    f"वायु गुणवत्ता {band.get('hi')}",
                    f"PM2.5 ≈ {pm} µg/m³. Sensitive groups should stay indoors. Use N95 if travel is essential.",
                    {"pm25": pm, "band": band},
                )
            )

    if marine and marine.get("current"):
        wh = marine["current"].get("wave_height")
        if wh and wh >= 2.5:
            color = "red" if wh >= 6 else "orange" if wh >= 4 else "yellow"
            alerts.append(
                _a(
                    "marine",
                    color,
                    f"Rough seas — waves {wh:.1f} m",
                    f"समुद्र उबड़-खाबड़ — लहरें {wh:.1f} मी",
                    "Fishermen: do not venture into the sea. Coastal craft to remain in harbour.",
                    {"wave_height": wh},
                )
            )

    if flood and flood.get("daily"):
        discharges = [d.get("river_discharge") or 0 for d in flood["daily"][:7]]
        mean = [d.get("river_discharge_mean") or 0 for d in flood["daily"][:7]]
        if discharges and mean and mean[0]:
            ratio = discharges[0] / max(mean[0], 1e-6)
            if ratio >= 2.0:
                color = "red" if ratio >= 4 else "orange" if ratio >= 3 else "yellow"
                alerts.append(
                    _a(
                        "flood",
                        color,
                        "Elevated river discharge",
                        "नदी प्रवाह बढ़ा हुआ",
                        f"Modelled discharge is {ratio:.1f}× the long-term mean. Watch CWC gauges and low-lying wards.",
                        {"ratio": ratio, "discharge": discharges[0]},
                    )
                )

    # 7-day outlook banner
    wet_days = sum(1 for d in d7 if (d.get("precipitation_sum") or 0) >= 15)
    if wet_days >= 4 and not any(a["kind"] == "rainfall" for a in alerts):
        alerts.append(
            _a(
                "rainfall",
                "yellow",
                f"Prolonged wet spell — {wet_days} of next 7 days wet",
                f"लंबा गीला दौर — अगले 7 में {wet_days} दिन गीले",
                "Plan harvest, spraying and urban drainage accordingly.",
                {"wet_days": wet_days},
            )
        )

    # Current condition severity
    cond = describe(current.get("weather_code") or 0)
    if cond["severity"] >= 4 and not any(a["kind"] == "thunderstorm" for a in alerts):
        alerts.append(
            _a(
                "nowcast",
                "orange",
                f"Nowcast: {cond['text_en']}",
                f"नाउकास्ट: {cond['text_hi']}",
                "Observed/analysed weather is already severe. Prefer shelter for the next 1–3 hours.",
                {"code": current.get("weather_code")},
            )
        )

    alerts.sort(key=lambda a: -_lvl(a["color"]))
    if not alerts:
        alerts.append(
            _a(
                "all_clear",
                "green",
                "No extreme weather warning",
                "कोई चरम मौसम चेतावनी नहीं",
                "No IMD-style colour warning is triggered from current NWP. Stay updated — nowcasts can change in minutes.",
                {},
            )
        )
    return alerts


def _a(kind, color, title, title_hi, detail, metrics) -> dict:
    actions = {
        "green": "No immediate action. Continue routine monitoring.",
        "yellow": "Be aware. Review plans, follow updates every 3 hours.",
        "orange": "Be prepared. Limit exposure, pre-position resources, inform communities.",
        "red": "Take action. Evacuate if ordered, suspend outdoor work and fishing, run emergency SOP.",
    }
    return {
        "kind": kind,
        "color": color,
        "level": _lvl(color),
        "title": title,
        "title_hi": title_hi,
        "detail": detail,
        "action": actions[color],
        "metrics": metrics,
        "source": "Vayudoot warning engine (NWP + IMD thresholds)",
    }


def headline(alerts: list[dict]) -> dict:
    top = alerts[0] if alerts else None
    return {
        "color": top["color"] if top else "green",
        "title": top["title"] if top else "All clear",
        "title_hi": top["title_hi"] if top else "सभी साफ",
        "count": sum(1 for a in alerts if a["color"] != "green"),
    }
