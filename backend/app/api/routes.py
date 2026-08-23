from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.data.indian_locations import CITIES, STATES, nearby_places
from app.database import add_watch, list_conversations, list_watches
from app.services import weather_service as ws
from app.services.climate_service import climate_brief
from app.services.geocoding import geocode, reverse
from app.services.nwp_service import MODELS, compare_models
from app.services.orchestrator import chat_turn, snapshot

router = APIRouter()


class ChatIn(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: str | None = None
    lat: float | None = None
    lon: float | None = None
    place: str | None = None
    lang: str | None = None


class WatchIn(BaseModel):
    place: str
    lat: float
    lon: float
    kinds: list[str] = ["rainfall", "heatwave", "thunderstorm", "flood"]
    lang: str = "en"


@router.get("/health")
async def health():
    return {"ok": True, "service": "vayudoot", "version": "1.0.0"}


@router.post("/chat")
async def chat(body: ChatIn):
    try:
        return await chat_turn(body.model_dump())
    except Exception as e:
        raise HTTPException(502, f"Intelligence engine failed: {e}") from e


@router.get("/conversations")
async def conversations():
    return {"items": await list_conversations()}


@router.get("/weather")
async def weather(
    lat: float = Query(...),
    lon: float = Query(...),
    place: str | None = None,
    days: int = 14,
):
    data = await ws.forecast(lat, lon, days=days)
    return {"place": place, "lat": lat, "lon": lon, **data}


@router.get("/snapshot")
async def get_snapshot(
    lat: float = Query(26.4499),
    lon: float = Query(80.3319),
    place: str | None = "Kanpur",
):
    return await snapshot(lat, lon, place)


@router.get("/alerts")
async def alerts(lat: float = Query(26.4499), lon: float = Query(80.3319), place: str | None = None):
    pack = await snapshot(lat, lon, place)
    return {"place": pack["place"], "headline": pack["headline"], "alerts": pack["alerts"]}


@router.get("/advisory")
async def advisory(lat: float = Query(26.4499), lon: float = Query(80.3319), place: str | None = None):
    pack = await snapshot(lat, lon, place)
    return {"place": pack["place"], "advisory": pack["advisory"], "context": pack["advisory"].get("context")}


@router.get("/climate")
async def climate(lat: float = Query(26.4499), lon: float = Query(80.3319)):
    return await climate_brief(lat, lon)


@router.get("/nwp")
async def nwp(lat: float = Query(26.4499), lon: float = Query(80.3319)):
    return {"catalog": MODELS, **(await compare_models(lat, lon))}


@router.get("/air")
async def air(lat: float = Query(...), lon: float = Query(...)):
    return await ws.air_quality(lat, lon)


@router.get("/marine")
async def marine(lat: float = Query(...), lon: float = Query(...)):
    return await ws.marine(lat, lon)


@router.get("/geocode")
async def do_geocode(q: str):
    hit = await geocode(q)
    if not hit:
        raise HTTPException(404, "Place not found")
    return hit


@router.get("/reverse")
async def do_reverse(lat: float, lon: float):
    return await reverse(lat, lon)


@router.get("/places")
async def places(q: str = "", limit: int = 20):
    ql = q.lower().strip()
    if not ql:
        # featured
        featured = ["Kanpur", "Delhi", "Mumbai", "Chennai", "Kolkata", "Bengaluru", "Hyderabad", "Lucknow", "Guwahati", "Srinagar"]
        items = [c for c in CITIES if c["name"] in featured]
        return {"items": items}
    out = []
    for c in CITIES:
        blob = " ".join([c["name"], c["state"], *c.get("aliases", [])]).lower()
        if ql in blob:
            out.append(c)
        if len(out) >= limit:
            break
    return {"items": out}


@router.get("/places/nearby")
async def places_near(lat: float, lon: float):
    return {"items": nearby_places(lat, lon)}


@router.get("/states")
async def states():
    return {"items": STATES}


@router.get("/india/overview")
async def india_overview():
    """Live snapshot for a strategic set of Indian cities — command-center mosaic."""
    sample = [
        ("Srinagar", 34.0837, 74.7973),
        ("Delhi", 28.6139, 77.2090),
        ("Lucknow", 26.8467, 80.9462),
        ("Kanpur", 26.4499, 80.3319),
        ("Patna", 25.5941, 85.1376),
        ("Kolkata", 22.5726, 88.3639),
        ("Guwahati", 26.1445, 91.7362),
        ("Bhopal", 23.2599, 77.4126),
        ("Jaipur", 26.9124, 75.7873),
        ("Ahmedabad", 23.0225, 72.5714),
        ("Mumbai", 19.0760, 72.8777),
        ("Nagpur", 21.1458, 79.0882),
        ("Hyderabad", 17.3850, 78.4867),
        ("Bengaluru", 12.9716, 77.5946),
        ("Chennai", 13.0827, 80.2707),
        ("Thiruvananthapuram", 8.5241, 76.9366),
        ("Bhubaneswar", 20.2961, 85.8245),
        ("Ranchi", 23.3441, 85.3096),
        ("Raipur", 21.2514, 81.6296),
        ("Imphal", 24.8170, 93.9368),
        ("Port Blair", 11.6234, 92.7265),
        ("Leh", 34.1526, 77.5771),
        ("Panaji", 15.4909, 73.8278),
        ("Shimla", 31.1048, 77.1734),
    ]

    async def one(name, lat, lon):
        try:
            fx = await ws.forecast(lat, lon, days=3)
            cur = fx.get("current") or {}
            d0 = (fx.get("daily") or [{}])[0]
            from app.services.alerts_engine import evaluate

            al = evaluate(fx)
            top = next((a for a in al if a["color"] != "green"), al[0])
            return {
                "name": name,
                "lat": lat,
                "lon": lon,
                "temp": cur.get("temperature_2m"),
                "code": cur.get("weather_code"),
                "condition": cur.get("condition"),
                "wind": cur.get("wind_speed_10m"),
                "rh": cur.get("relative_humidity_2m"),
                "rain": d0.get("precipitation_sum"),
                "tmax": d0.get("temperature_2m_max"),
                "tmin": d0.get("temperature_2m_min"),
                "alert": {"color": top["color"], "title": top["title"], "kind": top["kind"]},
            }
        except Exception as e:
            return {"name": name, "lat": lat, "lon": lon, "error": str(e)}

    items = await asyncio.gather(*[one(*s) for s in sample])
    counts = {"green": 0, "yellow": 0, "orange": 0, "red": 0}
    for it in items:
        c = (it.get("alert") or {}).get("color")
        if c in counts:
            counts[c] += 1
    return {"items": items, "counts": counts}


@router.post("/watches")
async def create_watch(body: WatchIn):
    return await add_watch(body.place, body.lat, body.lon, body.kinds, body.lang)


@router.get("/watches")
async def watches():
    return {"items": await list_watches()}
