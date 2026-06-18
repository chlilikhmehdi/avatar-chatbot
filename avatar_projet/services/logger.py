import os
import json
from datetime import datetime

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LOG_PATH = os.path.join(_BASE_DIR, "data", "logs.json")

def log_exchange(user_text: str, lang: str, response: str):
    """Enregistre chaque échange dans logs.json."""
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "lang": lang,
        "user": user_text,
        "avatar": response
    }
    logs = []
    if os.path.exists(_LOG_PATH):
        try:
            with open(_LOG_PATH, "r", encoding="utf-8") as f:
                logs = json.load(f)
        except:
            logs = []

    logs.append(entry)

    with open(_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)