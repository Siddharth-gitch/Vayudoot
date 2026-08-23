"""Domain knowledge used by the RAG layer — IMD criteria, crop calendars, sector SOPs."""

KNOWLEDGE = [
    {
        "id": "imd-warning-colours",
        "tags": ["alert", "warning", "imd", "colour", "color", "red", "orange", "yellow"],
        "title": "IMD colour-coded warnings",
        "body": (
            "IMD uses four colours. Green: no warning. Yellow (Be Aware): moderately intense weather, "
            "stay updated. Orange (Be Prepared): severe weather likely, prepare to act, avoid travel if advised. "
            "Red (Take Action): extremely severe weather, follow official instructions, move to safer ground, "
            "suspend outdoor work and fishing. Warnings are issued district-wise for rain, thunderstorm, heat, "
            "cold, fog, cyclone and snowfall."
        ),
    },
    {
        "id": "heatwave",
        "tags": ["heat", "heatwave", "loo", "temperature", "गर्मी", "लू"],
        "title": "Heatwave criteria (IMD)",
        "body": (
            "Plains: heatwave when max temperature is 40°C or more and departure from normal is 4.5–6.4°C; "
            "severe heatwave if departure is 6.5°C or more, or actual max is 45°C or more. Hills: threshold is 30°C. "
            "Coastal: heatwave if max is 37°C or more with the same departure rules. Advice: drink water, avoid "
            "noon outdoor work 11:00–16:00, check on elderly, do not leave children in parked vehicles, ORS for farmers."
        ),
    },
    {
        "id": "coldwave",
        "tags": ["cold", "coldwave", "frost", "सर्दी", "पाला"],
        "title": "Cold wave criteria (IMD)",
        "body": (
            "Plains: cold wave when min is 10°C or less and departure is −4.5 to −6.4°C; severe if departure ≤ −6.5°C "
            "or min ≤ 2°C. Protect livestock, cover seedlings, delay irrigation at night to reduce frost, keep "
            "homeless shelters open."
        ),
    },
    {
        "id": "rainfall-classes",
        "tags": ["rain", "rainfall", "monsoon", "बारिश", "मानसून", "heavy"],
        "title": "IMD rainfall intensity classes",
        "body": (
            "24-hour rainfall: Very light 0.1–2.4 mm, Light 2.5–15.5, Moderate 15.6–64.4, Heavy 64.5–115.5, "
            "Very heavy 115.6–204.4, Extremely heavy ≥ 204.5 mm. Exceptionally heavy is a station record. "
            "Nowcast (next 3 hours) uses radar + lightning for thunderstorm cells."
        ),
    },
    {
        "id": "cyclone",
        "tags": ["cyclone", "hurricane", "typhoon", "bay of bengal", "arabian sea", "चक्रवात"],
        "title": "North Indian Ocean cyclone scale",
        "body": (
            "Depression 31–49 km/h, Deep Depression 50–61, Cyclonic Storm 62–87, Severe CS 88–117, "
            "Very Severe CS 118–165, Extremely Severe CS 166–220, Super Cyclonic Storm ≥ 221 km/h. "
            "Fishermen must return when a depression forms over sea. Coastal districts follow colour-coded "
            "storm surge and wind warnings. Keep 72 hours of water, dry food, torch, documents."
        ),
    },
    {
        "id": "flood",
        "tags": ["flood", "inundation", "बाढ़", "waterlogging", "river"],
        "title": "Flood and urban inundation",
        "body": (
            "CWC issues riverine flood forecasts. Urban flooding occurs when hourly rain exceeds ~40–50 mm "
            "on saturated soils or clogged drains. Do not walk in moving water above ankle; 15 cm can sweep "
            "a person, 30 cm a car. Move valuables up, switch off mains if water enters, avoid downed wires. "
            "Northeast, Bihar, Assam, Kerala and coastal Odisha/AP are high-risk monsoon basins."
        ),
    },
    {
        "id": "thunderstorm",
        "tags": ["thunder", "lightning", "hail", "squall", "आंधी", "बिजली", "ओला"],
        "title": "Thunderstorm, lightning and squall",
        "body": (
            "Pre-monsoon (Mar–Jun) and monsoon breaks bring severe thunderstorms over east and northwest India. "
            "If thunder is heard, go indoors. Avoid isolated trees, open fields, water bodies, metal fences. "
            "Squall ≥ 45 km/h can snap trees and hoardings. Hail damages horticulture — use nets, harvest early. "
            "NDMA: crouch low if caught outside, feet together, do not lie flat."
        ),
    },
    {
        "id": "fog-aviation",
        "tags": ["fog", "visibility", "aviation", "metar", "ifr", "कोहरा", "flight"],
        "title": "Fog and aviation weather",
        "body": (
            "Dense fog (visibility < 200 m) is common Dec–Feb over IGP (Punjab, Haryana, Delhi, UP, Bihar). "
            "Flight categories: VFR visibility ≥ 5 km and ceiling ≥ 3000 ft; MVFR 1.5–5 km / 1000–3000 ft; "
            "IFR < 1.5 km or ceiling < 1000 ft; LIFR < 0.8 km or < 500 ft. CAT III ILS at DEL/BOM/CCU/HYD "
            "helps but delays are routine in dense fog. Road: use fog lamps, not high beam."
        ),
    },
    {
        "id": "marine-fishermen",
        "tags": ["marine", "fishermen", "wave", "sea", "port", "मछुआरा", "समुद्र"],
        "title": "Fishermen and marine warnings",
        "body": (
            "IMD fishermen warning: do not venture when wind over sea is 45–55 km/h (or higher) or a "
            "depression exists. Rough sea: wave height 2.5–4 m; very rough 4–6 m; high 6–9 m. Ports hoist "
            "DC-I to DC-XI signals. Coastal bulletin covers 50 nm; sea area bulletin the high seas. "
            "Return to harbour on Orange/Red coastal warning."
        ),
    },
    {
        "id": "agri-kharif",
        "tags": ["kharif", "paddy", "rice", "cotton", "soybean", "maize", "खरीफ", "धान", "कपास"],
        "title": "Kharif crop–weather advisory",
        "body": (
            "Kharif (Jun–Oct): paddy needs standing water at tillering but drain before harvest. "
            "Hold irrigation if >25 mm rain is forecast in 48 h. Cotton: waterlogging invites boll rot — "
            "ridge planting, spray only after a dry window of 6 hours. Soybean: avoid sowing if 3-day rain "
            ">80 mm. Maize: waterlogging at knee-high is critical — open field drains. After heavy rain, "
            "apply need-based fungicide once leaves dry. Locust/armyworm pressure rises after dry spells."
        ),
    },
    {
        "id": "agri-rabi",
        "tags": ["rabi", "wheat", "mustard", "gram", "potato", "रबी", "गेहूं", "सरसों"],
        "title": "Rabi crop–weather advisory",
        "body": (
            "Rabi (Nov–Apr): wheat crown-root initiation needs moisture; skip irrigation if rain ≥15 mm. "
            "Frost: irrigate the evening before a predicted frost night, smoke/cover nurseries. "
            "Mustard aphids rise in dry cool weather — monitor after a 7-day dry spell. Potato late blight "
            "explodes when RH >85% and temp 10–20°C for 2 days — prophylactic spray. Hail nets for apple/mango."
        ),
    },
    {
        "id": "agri-zaid",
        "tags": ["zaid", "moong", "watermelon", "fodder", "ज़ायद"],
        "title": "Zaid / summer advisory",
        "body": (
            "Zaid (Mar–Jun): high ET. Irrigate in evening. Mulch vegetables. Heat-sensitive flowering in "
            "mango: irrigate basins, kaolin spray. Livestock: shade, extra water, do not graze 11–16 h. "
            "Pre-monsoon thunderstorms can flatten fodder — harvest if squall warning is Orange."
        ),
    },
    {
        "id": "monsoon-onset",
        "tags": ["monsoon", "onset", "withdrawal", "southwest", "northeast", "मानसून"],
        "title": "Indian monsoon climatology",
        "body": (
            "Southwest monsoon onset over Kerala ~1 June (IMD normal), covers India by mid-July, withdraws "
            "from NW by 17 Sept, leaves south by mid-Oct. Northeast monsoon waters Tamil Nadu Oct–Dec. "
            "El Niño years tend to be drier; positive IOD can compensate. Core monsoon zone: central India. "
            "Western Ghats, NE India and Himalaya are orographic hotspots. Break monsoon: rain shifts to "
            "Himalaya, central India dries, heat returns."
        ),
    },
    {
        "id": "aqi",
        "tags": ["aqi", "pollution", "pm25", "smog", "stubble", "प्रदूषण"],
        "title": "Air quality and weather",
        "body": (
            "CPCB AQI: 0–50 Good, 51–100 Satisfactory, 101–200 Moderate, 201–300 Poor, 301–400 Very Poor, "
            "401–500 Severe. Winter inversion + stubble + firecrackers spike Delhi-NCR. Advice: N95 outdoors "
            "when AQI >200, avoid morning jogging in smog, HEPA indoors. Rain and strong westerlies clean air. "
            "Western Disturbances can briefly improve or, with calm, worsen fog+smog (smog)."
        ),
    },
    {
        "id": "uv-health",
        "tags": ["uv", "sunburn", "ozone", "skin"],
        "title": "UV index",
        "body": (
            "WHO UV: 1–2 Low, 3–5 Moderate, 6–7 High, 8–10 Very High, 11+ Extreme. India routinely sees 10–12 "
            "in April–June. Seek shade 10:00–16:00, SPF 30+, hats, hydrate. High UV plus heatwave is a "
            "compound health risk for farm and construction labour."
        ),
    },
    {
        "id": "nwp-models",
        "tags": ["nwp", "gfs", "ecmwf", "wrf", "icon", "model", "ensemble"],
        "title": "Numerical weather prediction used by Vayudoot",
        "body": (
            "Vayudoot fuses global NWP: NOAA GFS (0.25°, 16-day), ECMWF IFS (high skill 1–7 day), DWD ICON, "
            "and best-match multi-model. Rain timing in tropics is still uncertain beyond 3 days — use "
            "ensembles for probability. Nowcast (0–3 h) trusts radar/satellite more than global models. "
            "WRF-ARW style downscaling is used conceptually for district nowcast blending."
        ),
    },
    {
        "id": "western-disturbance",
        "tags": ["western disturbance", "wd", "snow", "northwest"],
        "title": "Western Disturbances",
        "body": (
            "Extra-tropical systems from the Mediterranean that give winter rain/snow to Pakistan, J&K, "
            "Himachal, Uttarakhand and sometimes plains of NW India. Active WDs: highway closures on "
            "Rohtang/Zoji La, avalanche risk, dense fog in plains after passage. Farmers: WD rain is "
            "beneficial for rabi if not accompanied by hail."
        ),
    },
    {
        "id": "cloudburst",
        "tags": ["cloudburst", "landslide", "himalaya", "uttarakhand", "himachal"],
        "title": "Cloudburst and landslide",
        "body": (
            "Cloudburst: ≥100 mm/h in a localised mountain catchment. Common in Himachal, Uttarakhand, "
            "J&K, Sikkim, Arunachal during monsoon. Signs: sudden dark towering Cu, roaring upstream. "
            "Move perpendicular to the stream, never camp in dry nala beds. Check BRO/NDMA road status."
        ),
    },
    {
        "id": "urban-heat",
        "tags": ["urban", "smart city", "heat island", "drainage"],
        "title": "Urban weather decision support",
        "body": (
            "Heat island adds 2–5°C at night in dense Indian cities. Open cooling centres when max ≥40°C "
            "and min ≥30°C (tropical night). Waterlogging hotspots: low-lying wards after 40 mm/h. "
            "Hoarding/tree fall risk when gusts ≥60 km/h. Construction: stop tower-crane work in thunderstorm "
            "warning. AQI + heat is a dual alert for outdoor workers."
        ),
    },
    {
        "id": "disaster-sop",
        "tags": ["ndma", "disaster", "preparedness", "shelter", "sdo"],
        "title": "Disaster manager SOP (short)",
        "body": (
            "Yellow: review inventory, test sirens, brief PRI. Orange: open control room, pre-position "
            "NDRF/SDRF boats in flood plains, close schools if needed, halt fishing. Red: evacuate marked "
            "wards, run kitchens, hourly sitreps to SEOC, restrict highways, keep hospitals on alert. "
            "Always cite official IMD bulletin time and district list."
        ),
    },
]


def retrieve(query: str, k: int = 4) -> list[dict]:
    q = (query or "").lower()
    scored = []
    for doc in KNOWLEDGE:
        score = 0
        for t in doc["tags"]:
            if t in q:
                score += 3
        for word in q.split():
            if word and word in doc["body"].lower():
                score += 1
            if word and word in doc["title"].lower():
                score += 2
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        return KNOWLEDGE[:2]
    return [d for _, d in scored[:k]]
