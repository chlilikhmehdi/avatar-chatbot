from langdetect import detect

SUPPORTED = {"fr", "ar", "en"}

LANG_LABELS = {
    "fr": "Français 🇫🇷",
    "ar": "العربية 🇲🇦",
    "en": "English 🇬🇧"
}

def detect_language(text: str) -> str:
    """Retourne 'fr', 'ar', ou 'en'. Défaut: 'fr'"""
    if not text.strip():
        return "fr"
    try:
        lang = detect(text)
        return lang if lang in SUPPORTED else "fr"
    except:
        return "fr"

def get_label(lang: str) -> str:
    return LANG_LABELS.get(lang, "Français 🇫🇷")