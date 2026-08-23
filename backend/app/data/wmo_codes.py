WMO = {
    0: {"en": "Clear sky", "hi": "साफ आसमान", "icon": "sun", "severity": 0},
    1: {"en": "Mainly clear", "hi": "अधिकतर साफ", "icon": "sun", "severity": 0},
    2: {"en": "Partly cloudy", "hi": "आंशिक बादल", "icon": "cloud-sun", "severity": 0},
    3: {"en": "Overcast", "hi": "घने बादल", "icon": "cloud", "severity": 1},
    45: {"en": "Fog", "hi": "कोहरा", "icon": "fog", "severity": 2},
    48: {"en": "Depositing rime fog", "hi": "पाला युक्त कोहरा", "icon": "fog", "severity": 2},
    51: {"en": "Light drizzle", "hi": "हल्की फुहार", "icon": "drizzle", "severity": 1},
    53: {"en": "Moderate drizzle", "hi": "मध्यम फुहार", "icon": "drizzle", "severity": 1},
    55: {"en": "Dense drizzle", "hi": "घनी फुहार", "icon": "drizzle", "severity": 2},
    56: {"en": "Light freezing drizzle", "hi": "हल्की जमा देने वाली फुहार", "icon": "sleet", "severity": 2},
    57: {"en": "Dense freezing drizzle", "hi": "घनी जमा देने वाली फुहार", "icon": "sleet", "severity": 3},
    61: {"en": "Slight rain", "hi": "हल्की बारिश", "icon": "rain", "severity": 1},
    63: {"en": "Moderate rain", "hi": "मध्यम बारिश", "icon": "rain", "severity": 2},
    65: {"en": "Heavy rain", "hi": "तेज बारिश", "icon": "rain-heavy", "severity": 3},
    66: {"en": "Light freezing rain", "hi": "हल्की जमा देने वाली बारिश", "icon": "sleet", "severity": 3},
    67: {"en": "Heavy freezing rain", "hi": "तेज जमा देने वाली बारिश", "icon": "sleet", "severity": 4},
    71: {"en": "Slight snow", "hi": "हल्की बर्फबारी", "icon": "snow", "severity": 2},
    73: {"en": "Moderate snow", "hi": "मध्यम बर्फबारी", "icon": "snow", "severity": 3},
    75: {"en": "Heavy snow", "hi": "भारी बर्फबारी", "icon": "snow", "severity": 4},
    77: {"en": "Snow grains", "hi": "बर्फ के कण", "icon": "snow", "severity": 2},
    80: {"en": "Slight rain showers", "hi": "हल्की बौछारें", "icon": "showers", "severity": 1},
    81: {"en": "Moderate rain showers", "hi": "मध्यम बौछारें", "icon": "showers", "severity": 2},
    82: {"en": "Violent rain showers", "hi": "प्रचंड बौछारें", "icon": "rain-heavy", "severity": 4},
    85: {"en": "Slight snow showers", "hi": "हल्की बर्फीली बौछारें", "icon": "snow", "severity": 2},
    86: {"en": "Heavy snow showers", "hi": "भारी बर्फीली बौछारें", "icon": "snow", "severity": 4},
    95: {"en": "Thunderstorm", "hi": "आंधी-तूफान", "icon": "thunder", "severity": 4},
    96: {"en": "Thunderstorm with slight hail", "hi": "ओलावृष्टि के साथ तूफान", "icon": "hail", "severity": 4},
    99: {"en": "Thunderstorm with heavy hail", "hi": "भारी ओलावृष्टि के साथ तूफान", "icon": "hail", "severity": 5},
}


def describe(code: int, lang: str = "en") -> dict:
    item = WMO.get(int(code or 0), WMO[0])
    return {
        "code": int(code or 0),
        "text": item["hi"] if lang.startswith("hi") else item["en"],
        "text_en": item["en"],
        "text_hi": item["hi"],
        "icon": item["icon"],
        "severity": item["severity"],
    }
