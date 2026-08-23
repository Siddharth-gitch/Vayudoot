# Vayudoot — SIH 2026 pitch (PS 26068)

**One line.** India’s weather, spoken — a deployable conversational intelligence layer on live NWP, IMD thresholds and rural voice.

**Problem.** Forecasts live in PDFs, GIS nowcasts, satellite products and city pages. A farmer, a DEOC and an airline dispatcher cannot share one actionable sentence.

**Product.** Vayudoot (वायुदूत, “messenger of the wind”) is a mobile-ready command centre + chatbot that answers in English, Hindi or Hinglish, with voice, and grounds every number in GFS / ECMWF / ICON.

**Demo script (3 minutes).**

1. Mission Control opens on Kanpur — live temp, hourly rain bars, colour mosaic of 24 Indian cities.
2. Vani: “कल कानपुर में बारिश होगी क्या?” — Hindi reply with mm, probability, tomorrow max/min.
3. “Should I irrigate wheat in Punjab?” — hold/irrigate SOP from 48 h rain + ET₀.
4. Early Warning Desk — Red thunderstorm/hail (if active) using IMD rain/CAPE/heat rules.
5. Climate Desk — 30-day rain vs 6-year ERA5 normal + model consensus table.
6. Atlas — click Guwahati / Mumbai to retarget the whole stack.

**Why we win evaluation.**

| Criterion | Evidence |
|---|---|
| Accuracy | No free-text rainfall — NLG bound to model fields |
| Latency | Chat ~1–2 s including upstream NWP |
| Multilingual | Script detect + bilingual cards + `hi-IN` voice |
| UI | Mission-control UI, not a chatbot toy |
| Scale | FastAPI + cache + Docker; Postgres-ready schema |
| Innovation | Multi-model spread, five sector SOPs, rural voice |
| Real met integration | Live GFS/ECMWF/ICON/ERA5/CAMS/marine/flood; IMD key slot |

**Ask of MoES / IMD.** Issue an `IMD_API_KEY` so district warnings, nowcast and city forecast replace the threshold engine as the primary source. The adapter is already in `imd_client.py`.
