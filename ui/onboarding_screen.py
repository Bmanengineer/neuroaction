import customtkinter as ctk

BG = "#0a0a0f"
CARD_BG = "#0d1117"
ACCENT = "#00ff88"
ACCENT_BLUE = "#00aaff"
ACCENT_YELLOW = "#ffaa00"
DANGER = "#ff3366"
TEXT_DIM = "#555577"
TEXT_BRIGHT = "#e0e0ff"
FONT_MONO = "Consolas"

DIFF_INFO = {
    "easy":   ("EASY",   "#00aaff", "Simple arithmetic",  "Single-digit add & subtract"),
    "medium": ("MEDIUM", "#00ff88", "Mixed challenges",   "Math + Memory + Typing"),
    "hard":   ("HARD",   "#ff3366", "Full brain workout", "Multi-step + Sequences + Logic"),
}


class OnboardingScreen(ctk.CTkToplevel):
    def __init__(self, master, on_complete):
        super().__init__(master)
        self.on_complete = on_complete
        self._selected_diff = "medium"
        self.configure(fg_color=BG)
        self.attributes("-fullscreen", True)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", lambda: None)
        self.bind("<Escape>", lambda e: "break")
        self._slides = []
        self._current = 0
        self._build_all_slides()
        self._show_slide(0)

    def _build_all_slides(self):
        self._slides = [self._build_intro(), self._build_how_it_works(), self._build_difficulty_picker()]

    def _show_slide(self, idx: int):
        for i, slide in enumerate(self._slides):
            if i == idx:
                slide.place(relx=0, rely=0, relwidth=1, relheight=1)
                slide.lift()
            else:
                slide.place_forget()
        self._current = idx

    def _next(self):
        if self._current < len(self._slides) - 1:
            self._show_slide(self._current + 1)
        else:
            self._finish()

    def _finish(self):
        self.on_complete({"difficulty": self._selected_diff, "count": 3, "sound": True})
        self.destroy()

    def _cta_button(self, parent, text, command, color=ACCENT):
        return ctk.CTkButton(parent, text=text, font=ctk.CTkFont(FONT_MONO, 17, "bold"),
                             fg_color=color, hover_color="#00cc6a", text_color="#0a0a0f",
                             height=58, width=320, corner_radius=12, command=command)

    def _step_dots(self, parent, active):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(pady=(0, 30))
        for i in range(3):
            ctk.CTkLabel(row, text="●", font=ctk.CTkFont(FONT_MONO, 14),
                         text_color=ACCENT if i == active else "#1e1e3a").pack(side="left", padx=5)

    def _build_intro(self):
        slide = ctk.CTkFrame(self, fg_color=BG)
        center = ctk.CTkFrame(slide, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(center, text="NEUROACTION", font=ctk.CTkFont(FONT_MONO, 64, "bold"),
                     text_color=TEXT_BRIGHT).pack()
        ctk.CTkLabel(center, text="Earn your distractions.\nThe internet, on your terms.",
                     font=ctk.CTkFont(FONT_MONO, 20), text_color=TEXT_DIM, justify="center").pack(pady=(16, 48))
        self._cta_button(center, "GET STARTED  ->", self._next).pack()
        self._step_dots(slide, 0)
        return slide

    def _build_how_it_works(self):
        slide = ctk.CTkFrame(self, fg_color=BG)
        center = ctk.CTkFrame(slide, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(center, text="HOW IT WORKS", font=ctk.CTkFont(FONT_MONO, 38, "bold"),
                     text_color=TEXT_BRIGHT).pack(pady=(0, 40))
        for icon, title, desc in [
            ("[ SOLVE ]", "SOLVE A CHALLENGE", "Math, memory sequences & typing tests"),
            ("[ EARN  ]", "EARN 25 MINUTES",   "One completed set = one session unlocked"),
            ("[ FOCUS ]", "THE COGNITIVE TAX", "Friction, not restriction - your choice"),
        ]:
            row = ctk.CTkFrame(center, fg_color=CARD_BG, corner_radius=14, width=560)
            row.pack(fill="x", pady=8, ipady=10)
            row.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(row, text=icon, font=ctk.CTkFont(FONT_MONO, 15, "bold"),
                         text_color=ACCENT).grid(row=0, column=0, padx=(24, 16), rowspan=2)
            ctk.CTkLabel(row, text=title, font=ctk.CTkFont(FONT_MONO, 15, "bold"),
                         text_color=ACCENT, anchor="w").grid(row=0, column=1, sticky="w", pady=(10, 0))
            ctk.CTkLabel(row, text=desc, font=ctk.CTkFont(FONT_MONO, 13),
                         text_color=TEXT_DIM, anchor="w").grid(row=1, column=1, sticky="w", pady=(0, 10))
        self._cta_button(center, "CONTINUE  ->", self._next).pack(pady=(36, 0))
        self._step_dots(slide, 1)
        return slide

    def _build_difficulty_picker(self):
        slide = ctk.CTkFrame(self, fg_color=BG)
        center = ctk.CTkFrame(slide, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(center, text="CHOOSE YOUR TAX LEVEL",
                     font=ctk.CTkFont(FONT_MONO, 36, "bold"), text_color=TEXT_BRIGHT).pack(pady=(0, 8))
        ctk.CTkLabel(center, text="You can change this any time in Settings",
                     font=ctk.CTkFont(FONT_MONO, 13), text_color=TEXT_DIM).pack(pady=(0, 32))
        cards_row = ctk.CTkFrame(center, fg_color="transparent")
        cards_row.pack()
        self._diff_cards = {}
        for key, (label, color, title, subtitle) in DIFF_INFO.items():
            card = ctk.CTkFrame(cards_row, fg_color=CARD_BG, corner_radius=16,
                                border_width=2,
                                border_color=color if key == "medium" else "#1a1a2e",
                                width=200, height=160)
            card.pack(side="left", padx=12)
            card.pack_propagate(False)
            self._diff_cards[key] = card
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(FONT_MONO, 13, "bold"),
                         fg_color=color if key == "medium" else "#1a1a2e",
                         text_color="#0a0a0f" if key == "medium" else TEXT_DIM,
                         corner_radius=4, width=80).pack(pady=(20, 8))
            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(FONT_MONO, 14, "bold"),
                         text_color=TEXT_BRIGHT).pack()
            ctk.CTkLabel(card, text=subtitle, font=ctk.CTkFont(FONT_MONO, 11),
                         text_color=TEXT_DIM).pack(pady=(4, 0))
            for w in [card] + list(card.winfo_children()):
                w.bind("<Button-1>", lambda e, k=key: self._select_diff(k))
        self._cta_button(center, "START MY FIRST CHALLENGE  ->", self._next).pack(pady=(36, 0))
        self._step_dots(slide, 2)
        return slide

    def _select_diff(self, key):
        self._selected_diff = key
        for k, card in self._diff_cards.items():
            _, color, _, _ = DIFF_INFO[k]
            selected = k == key
            card.configure(border_color=color if selected else "#1a1a2e")
            for child in card.winfo_children():
                if isinstance(child, ctk.CTkLabel) and child.cget("text") == DIFF_INFO[k][0]:
                    child.configure(fg_color=color if selected else "#1a1a2e",
                                    text_color="#0a0a0f" if selected else TEXT_DIM)
