import speech_recognition as sr
import os
import json
import wave
from services.language_detector import detect_language

# Pour Vosk (hors-ligne)
try:
    import vosk
    import pyaudio
    VOSK_AVAILABLE = True
except ImportError:
    VOSK_AVAILABLE = False

LANG_CODES = {
    "fr": "fr-FR",
    "ar": "ar-MA",
    "en": "en-US"
}

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOSK_MODELS = {
    "fr": os.path.join(_BASE_DIR, "models", "vosk-model-small-fr-0.22"),
    "en": os.path.join(_BASE_DIR, "models", "vosk-model-small-en-us-0.15"),
}

def listen_vosk(lang="fr", status_callback=None) -> str:
    """Utilise Vosk pour la reconnaissance vocale hors ligne."""
    model_path = VOSK_MODELS.get(lang)
    if not model_path or not os.path.exists(model_path):
        return "" # Modèle non trouvé, on passe au fallback
        
    if status_callback:
        status_callback("🎙 Vosk (Offline) : Parlez...")
        
    model = vosk.Model(model_path)
    rec = vosk.KaldiRecognizer(model, 16000)
    
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8000)
    stream.start_stream()
    
    text = ""
    # On écoute pendant un temps défini (ou jusqu'au silence, simplifié ici)
    for _ in range(0, int(16000 / 8000 * 5)): # 5 secondes d'écoute max
        data = stream.read(8000, exception_on_overflow=False)
        if rec.AcceptWaveform(data):
            res = json.loads(rec.Result())
            text += res.get("text", "") + " "
            break # On arrête à la première phrase

    # Récupérer le reste
    res = json.loads(rec.FinalResult())
    text += res.get("text", "")
    
    stream.stop_stream()
    stream.close()
    p.terminate()
    
    return text.strip()

def listen(status_callback=None) -> str:
    """
    Écoute le micro et retourne le texte reconnu.
    Essaie d'abord Vosk hors-ligne, puis fallback sur SpeechRecognition en ligne.
    """
    # Essai Vosk pour le français par défaut (si installé)
    if VOSK_AVAILABLE:
        try:
            text = listen_vosk("fr", status_callback)
            if text:
                return text
        except Exception as e:
            print(f"Vosk error: {e}")

    # Fallback sur Google SpeechRecognition (Nécessite Internet)
    r = sr.Recognizer()
    r.pause_threshold = 1.0
    r.energy_threshold = 300

    try:
        with sr.Microphone() as source:
            if status_callback:
                status_callback("🎙 Calibration (Online)...")
            r.adjust_for_ambient_noise(source, duration=1)

            if status_callback:
                status_callback("🎙 Parlez maintenant...")
            audio = r.listen(source, timeout=8, phrase_time_limit=10)

        if status_callback:
            status_callback("⏳ Reconnaissance...")

        # Essai FR d'abord, puis EN, puis AR
        for lang_code in ["fr-FR", "en-US", "ar-MA"]:
            try:
                text = r.recognize_google(audio, language=lang_code)
                if text:
                    return text
            except sr.UnknownValueError:
                continue

        return ""

    except sr.WaitTimeoutError:
        if status_callback:
            status_callback("⏰ Timeout — réessayez")
        return ""
    except Exception as e:
        if status_callback:
            status_callback(f"Erreur micro : {e}")
        return ""