import json
import os
import customtkinter as ctk

BG = "#0a0a0f"
CARD_BG = "#0d1117"
ACCENT = "#00ff88"
DANGER = "#ff3366"
TEXT_DIM = "#555577"
TEXT_BRIGHT = "#e0e0ff"
FONT_MONO = "Consolas"
SETTINGS_FILE = os.path.expanduser("~/.neuroaction_settings.json")


class SettingsScreen(ctk.CTkToplevel):
    def __init__(self, master, settings: dict, stats: dict):
        super().__init__(master)
        self.settings = settings
        self.stats = stats
        self.configure(fg_color=BG)
        self.title("NeuroAction - Settings")
        self.geometry("540x580")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.grab_set()
        self._build_ui()
        self._center()

    def _build_ui(self):
        PX = 36
        ctk.CTkLabel(self, text="SETTINGS", font=ctk.CTkFont(FONT_MONO, 22, "bold"),
                     text_color=ACCENT).pack(anchor="w", padx=PX, pady=(28, 2))
        ctk.CTkLabel(self, text="Configure your cognitive tax",
                     font=ctk.CTkFont(FONT_MONO, 13), text_color=TEXT_DIM).pack(anchor="w", padx=PX, pady=(0, 22))

        ctk.CTkLabel(self, text="DIFFICULTY", font=ctk.CTkFont(FONT_MONO, 11, "bold"),
                     text_color=TEXT_DIM).pack(anchor="w", padx=PX)
        self.diff_var = ctk.StringVar(value=self.settings.get("difficulty", "medium"))
        diff_row = ctk.CTkFrame(self, fg_color="transparent")
        diff_row.pack(anchor="w", padx=PX, pady=(6, 18))
        for val, label, color in [("easy", "Easy", "#00aaff"), ("medium", "Medium", ACCENT), ("hard", "Hard", DANGER)]:
            ctk.CTkRadioButton(diff_row, text=label, variable=self.diff_var, value=val,
                               font=ctk.CTkFont(FONT_MONO, 14), fg_color=color,
                               text_color=TEXT_BRIGHT).pack(side="left", padx=(0, 28))

        ctk.CTkLabel(self, text="PROBLEMS PER SESSION", font=ctk.CTkFont(FONT_MONO, 11, "bold"),
                     text_color=TEXT_DIM).pack(anchor="w", padx=PX)
        self.count_val_label = ctk.CTkLabel(self, text=str(int(self.settings.get("count", 3))),
                                             font=ctk.CTkFont(FONT_MONO, 18, "bold"), text_color=ACCENT)
        self.count_val_label.pack(anchor="w", padx=PX, pady=(4, 2))
        self.count_slider = ctk.CTkSlider(self, from_=1, to=5, number_of_steps=4,
                                           fg_color="#1a1a2e", progress_color=ACCENT,
                                           button_color=ACCENT, command=self._on_count)
        self.count_slider.set(int(self.settings.get("count", 3)))
        self.count_slider.pack(fill="x", padx=PX, pady=(0, 20))

        ctk.CTkFrame(self, height=1, fg_color="#1a1a2e").pack(fill="x", padx=PX, pady=4)
        ctk.CTkLabel(self, text="YOUR STATS", font=ctk.CTkFont(FONT_MONO, 11, "bold"),
                     text_color=TEXT_DIM).pack(anchor="w", padx=PX, pady=(14, 8))

        stats_card = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=10)
        stats_card.pack(fill="x", padx=PX, pady=(0, 20))
        for label, val in [
            ("Problems Solved", str(self.stats.get("total_problems", 0))),
            ("Sessions Earned", str(self.stats.get("total_sessions", 0))),
            ("Current Streak", f"{self.stats.get('streak', 0)} days"),
            ("Sessions Today", str(self.stats.get("sessions_today", 0))),
        ]:
            row = ctk.CTkFrame(stats_card, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=6)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(FONT_MONO, 13),
                         text_color=TEXT_DIM).pack(side="left")
            ctk.CTkLabel(row, text=val, font=ctk.CTkFont(FONT_MONO, 13, "bold"),
                         text_color=ACCENT).pack(side="right")

        ctk.CTkButton(self, text="SAVE & CLOSE", font=ctk.CTkFont(FONT_MONO, 15, "bold"),
                      fg_color=ACCENT, hover_color="#00cc6a", text_color="#0a0a0f",
                      height=48, corner_radius=10, command=self._save).pack(fill="x", padx=PX, pady=(4, 28))

    def _on_count(self, val):
        self.count_val_label.configure(text=str(int(round(val))))

    def _save(self):
        self.settings["difficulty"] = self.diff_var.get()
        self.settings["count"] = int(round(self.count_slider.get()))
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(self.settings, f)
        except Exception:
            pass
        self.destroy()

    def _center(self):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{(sw - w) // 2}+{(sh - h) // 2}")
