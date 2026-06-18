import tkinter as tk
import threading
from ui.interface import AvatarUI
from services.language_detector import detect_language, get_label
from services.voice_input import listen
from services.ai_responder import get_response
from services.voice_output import speak
from services.logger import log_exchange

def handle_text(text):
    if not text.strip():
        return

    ui.append_message("Vous", text)
    ui.clear_entry()

    # Détection langue
    lang = detect_language(text)
    label = get_label(lang)
    ui.set_status(f"Langue : {label}")

    # Génération réponse
    response = get_response(text, lang)
    ui.append_message("Avatar 🤖", response)

    # Log
    log_exchange(text, lang, response)

    # Synthèse vocale
    speak(response, lang, status_callback=ui.set_status)

def on_send(text):
    handle_text(text)

def on_voice():
    def _listen():
        text = listen(status_callback=ui.set_status)
        if text:
            ui.set_status("✅ Reconnu")
            handle_text(text)
        else:
            ui.set_status("❌ Rien reconnu — réessayez")
    threading.Thread(target=_listen, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    ui = AvatarUI(root, on_send, on_voice)
    root.mainloop()