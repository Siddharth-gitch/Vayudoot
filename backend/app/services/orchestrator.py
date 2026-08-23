from __future__ import annotations

import asyncio
import time
import traceback

from app.config import get_settings
from app.database import add_message, get_history, log_query, new_conversation
from app.services import weather_service as ws
from app.services.advisory_service import build_advisories
from app.services.alerts_engine import evaluate, headline
from app.services.climate_service import climate_brief
from app.services.geocoding import geocode, reverse
from app.services.nlp_engine import compose_reply, parse
from app.services.nwp_service import compare_models

settings = get_settings()


async def resolve_place(parsed: dict, body: dict, history: list[dict]) -> dict:
    if body.get("lat") is not None and body.get("lon") is not None and not (parsed.get("place") and parsed["place"].get("name")):
        rev = await reverse(float(body["lat"]), float(body["lon"]))
        return rev
    if parsed.get("place"):
        return parsed["place"]
    if body.get("place"):
        g = await geocode(body["place"])
        if g:
            return g
    # follow-up from history
    for m in reversed(history):
        p = (m.get("payload") or {}).get("place")
        if p and p.get("lat"):
            return p
    if body.get("lat") is not None:
        return await reverse(float(body["lat"]), float(body["lon"]))
    return {
        "name": settings.default_place,
        "state": settings.default_state,
        "lat": settings.default_lat,
        "lon": settings.default_lon,
        "source": "default",
    }


async def pack_location(lat: float, lon: float, place_name: str, want: set[str] | None = None) -> dict:
    want = want or {"weather", "air", "alerts", "advisory"}
    weather = await ws.forecast(lat, lon, days=14)
    air = marine = flood = None
    tasks = {}
    if "air" in want:
        tasks["air"] = ws.air_quality(lat, lon)
    if "marine" in want:
        tasks["marine"] = ws.marine(lat, lon)
    if "flood" in want:
        tasks["flood"] = ws.flood(lat, lon)
    if tasks:
        keys = list(tasks)
        vals = await asyncio.gather(*tasks.values(), return_exceptions=True)
        got = dict(zip(keys, vals))
        air = got.get("air") if not isinstance(got.get("air"), Exception) else None
        marine = got.get("marine") if not isinstance(got.get("marine"), Exception) else None
        flood = got.get("flood") if not isinstance(got.get("flood"), Exception) else None

    alerts = evaluate(weather, air, marine, flood)
    advisory = build_advisories(weather, air, marine, place_name)
    return {
        "weather": weather,
        "air": air,
        "marine": marine,
        "flood": flood,
        "alerts": alerts,
        "headline": headline(alerts),
        "advisory": advisory,
    }


async def chat_turn(body: dict) -> dict:
    t0 = time.time()
    text = (body.get("message") or "").strip()
    cid = body.get("conversation_id")
    if not cid:
        conv = await new_conversation(lang=body.get("lang") or "en", place=body.get("place"))
        cid = conv["id"]
    history = await get_history(cid)
    parsed = parse(text, None)
    place = await resolve_place(parsed, body, history)
    parsed["place"] = place
    if body.get("lang") in {"en", "hi"}:
        parsed["lang"] = body["lang"]

    want = {"weather", "air", "alerts", "advisory"}
    if parsed["intent"] in {"marine"}:
        want.add("marine")
    if parsed["intent"] in {"alerts", "disaster", "flood"}:
        want.add("flood")
        want.add("marine")

    bundle = await pack_location(place["lat"], place["lon"], place["name"], want)
    bundle["place"] = place

    if parsed["intent"] == "climate":
        try:
            bundle["climate"] = await climate_brief(place["lat"], place["lon"])
        except Exception:
            bundle["climate"] = {"narrative": "Climate archive is temporarily unavailable."}
    if parsed["intent"] in {"nwp", "compare"}:
        try:
            bundle["nwp"] = await compare_models(place["lat"], place["lon"])
        except Exception:
            bundle["nwp"] = None

    reply = compose_reply(parsed, bundle)
    latency = int((time.time() - t0) * 1000)
    payload = {
        "place": place,
        "intent": parsed["intent"],
        "lang": parsed["lang"],
        "cards": reply["cards"],
        "alerts": bundle["alerts"],
        "headline": bundle["headline"],
        "advisory": bundle["advisory"] if parsed["intent"] in {"agriculture", "aviation", "marine", "urban", "disaster"} else None,
        "climate": bundle.get("climate"),
        "nwp": bundle.get("nwp"),
        "current": bundle["weather"].get("current"),
        "daily": (bundle["weather"].get("daily") or [])[:7],
        "hourly": (bundle["weather"].get("hourly") or [])[:24],
        "air": bundle.get("air"),
        "latency_ms": latency,
    }
    try:
        await add_message(cid, "user", text, {"place": place, "intent": parsed["intent"]})
        await add_message(cid, "assistant", reply["text"], payload)
        await log_query(text, parsed["intent"], place.get("name"), latency)
    except Exception:
        traceback.print_exc()

    return {
        "conversation_id": cid,
        "text": reply["text"],
        "suggestions": reply["suggestions"],
        "parsed": {"intent": parsed["intent"], "lang": parsed["lang"], "when": parsed["when"]},
        **payload,
    }


async def snapshot(lat: float, lon: float, place: str | None = None) -> dict:
    if place and (lat is None or lon is None):
        g = await geocode(place)
        if g:
            lat, lon, place = g["lat"], g["lon"], g["name"]
            state = g.get("state")
        else:
            state = None
    else:
        rev = await reverse(lat, lon)
        place = place or rev["name"]
        state = rev.get("state")
    pack = await pack_location(lat, lon, place, {"weather", "air", "alerts", "advisory", "marine", "flood"})
    pack["place"] = {"name": place, "state": state, "lat": lat, "lon": lon}
    return pack
