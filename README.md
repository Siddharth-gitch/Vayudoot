# Vayudoot · वायुदूत

**The Wind’s Messenger — conversational weather intelligence for India.**

Smart India Hackathon 2026 · Problem Statement **26068**  
Organisation: **Ministry of Earth Sciences (MoES)**  
Department: **India Meteorological Department**  
Theme: Disaster Management · Category: Software  
Team stack: Python / FastAPI · React · LLM-style RAG · GFS / ECMWF / ICON

Vayudoot is a **deployable** product, not a slide-ware chatbot. It unifies live numerical weather prediction, an IMD-style colour warning engine, sector advisories (agriculture, aviation, marine, urban, disaster), climate normals, voice, and Hindi/English conversation on one pane of glass.

---

## Why this exists

Weather in India is scattered across city pages, PDF bulletins, satellite products, nowcast GIS and model plots. A farmer in Unnao, a duty officer at a DEOC, a dispatcher at IGI and a researcher at IITK all need the *same truth*, in their language, in seconds.

Vayudoot is that layer.

## What it actually does

| PS requirement | How Vayudoot ships it |
|---|---|
| Real-time weather | Open-Meteo best-match blend + station-scale current conditions |
| Natural language forecasts | Intent + Indian gazetteer (600+ places, Hindi aliases) + NLG |
| NWP (GFS / WRF-class / ECMWF) | Live GFS, ECMWF IFS 0.25°, DWD ICON + consensus / spread |
| Extreme alerts | IMD colour protocol (Green / Yellow / Orange / Red) from rain classes, heat/cold wave, CAPE, gust, visibility, waves, discharge |
| Location forecasting | Gazetteer + geocoding + GPS reverse + follow-up memory |
| Multilingual | English, Hindi, Hinglish detection; Devanagari UI |
| Climate / historical | ERA5 archive, 6-year normals, YTD anomaly narrative |
| Voice for rural access | Web Speech API `hi-IN` / `en-IN` listen + speak |
| Mobile conversational platform | Responsive PWA-style React app (phone rail + chat) |
| Decision support | Farm irrigation/spray, METAR-like aviation, fishermen, municipal, NDMA SOP |

IMD official APIs (`api.imd.gov.in`) are wired as a drop-in the moment an `IMD_API_KEY` is issued. Until then the warning engine uses **the same published IMD thresholds** on open NWP so the product is honest and live on day one.

## Architecture

```
┌────────────┐   REST    ┌──────────────────┐     ┌─────────────────────┐
│  React UI  │──────────▶│  FastAPI         │────▶│  Open-Meteo         │
│  Vani chat │  /api/*   │  orchestrator    │     │  GFS ECMWF ICON     │
│  Atlas map │           │  NLP + RAG + NLG │     │  ERA5 / Air / Flood │
└────────────┘           │  warning engine  │     │  Marine / Climate   │
                         │  SQLite memory   │     └─────────────────────┘
                         └────────┬─────────┘
                                  │ optional
                                  ▼
                         IMD v1 APIs (key) · OpenAI/Groq (key)
```

- **Data layer** — forecast, hourly nowcast, daily, air quality, marine, flood, climate archive.
- **AI layer** — language detect → intent → Indian place NER (fuzzy + Devanagari) → RAG over IMD/crop/aviation knowledge → data-bound reply. Optional cloud LLM via env.
- **Application layer** — Mission Control, Vani (chat), Early Warning Desk, Climate, Sector Advisory, Atlas.

## Quick start (local / SIH demo)

```bash
# backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# frontend (another shell)
cd frontend
npm install
npm run dev
```

Open the Vite URL. The UI talks to `/api` (proxied to FastAPI). No paid keys required.

### Production (single container)

```bash
cd frontend && npm install && npm run build
cd ../backend && uvicorn app.main:app --host 0.0.0.0 --port 8000
```

FastAPI serves the built SPA from `frontend/dist`.

```bash
docker compose up --build
```

## Environment

See `.env.example`.

| Variable | Purpose |
|---|---|
| `IMD_API_KEY` | Official IMD district warning / nowcast / city forecast |
| `OPENAI_API_KEY` / `GROQ_API_KEY` | Optional LLM polish on top of the grounded engine |
| `DEFAULT_PLACE` | Fallback pin (ships as Kanpur) |

## Evaluation mapping

- **Accuracy** — replies are bound to live model numbers; no free-hallucinated rainfall.
- **Latency** — snapshot cache ~180 s; chat typically 0.4–2 s plus upstream NWP.
- **Multilingual** — Hindi script + Hinglish keywords + bilingual cards.
- **UI / accessibility** — large type, colour-blind-safe badges, voice I/O, mobile rail.
- **Scale** — stateless API, TTL cache, Docker; swap SQLite → Postgres without changing routes.
- **Innovation** — multi-model consensus, IMD-threshold engine, five sector SOPs, rural voice.
- **Real meteorological integration** — GFS/ECMWF/ICON + ERA5 + CAMS AQI + GloFAS-style discharge + marine waves.

## Use cases in the product

1. Farmer — “Should I irrigate wheat in Punjab?”
2. Aviation — “Briefing for Delhi airport”
3. Flood / cyclone — colour desk + disaster SOP
4. Smart city — waterlogging / hoarding / heat / AQI
5. Researcher — climate anomaly + NWP spread table

## Repository

```
vayudoot/
  backend/app/{api,services,data}
  frontend/src/{pages,components,hooks}
  docker-compose.yml
```

Built for SIH 2026 as a system a DEOC could actually keep open.
