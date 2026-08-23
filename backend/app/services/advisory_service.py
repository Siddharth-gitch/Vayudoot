from __future__ import annotations

from app.services.weather_service import heat_index_c, rain_class


def build_advisories(wx: dict, aq: dict | None, marine: dict | None, place: str) -> dict:
    daily = wx.get("daily") or []
    hourly = wx.get("hourly") or []
    current = wx.get("current") or {}
    d3 = daily[:3]
    d7 = daily[:7]
    h24 = hourly[:24]
    h48 = hourly[:48]
    rain24 = sum((h.get("precipitation") or 0) for h in h24)
    rain48 = sum((h.get("precipitation") or 0) for h in h48)
    rain7 = sum((d.get("precipitation_sum") or 0) for d in d7)
    tmax = max((d.get("temperature_2m_max") or -99) for d in d3) if d3 else current.get("temperature_2m")
    tmin = min((d.get("temperature_2m_min") or 99) for d in d3) if d3 else None
    gust = max((h.get("wind_gusts_10m") or 0) for h in h24) if h24 else 0
    rh = current.get("relative_humidity_2m") or 0
    et0 = sum((d.get("et0_fao_evapotranspiration") or 0) for d in d3)
    vis_min = min((h.get("visibility") or 20000) for h in h24) if h24 else 10000
    cloud = current.get("cloud_cover") or 0
    thunder = any((h.get("weather_code") or 0) >= 95 for h in h24)
    hi = heat_index_c(current.get("temperature_2m"), current.get("relative_humidity_2m"))

    agri = _agri(place, rain24, rain48, rain7, tmax, tmin, gust, rh, et0, thunder, d7)
    aviation = _aviation(current, vis_min, gust, cloud, thunder, h24)
    marine_adv = _marine(marine, gust, thunder)
    urban = _urban(rain24, gust, tmax, hi, aq, thunder)
    disaster = _disaster(rain24, rain48, gust, thunder, tmax, vis_min)

    return {
        "agriculture": agri,
        "aviation": aviation,
        "marine": marine_adv,
        "urban": urban,
        "disaster": disaster,
        "context": {
            "place": place,
            "rain24": round(rain24, 1),
            "rain48": round(rain48, 1),
            "rain7": round(rain7, 1),
            "tmax": tmax,
            "tmin": tmin,
            "gust": gust,
            "et0_3d": round(et0, 1),
            "heat_index": hi,
            "rain_class": rain_class(rain24),
        },
    }


def _agri(place, rain24, rain48, rain7, tmax, tmin, gust, rh, et0, thunder, d7):
    actions = []
    tone = "watch"
    if rain48 >= 50:
        tone = "hold"
        actions.append("Do not irrigate — more than 50 mm rain is likely in 48 hours. Open field drains for paddy bunds that may overtop.")
        actions.append("Postpone fungicide/insecticide sprays until a 6-hour dry window after rain.")
    elif rain48 < 5 and et0 >= 12:
        tone = "irrigate"
        actions.append(f"Soil moisture stress likely (3-day ET₀ ≈ {et0:.1f} mm, little rain). Prefer evening irrigation.")
    else:
        actions.append("Match irrigation to the next wet day. Skip a turn if a 15 mm+ event is on the 7-day chart.")

    if thunder:
        actions.append("Thunderstorm/hail risk: move harvested produce under cover; delay pesticide; keep labour off open fields.")
    if gust and gust >= 50:
        actions.append("Stake banana, papaya and newly transplanted vegetables. Delay urea top-dress if wash-off is likely.")
    if tmax and tmax >= 40:
        actions.append("Heat: irrigate orchards in basins, provide shade and extra water to livestock, halt noon field work.")
    if tmin is not None and tmin <= 5:
        actions.append("Frost risk: light irrigation the evening before, cover nurseries, smoke only where legally permitted.")
    if rh >= 85 and any((d.get("temperature_2m_min") or 99) < 22 for d in d7):
        actions.append("High humidity + mild nights: watch late blight (potato/tomato) and blast (paddy). Scout lower leaves.")

    crops = [
        {"crop": "Paddy / धान", "tip": "Maintain 2–5 cm standing water at tillering; drain 7–10 days before harvest."},
        {"crop": "Wheat / गेहूं", "tip": "CRI and heading are moisture-sensitive; skip irrigation if 15 mm+ rain falls."},
        {"crop": "Cotton / कपास", "tip": "Avoid waterlogging — boll rot risk after heavy rain. Spray only in a dry window."},
        {"crop": "Mustard / सरसों", "tip": "Aphid pressure rises after a dry cool week. Avoid irrigation during flowering if rain is due."},
        {"crop": "Mango / आम", "tip": "Heat + dry wind scorches fruit set. Basin irrigation and light mulch help."},
        {"crop": "Vegetables", "tip": "Stake after squall warnings. Blight watch when RH stays above 85%."},
    ]
    return {
        "tone": tone,
        "headline": {
            "hold": "Hold irrigation and spraying",
            "irrigate": "Irrigation advised",
            "watch": "Monitor and time farm operations",
        }[tone],
        "actions": actions,
        "crops": crops,
        "place": place,
    }


def _aviation(current, vis_min, gust, cloud, thunder, h24):
    vis_km = (vis_min or 10000) / 1000.0
    ceiling_hint = "high" if cloud < 40 else "scattered" if cloud < 70 else "broken/overcast"
    if vis_km >= 5 and cloud < 50 and not thunder:
        cat, cat_d = "VFR", "Visual flight rules likely."
    elif vis_km >= 1.5:
        cat, cat_d = "MVFR", "Marginal VFR — expect restrictions for VFR traffic."
    elif vis_km >= 0.8:
        cat, cat_d = "IFR", "Instrument conditions. Delays possible at non-CAT-III fields."
    else:
        cat, cat_d = "LIFR", "Low IFR. CAT-II/III operations only. Widespread holds likely over IGP in winter."

    hours = []
    for h in h24[::3][:8]:
        hours.append(
            {
                "time": h.get("time"),
                "vis_km": round((h.get("visibility") or 0) / 1000.0, 1),
                "wind": h.get("wind_speed_10m"),
                "gust": h.get("wind_gusts_10m"),
                "wx": h.get("weather_code"),
                "temp": h.get("temperature_2m"),
            }
        )
    notes = [cat_d]
    if thunder:
        notes.append("Cumulonimbus / thunderstorm in period — hold on ramp, avoid approach through cells.")
    if gust and gust >= 45:
        notes.append(f"Crosswind/gusts to {gust:.0f} km/h — check runway alignment.")
    return {
        "category": cat,
        "visibility_km": round(vis_km, 2),
        "ceiling": ceiling_hint,
        "wind": current.get("wind_speed_10m"),
        "gust": current.get("wind_gusts_10m"),
        "notes": notes,
        "metar_like": _metar_like(current, vis_km),
        "timeline": hours,
    }


def _metar_like(cur, vis_km):
    spd = cur.get("wind_speed_10m") or 0
    gst = cur.get("wind_gusts_10m") or 0
    ddir = int(round((cur.get("wind_direction_10m") or 0) / 10.0) * 10) % 360
    vis = int(min(9999, vis_km * 1000))
    temp = int(round(cur.get("temperature_2m") or 0))
    # dew approx from rh
    rh = cur.get("relative_humidity_2m") or 50
    dew = int(round(temp - (100 - rh) / 5))
    slp = int(round((cur.get("pressure_msl") or 1013)))
    return f"{ddir:03d}{int(spd/1.852):02d}G{int(gst/1.852):02d}KT {vis:04d} {temp:02d}/{dew:02d} Q{slp}"


def _marine(marine, gust, thunder):
    wh = None
    if marine and marine.get("current"):
        wh = marine["current"].get("wave_height")
    if wh is None:
        status = "inland"
        advice = "This location is treated as inland. For a port, drop a pin on the coast."
        color = "green"
    elif wh >= 6:
        status, color, advice = "high", "red", "High seas. All fishing banned. Ports to hoist higher DC signals."
    elif wh >= 4:
        status, color, advice = "very_rough", "orange", "Very rough. Do not venture. Return if already at sea."
    elif wh >= 2.5:
        status, color, advice = "rough", "yellow", "Rough sea. Traditional craft stay ashore."
    else:
        status, color, advice = "slight", "green", "Slight to moderate. Normal fishing with routine caution."
    if thunder:
        advice += " Thunderstorm cells over water — lightning and sudden squalls."
    if gust and gust >= 45 and color == "green":
        color = "yellow"
        advice += f" Gusts {gust:.0f} km/h."
    return {"status": status, "color": color, "wave_m": wh, "advice": advice}


def _urban(rain24, gust, tmax, hi, aq, thunder):
    items = []
    if rain24 >= 40:
        items.append({"topic": "Drainage", "text": "Waterlogging likely in low-lying wards. Pre-clear storm drains and underpasses."})
    if gust and gust >= 60:
        items.append({"topic": "Wind", "text": "Hoarding, tower-crane and tree-fall risk. Stop non-essential high-rise work."})
    if tmax and tmax >= 40:
        items.append({"topic": "Heat", "text": "Open cooling centres 12:00–17:00. Shift municipal outdoor shifts to morning."})
    if thunder:
        items.append({"topic": "Lightning", "text": "Parks, ghats and stadiums: pause outdoor events for the warned window."})
    if aq and (aq.get("band") or {}).get("level", 0) >= 4:
        items.append({"topic": "Air", "text": "Restrict dust-generating construction. Advise N95 for traffic police and delivery staff."})
    if not items:
        items.append({"topic": "Routine", "text": "No urban extreme. Keep standard monsoon/heat SOP on standby."})
    return {"items": items, "heat_index": hi}


def _disaster(rain24, rain48, gust, thunder, tmax, vis_min):
    readiness = "normal"
    if rain48 >= 150 or (gust and gust >= 90) or (tmax and tmax >= 45):
        readiness = "red"
    elif rain48 >= 80 or (gust and gust >= 70) or thunder:
        readiness = "orange"
    elif rain24 >= 40 or (tmax and tmax >= 40) or (vis_min and vis_min < 500):
        readiness = "yellow"
    sop = {
        "normal": ["Routine watch at DEOC.", "Next IMD bulletin at scheduled hours."],
        "yellow": ["Activate 24×7 desk.", "Test sirens and WhatsApp groups.", "Review shelter inventory."],
        "orange": ["Pre-position boats/pumps in historic inundation wards.", "Close schools if local admin concurs.", "Halt fishing; warn highways."],
        "red": ["Evacuate marked wards.", "Hourly sitrep to SEOC.", "Hospitals on alert. Restrict highways."],
    }
    return {"readiness": readiness, "sop": sop[readiness]}
