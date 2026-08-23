from __future__ import annotations

import re
from datetime import date, timedelta

from app.data.indian_locations import find_place
from app.data.knowledge_base import retrieve
from app.services.translator import detect_lang

INTENTS = (
    "current",
    "forecast",
    "hourly",
    "alerts",
    "climate",
    "agriculture",
    "aviation",
    "marine",
    "urban",
    "disaster",
    "aqi",
    "nwp",
    "compare",
    "rain",
    "temp",
    "wind",
    "help",
    "greeting",
)

_PATTERNS: list[tuple[str, list[str]]] = [
    ("greeting", [r"\b(hi|hello|hey|namaste|namaskar|hola|good (morning|evening|afternoon)|प्रणाम|नमस्ते|नमस्कार)\b"]),
    ("help", [r"\b(help|what can you|kaise use|क्या कर सकते|मदद|features|capabilities)\b"]),
    ("nwp", [r"\b(gfs|ecmwf|icon|wrf|nwp|model consensus|ensemble|मॉडल)\b"]),
    ("compare", [r"\b(compare|vs|versus|difference|तुलना)\b"]),
    ("climate", [r"\b(climate|climatology|normal|anomaly|trend|historical|last year|10 year|जलवायु|औसत|पिछले साल)\b"]),
    ("agriculture", [r"\b(farm|farmer|crop|kisan|kheti|irrigat|paddy|wheat|cotton|mustard|sowing|spray|खेत|किसान|फसल|धान|गेह|सिंचाई)\b"]),
    ("aviation", [r"\b(flight|airport|aviation|metar|ifr|vfr|runway|visibility|विमान|हवाई|उड़ान)\b"]),
    ("marine", [r"\b(marine|fisherman|fishermen|wave|harbour|harbor|port|sea|boat|मछल|समुद्र|बंदरगाह|लहर)\b"]),
    ("urban", [r"\b(smart city|waterlog|drain|hoarding|heat island|municipal|शहर|जलभराव)\b"]),
    ("disaster", [r"\b(ndma|ndrf|evacuat|shelter|control room|sdo|tehsildar|आपदा|निकासी)\b"]),
    ("alerts", [r"\b(alert|warning|warn|chetavani|cyclone|flood|heatwave|cold wave|thunder|lightning|चेतावनी|बाढ़|चक्रवात|लू|आंधी|बिजली)\b"]),
    ("aqi", [r"\b(aqi|air quality|pollution|pm2|smog|प्रदूषण|वायु)\b"]),
    ("hourly", [r"\b(hourly|nowcast|next (2|3|6|12) hour|next hour|घंटे|नाउकास्ट|अगले \d+ घंटे)\b"]),
    ("rain", [r"\b(rain|rainfall|barish|baarish|shower|precip|drizzle|monsoon|बारिश|वर्षा|फुहार|मानसून|will it rain|barish hogi)\b"]),
    ("temp", [r"\b(temperature|temp|how hot|how cold|garmi|sardi|tapman|तापमान|गर्मी|सर्दी|feel like)\b"]),
    ("wind", [r"\b(wind|gust|gale|hawa|हवा|झोंका)\b"]),
    ("forecast", [r"\b(forecast|outlook|next (week|7|10|15)|7 day|week|kal|parso|tomorrow|tonight|पूर्वानुमान|आने वाले|अगले सप्ताह)\b"]),
    ("current", [r"\b(now|current|right now|abhi|aaj|today|mausam|weather|अभी|आज|मौसम)\b"]),
]


def parse(text: str, fallback_place: dict | None = None) -> dict:
    raw = (text or "").strip()
    lang = detect_lang(raw)
    low = raw.lower()

    intent = "current"
    for name, pats in _PATTERNS:
        if any(re.search(p, low, re.I) for p in pats):
            intent = name
            break

    when = _parse_when(low, raw)
    place = _extract_place(raw, low) or fallback_place
    sector = None
    if intent in {"agriculture", "aviation", "marine", "urban", "disaster"}:
        sector = intent

    followup = bool(re.search(r"\b(what about|and|wahan|waha|udhar|वहाँ|वहां|और)\b", low)) and not place

    return {
        "raw": raw,
        "lang": lang,
        "intent": intent,
        "when": when,
        "place": place,
        "sector": sector,
        "followup": followup,
        "wants_voice": bool(re.search(r"\b(speak|bolo|sunao|बोलो|सुनाओ)\b", low)),
        "knowledge": retrieve(raw, k=3),
    }


def _parse_when(low: str, raw: str) -> dict:
    today = date.today()
    if re.search(r"\b(parso|day after|परसों)\b", low):
        d = today + timedelta(days=2)
        return {"label": "day_after", "start": d.isoformat(), "days": 1}
    if re.search(r"\b(tomorrow|kal|कल)\b", low) and "aaj" not in low:
        d = today + timedelta(days=1)
        return {"label": "tomorrow", "start": d.isoformat(), "days": 1}
    if re.search(r"\b(tonight|aaj raat|आज रात)\b", low):
        return {"label": "tonight", "start": today.isoformat(), "hours": 12}
    if re.search(r"\b(next 2 hour|next two hour|2 घंटे|दो घंटे)\b", low):
        return {"label": "h2", "hours": 2}
    if re.search(r"\b(next 3 hour|3 घंटे|तीन घंटे|nowcast)\b", low):
        return {"label": "h3", "hours": 3}
    if re.search(r"\b(next 6 hour|6 घंटे)\b", low):
        return {"label": "h6", "hours": 6}
    if re.search(r"\b(next 12 hour|12 घंटे)\b", low):
        return {"label": "h12", "hours": 12}
    if re.search(r"\b(week|7 day|saat din|7 दिन|सप्ताह)\b", low):
        return {"label": "d7", "start": today.isoformat(), "days": 7}
    if re.search(r"\b(10 day|15 day|16 day|fortnight|पखवाड़ा)\b", low):
        return {"label": "d14", "start": today.isoformat(), "days": 14}
    if re.search(r"\b(today|aaj|आज)\b", low):
        return {"label": "today", "start": today.isoformat(), "days": 1}
    m = re.search(r"next (\d+) day", low)
    if m:
        n = min(16, int(m.group(1)))
        return {"label": f"d{n}", "start": today.isoformat(), "days": n}
    return {"label": "now", "start": today.isoformat(), "days": 3}


def _extract_place(raw: str, low: str) -> dict | None:
    # strip common wrappers
    cleaned = re.sub(
        r"\b(weather|forecast|mausam|in|at|for|of|over|near|around|please|kal|aaj|tomorrow|today|"
        r"barish|rain|alert|warning|kya|hai|hoga|hogi|ka|ki|ke|mein|me|मौसम|में|का|की|के|बारिश|कल|आज)\b",
        " ",
        low,
        flags=re.I,
    )
    cleaned = re.sub(r"[?!,.]+", " ", cleaned)
    cleaned = " ".join(cleaned.split())
    if cleaned:
        hit = find_place(cleaned, score_cutoff=88)
        if hit:
            return {"name": hit["name"], "state": hit.get("state"), "lat": hit["lat"], "lon": hit["lon"]}
    # scan n-grams of original
    tokens = re.findall(r"[\w\u0900-\u097F]+", raw)
    for n in (3, 2, 1):
        for i in range(len(tokens) - n + 1):
            gram = " ".join(tokens[i : i + n])
            if len(gram) < 3:
                continue
            hit = find_place(gram, score_cutoff=90)
            if hit:
                return {"name": hit["name"], "state": hit.get("state"), "lat": hit["lat"], "lon": hit["lon"]}
    return None


def compose_reply(parsed: dict, bundle: dict) -> dict:
    lang = parsed.get("lang") or "en"
    intent = parsed.get("intent")
    place = bundle.get("place") or {}
    wx = bundle.get("weather") or {}
    alerts = bundle.get("alerts") or []
    aq = bundle.get("air") or {}
    adv = bundle.get("advisory") or {}
    climate = bundle.get("climate")
    nwp = bundle.get("nwp")
    current = wx.get("current") or {}
    cond = current.get("condition") or {}
    daily = wx.get("daily") or []
    hourly = wx.get("hourly") or []
    name = place.get("name") or "your location"
    state = place.get("state") or ""

    hi = lang.startswith("hi")
    bits = []
    cards = []

    def enhi(e, h):
        return h if hi else e

    if intent == "greeting":
        text = enhi(
            "Namaste. I am Vayudoot — the wind's messenger. Ask me in English or Hindi about rain, heat, floods, "
            "farm advice, flights or the next 14 days, anywhere in India.",
            "नमस्ते। मैं वायुदूत हूँ — हवा का संदेशवाहक। हिंदी या अंग्रेज़ी में पूछें: बारिश, गर्मी, बाढ़, "
            "खेती, उड़ान या अगले १४ दिन, भारत का कोई भी स्थान।",
        )
        return {"text": text, "cards": [], "suggestions": _sugg(place)}

    if intent == "help":
        text = enhi(
            "Try: “Will it rain in Kanpur tomorrow?”, “Heatwave risk in Rajasthan”, "
            "“Should I irrigate wheat in Punjab?”, “Aviation briefing DEL”, “7-day forecast for Kochi”, "
            "or speak in Hindi — “कल लखनऊ में बारिश होगी क्या?”",
            "उदाहरण: “कल कानपुर में बारिश होगी?”, “राजस्थान में लू का खतरा”, "
            "“पंजाब में गेहूं की सिंचाई करूँ?”, “दिल्ली एयरपोर्ट ब्रीफिंग”, “कोच्चि का सात दिन का मौसम”。",
        )
        return {"text": text, "cards": [], "suggestions": _sugg(place)}

    t = current.get("temperature_2m")
    feels = current.get("apparent_temperature")
    rh = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")
    gust = current.get("wind_gusts_10m")
    rain_now = current.get("precipitation") or 0
    cond_txt = cond.get("text_hi") if hi else cond.get("text_en")

    when = parsed.get("when") or {}
    if when.get("label") == "tomorrow" and len(daily) > 1:
        d = daily[1]
    elif when.get("label") == "day_after" and len(daily) > 2:
        d = daily[2]
    else:
        d = daily[0] if daily else {}

    rain24 = sum((h.get("precipitation") or 0) for h in hourly[:24])
    pop = max((h.get("precipitation_probability") or 0) for h in hourly[:24]) if hourly else 0

    if intent in {"current", "temp", "forecast", "rain", "hourly", "wind"}:
        if hi:
            bits.append(
                f"{name}{(' ('+state+')') if state else ''} — {cond_txt}। अभी तापमान { _n(t) }°C "
                f"(महसूस {_n(feels)}°C), नमी {_n(rh)}%, हवा {_n(wind)} किमी/घं।"
            )
        else:
            bits.append(
                f"{name}{(', '+state) if state else ''} — {cond_txt}. Now {t}°C "
                f"(feels {feels}°C), humidity {rh}%, wind {wind} km/h"
                + (f" gusting {gust}." if gust else ".")
            )
        if intent in {"rain", "forecast", "hourly", "current"}:
            if hi:
                bits.append(
                    f"अगले २४ घंटे में लगभग {_n(round(rain24,1))} मिमी बारिश संभावित, अधिकतम संभावना {_n(pop)}%।"
                )
            else:
                bits.append(
                    f"About {rain24:.1f} mm rain is modelled in the next 24 h (peak probability {pop}%)."
                )
        if when.get("label") in {"tomorrow", "day_after", "d7", "today"} and d:
            if hi:
                bits.append(
                    f"{_when_hi(when)}: अधिकतम {_n(d.get('temperature_2m_max'))}°C, न्यूनतम {_n(d.get('temperature_2m_min'))}°C, "
                    f"वर्षा {_n(d.get('precipitation_sum'))} मिमी।"
                )
            else:
                bits.append(
                    f"{_when_en(when)}: max {d.get('temperature_2m_max')}°C / min {d.get('temperature_2m_min')}°C, "
                    f"rain {d.get('precipitation_sum')} mm."
                )
        if intent == "hourly" or when.get("hours"):
            hrs = when.get("hours") or 6
            slice_ = hourly[:hrs]
            wet = [h for h in slice_ if (h.get("precipitation") or 0) >= 0.2]
            if hi:
                bits.append(
                    f"अगले { _n(hrs) } घंटे: { _n(len(wet)) } घंटे गीले।"
                    + (f" पहली बारिश {wet[0]['time'][-5:]} बजे।" if wet else " सूखा रहने का अनुमान।")
                )
            else:
                bits.append(
                    f"Next {hrs} h: {len(wet)} wet hours."
                    + (f" First measurable rain around {wet[0]['time'][-5:]}." if wet else " Mostly dry.")
                )

    if intent == "alerts" or any(a["color"] in {"orange", "red"} for a in alerts):
        top = [a for a in alerts if a["color"] != "green"][:3]
        if top:
            if hi:
                bits.append("चेतावनियाँ: " + " | ".join(f"{a['title_hi']} ({a['color']})" for a in top))
            else:
                bits.append("Warnings: " + " | ".join(f"{a['title']} ({a['color']})" for a in top))
        elif intent == "alerts":
            bits.append(enhi("No colour warning is active for this location.", "यहाँ कोई रंग चेतावनी सक्रिय नहीं है।"))

    if intent == "aqi" and aq:
        band = aq.get("band") or {}
        pm = (aq.get("current") or {}).get("pm2_5")
        bits.append(
            enhi(
                f"Air quality is {band.get('label')} (EAQI { (aq.get('current') or {}).get('european_aqi') }, PM2.5 {pm} µg/m³).",
                f"वायु गुणवत्ता {band.get('hi')} (EAQI {(aq.get('current') or {}).get('european_aqi')}, पीएम२.५ {pm}).",
            )
        )

    if intent == "agriculture" and adv.get("agriculture"):
        a = adv["agriculture"]
        bits.append(enhi(a["headline"], a["headline"]))
        bits.extend(a["actions"][:3])

    if intent == "aviation" and adv.get("aviation"):
        av = adv["aviation"]
        bits.append(
            enhi(
                f"Aviation category {av['category']}. Visibility {av['visibility_km']} km. {av['notes'][0]}",
                f"उड्डयन श्रेणी {av['category']}। दृश्यता {av['visibility_km']} किमी।",
            )
        )
        bits.append(f"METAR-like: {av['metar_like']}")

    if intent == "marine" and adv.get("marine"):
        bits.append(adv["marine"]["advice"])

    if intent == "urban" and adv.get("urban"):
        bits.extend(i["text"] for i in adv["urban"]["items"][:3])

    if intent == "disaster" and adv.get("disaster"):
        dsv = adv["disaster"]
        bits.append(enhi(f"Readiness: {dsv['readiness'].upper()}", f"तत्परता: {dsv['readiness'].upper()}"))
        bits.extend(dsv["sop"][:3])

    if intent == "climate" and climate:
        bits.append(climate.get("narrative") or "")

    if intent == "nwp" and nwp:
        cons = nwp.get("consensus") or []
        if cons:
            c0 = cons[0]
            bits.append(
                enhi(
                    f"Model consensus for {c0['time']}: rain {c0.get('rain_mean')} mm "
                    f"(spread {c0.get('rain_spread')} mm, agreement {c0.get('rain_agreement')}%).",
                    f"मॉडल सहमति {c0['time']}: वर्षा {c0.get('rain_mean')} मिमी "
                    f"(फैलाव {c0.get('rain_spread')}, सहमति {c0.get('rain_agreement')}%).",
                )
            )

    # knowledge footnote
    docs = parsed.get("knowledge") or []
    if docs and intent in {"alerts", "agriculture", "aviation", "marine", "disaster", "climate", "help"}:
        bits.append(enhi("Context: ", "संदर्भ: ") + docs[0]["title"] + " — " + docs[0]["body"][:220] + "…")

    if not bits:
        bits.append(
            enhi(
                f"{name}: {cond_txt}, {t}°C. Ask me about rain, alerts, crops or the week ahead.",
                f"{name}: {cond_txt}, {t}°C। बारिश, चेतावनी, फसल या सप्ताह के बारे में पूछें।",
            )
        )

    cards.append(
        {
            "type": "now",
            "place": name,
            "state": state,
            "temp": t,
            "feels": feels,
            "rh": rh,
            "wind": wind,
            "gust": gust,
            "code": current.get("weather_code"),
            "condition": cond,
            "rain24": round(rain24, 1),
            "pop": pop,
        }
    )
    if daily:
        cards.append(
            {
                "type": "week",
                "days": [
                    {
                        "time": x.get("time"),
                        "tmax": x.get("temperature_2m_max"),
                        "tmin": x.get("temperature_2m_min"),
                        "rain": x.get("precipitation_sum"),
                        "code": x.get("weather_code"),
                        "condition": x.get("condition"),
                    }
                    for x in daily[:7]
                ],
            }
        )
    if alerts:
        cards.append({"type": "alerts", "items": alerts[:5]})

    return {"text": " ".join(b for b in bits if b), "cards": cards, "suggestions": _sugg(place)}


def _sugg(place):
    name = (place or {}).get("name") or "Kanpur"
    return [
        f"Will it rain in {name} tomorrow?",
        f"7-day forecast for {name}",
        f"Should farmers irrigate near {name}?",
        f"Alerts for {name}",
        f"{name} का मौसम कल कैसा रहेगा?",
    ]


def _when_en(when):
    return {
        "today": "Today",
        "tomorrow": "Tomorrow",
        "day_after": "Day after tomorrow",
        "d7": "This week",
        "now": "Today",
    }.get(when.get("label"), "Outlook")


def _when_hi(when):
    return {
        "today": "आज",
        "tomorrow": "कल",
        "day_after": "परसों",
        "d7": "इस सप्ताह",
        "now": "आज",
    }.get(when.get("label"), "पूर्वानुमान")


def _n(v):
    return "—" if v is None else v
