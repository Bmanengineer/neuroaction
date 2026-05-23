import tkinter as tk
from datetime import date, timedelta
import customtkinter as ctk

BG = "#0a0a0f"
CARD_BG = "#0d1117"
ACCENT = "#00ff88"
ACCENT_YELLOW = "#ffaa00"
ACCENT_BLUE = "#00aaff"
DANGER = "#ff3366"
TEXT_DIM = "#555577"
TEXT_BRIGHT = "#e0e0ff"
FONT_MONO = "Consolas"


class DashboardScreen(ctk.CTkToplevel):
    def __init__(self, master, stats: dict):
        super().__init__(master)
        self.stats = stats
        self.configure(fg_color=BG)
        self.title("NeuroAction - Dashboard")
        self.geometry("700x620")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.grab_set()
        self._build_ui()
        self._center()

    def _build_ui(self):
        PX = 36
        ctk.CTkLabel(self, text="DASHBOARD", font=ctk.CTkFont(FONT_MONO, 22, "bold"),
                     text_color=ACCENT).pack(anchor="w", padx=PX, pady=(28, 2))
        ctk.CTkLabel(self, text="Your cognitive tax report",
                     font=ctk.CTkFont(FONT_MONO, 13), text_color=TEXT_DIM).pack(anchor="w", padx=PX, pady=(0, 20))

        stat_row = ctk.CTkFrame(self, fg_color="transparent")
        stat_row.pack(fill="x", padx=PX, pady=(0, 20))
        stat_row.grid_columnconfigure((0, 1, 2, 3), weight=1)
        for col, (label, value, color) in enumerate([
            ("PROBLEMS\nSOLVED", str(self.stats.get("total_problems", 0)), ACCENT),
            ("SESSIONS\nEARNED", str(self.stats.get("total_sessions", 0)), ACCENT_BLUE),
            ("DAY\nSTREAK", str(self.stats.get("streak", 0)), ACCENT_YELLOW),
            ("TODAY'S\nSESSIONS", str(self.stats.get("sessions_today", 0)), DANGER),
        ]):
            card = ctk.CTkFrame(stat_row, fg_color=CARD_BG, corner_radius=12)
            card.grid(row=0, column=col, padx=6, sticky="ew")
            ctk.CTkLabel(card, text=value, font=ctk.CTkFont(FONT_MONO, 32, "bold"),
                         text_color=color).pack(pady=(14, 2))
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(FONT_MONO, 10),
                         text_color=TEXT_DIM, justify="center").pack(pady=(0, 14))

        ctk.CTkLabel(self, text="SESSIONS PER DAY - LAST 7 DAYS",
                     font=ctk.CTkFont(FONT_MONO, 11, "bold"), text_color=TEXT_DIM).pack(anchor="w", padx=PX, pady=(4, 6))
        cf1 = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12)
        cf1.pack(fill="x", padx=PX, pady=(0, 16))
        self.session_canvas = tk.Canvas(cf1, bg=CARD_BG, highlightthickness=0, height=160)
        self.session_canvas.pack(fill="x", padx=20, pady=16)
        self.after(50, self._draw_sessions_chart)

        ctk.CTkLabel(self, text="PROBLEMS SOLVED - LAST 7 DAYS",
                     font=ctk.CTkFont(FONT_MONO, 11, "bold"), text_color=TEXT_DIM).pack(anchor="w", padx=PX, pady=(4, 6))
        cf2 = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12)
        cf2.pack(fill="x", padx=PX, pady=(0, 16))
        self.problem_canvas = tk.Canvas(cf2, bg=CARD_BG, highlightthickness=0, height=140)
        self.problem_canvas.pack(fill="x", padx=20, pady=16)
        self.after(60, self._draw_problems_chart)

        ctk.CTkButton(self, text="CLOSE", font=ctk.CTkFont(FONT_MONO, 14, "bold"),
                      fg_color="#1a1a2e", hover_color="#252545", text_color=TEXT_BRIGHT,
                      height=44, corner_radius=10, command=self.destroy).pack(fill="x", padx=PX, pady=(0, 24))

    def _get_week_data(self, key: str):
        history = self.stats.get("daily_history", {})
        today = date.today()
        labels, values = [], []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            labels.append(d.strftime("%a"))
            values.append(history.get(str(d), {}).get(key, 0))
        return labels, values

    def _draw_chart(self, canvas, labels, values, color, height=130):
        canvas.update_idletasks()
        w = canvas.winfo_width() or 620
        n = len(labels)
        slot_w = w // n
        bar_w = max(slot_w - 18, 12)
        max_val = max(values) if any(v > 0 for v in values) else 1
        bar_max_h = height - 30
        canvas.delete("all")
        canvas.create_line(0, height - 20, w, height - 20, fill="#1a1a2e", width=1)
        for i, (label, val) in enumerate(zip(labels, values)):
            cx = i * slot_w + slot_w // 2
            bar_h = int((val / max_val) * bar_max_h) if max_val else 0
            y_bot = height - 20
            y_top = y_bot - bar_h
            if val > 0:
                canvas.create_rectangle(cx - bar_w//2, y_top, cx + bar_w//2, y_bot,
                                        fill=color + "44", outline="")
                canvas.create_rectangle(cx - bar_w//2, y_top, cx + bar_w//2, y_top + 3,
                                        fill=color, outline="")
                canvas.create_text(cx, y_top - 10, text=str(val), fill=color,
                                   font=(FONT_MONO, 11, "bold"))
            canvas.create_text(cx, height - 8, text=label, fill=TEXT_DIM, font=(FONT_MONO, 11))

    def _draw_sessions_chart(self):
        labels, values = self._get_week_data("sessions")
        self._draw_chart(self.session_canvas, labels, values, ACCENT, height=130)

    def _draw_problems_chart(self):
        labels, values = self._get_week_data("problems")
        self._draw_chart(self.problem_canvas, labels, values, ACCENT_BLUE, height=110)

    def _center(self):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{(sw - w) // 2}+{(sh - h) // 2}")
