import threading
import pyttsx3

# Codes langue pyttsx3
LANG_VOICE = {
    "fr": {"lang": "fr", "rate": 150},
    "en": {"lang": "en", "rate": 160},
    "ar": {"lang": "ar", "rate": 140},
}

def speak(text: str, lang: str = "fr", status_callback=None):
    """Synthèse vocale offline via pyttsx3 — dans un thread séparé."""
    def _speak():
        try:
            engine = pyttsx3.init()
            config = LANG_VOICE.get(lang, LANG_VOICE["fr"])
            engine.setProperty("rate", config["rate"])
            engine.setProperty("volume", 1.0)

            # Sélection voix selon langue
            voices = engine.getProperty("voices")
            for voice in voices:
                if config["lang"] in voice.languages or config["lang"] in voice.id.lower():
                    engine.setProperty("voice", voice.id)
                    break

            if status_callback:
                status_callback("🔊 Lecture...")

            engine.say(text)
            engine.runAndWait()
            engine.stop()

            if status_callback:
                status_callback("✅ Prêt")

        except Exception as e:
            if status_callback:
                status_callback(f"Erreur TTS : {e}")

    threading.Thread(target=_speak, daemon=True).start()