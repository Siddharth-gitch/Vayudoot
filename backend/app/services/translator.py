from __future__ import annotations

import re

DEVANAGARI = re.compile(r"[\u0900-\u097F]")
TAMIL = re.compile(r"[\u0B80-\u0BFF]")
TELUGU = re.compile(r"[\u0C00-\u0C7F]")
BENGALI = re.compile(r"[\u0980-\u09FF]")
GUJARATI = re.compile(r"[\u0A80-\u0AFF]")
GURMUKHI = re.compile(r"[\u0A00-\u0A7F]")
KANNADA = re.compile(r"[\u0C80-\u0CFF]")
MALAYALAM = re.compile(r"[\u0D00-\u0D7F]")
ODIA = re.compile(r"[\u0B00-\u0B7F]")

HINGLISH = {
    "mausam", "barish", "baarish", "garmi", "sardi", "andhi", "toofan", "aaj", "kal", "parso",
    "mausam kaisa", "kya hoga", "kitni", "tapman", "hawa", "nami", "cheetavni", "kheti",
    "kisan", "baadh", "baad", "kohra", "oola", "bijli",
}


def detect_lang(text: str) -> str:
    t = text or ""
    if DEVANAGARI.search(t):
        return "hi"
    if TAMIL.search(t):
        return "ta"
    if TELUGU.search(t):
        return "te"
    if BENGALI.search(t):
        return "bn"
    if GUJARATI.search(t):
        return "gu"
    if GURMUKHI.search(t):
        return "pa"
    if KANNADA.search(t):
        return "kn"
    if MALAYALAM.search(t):
        return "ml"
    if ODIA.search(t):
        return "or"
    low = t.lower()
    hits = sum(1 for w in HINGLISH if w in low)
    if hits >= 2:
        return "hi"
    return "en"


PHRASES = {
    "now": {"en": "Right now", "hi": "अभी"},
    "today": {"en": "Today", "hi": "आज"},
    "tomorrow": {"en": "Tomorrow", "hi": "कल"},
    "feels": {"en": "Feels like", "hi": "महसूस"},
    "humidity": {"en": "Humidity", "hi": "नमी"},
    "wind": {"en": "Wind", "hi": "हवा"},
    "rain": {"en": "Rain", "hi": "बारिश"},
    "alert": {"en": "Alert", "hi": "चेतावनी"},
    "forecast": {"en": "Forecast", "hi": "पूर्वानुमान"},
    "no_place": {
        "en": "I could not pin a location. Tell me a city, district or drop a map pin.",
        "hi": "स्थान स्पष्ट नहीं है। कोई शहर, ज़िला बताएं या मानचित्र पर पिन डालें।",
    },
}


def t(key: str, lang: str) -> str:
    row = PHRASES.get(key) or {}
    if lang.startswith("hi"):
        return row.get("hi") or row.get("en") or key
    return row.get("en") or key


def num(lang: str, n, unit: str = "") -> str:
    if n is None:
        return "—"
    s = str(n)
    if lang.startswith("hi"):
        trans = str.maketrans("0123456789", "०१२३४५६७८९")
        s = s.translate(trans)
    return f"{s}{unit}"
