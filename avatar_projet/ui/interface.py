import tkinter as tk
from tkinter import scrolledtext

class AvatarUI:
    def __init__(self, root, on_send, on_voice):
        self.root = root
        self.root.title("Avatar Pédagogique")
        self.root.geometry("600x500")
        self.root.configure(bg="#1e1e2e")
        self._build(on_send, on_voice)

    def _build(self, on_send, on_voice):
        # Zone de conversation
        self.chat_area = scrolledtext.ScrolledText(
            self.root, wrap=tk.WORD, state="disabled",
            bg="#2a2a3e", fg="#cdd6f4", font=("Consolas", 11),
            borderwidth=0, padx=10, pady=10
        )
        self.chat_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Zone de saisie
        frame = tk.Frame(self.root, bg="#1e1e2e")
        frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.entry = tk.Entry(
            frame, bg="#313244", fg="#cdd6f4",
            font=("Consolas", 11), insertbackground="white",
            relief="flat", bd=5
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        self.entry.bind("<Return>", lambda e: on_send(self.entry.get()))

        tk.Button(
            frame, text="Envoyer", command=lambda: on_send(self.entry.get()),
            bg="#89b4fa", fg="#1e1e2e", font=("Consolas", 10, "bold"),
            relief="flat", padx=10
        ).pack(side=tk.LEFT, padx=(5, 0))

        tk.Button(
            frame, text="🎙", command=on_voice,
            bg="#a6e3a1", fg="#1e1e2e", font=("Consolas", 12),
            relief="flat", padx=8
        ).pack(side=tk.LEFT, padx=(5, 0))

        # Label statut
        self.status = tk.Label(
            self.root, text="Prêt", bg="#1e1e2e",
            fg="#6c7086", font=("Consolas", 9)
        )
        self.status.pack(pady=(0, 5))

    def append_message(self, sender, text, color="#cdd6f4"):
        self.chat_area.configure(state="normal")
        self.chat_area.insert(tk.END, f"{sender}: {text}\n\n")
        self.chat_area.configure(state="disabled")
        self.chat_area.see(tk.END)

    def clear_entry(self):
        self.entry.delete(0, tk.END)

    def set_status(self, text):
        self.status.config(text=text)