import tkinter as tk
import customtkinter as ctk

BG = "#0d0d1a"
ACCENT_GREEN = "#00ff88"
ACCENT_YELLOW = "#ffaa00"
ACCENT_RED = "#ff3366"
TEXT = "#e0e0ff"
TEXT_DIM = "#555577"
FONT_MONO = "Consolas"
W, H = 130, 178


class TimerWidget(ctk.CTkToplevel):
    def __init__(self, master, session_mgr):
        super().__init__(master)
        self.session_mgr = session_mgr
        self._setup_window()
        self._build_ui()
        self._position()
        self.update_time(session_mgr.get_remaining(), session_mgr.duration)

    def _setup_window(self):
        self.configure(fg_color=BG)
        self.attributes("-topmost", True)
        self.attributes("-alpha", 0.93)
        self.overrideredirect(True)
        self.resizable(False, False)
        self.geometry(f"{W}x{H}")
        self.bind("<ButtonPress-1>", self._drag_start)
        self.bind("<B1-Motion>", self._drag_move)
        self._dx = self._dy = 0

    def _position(self):
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{W}x{H}+{sw - W - 22}+{sh - H - 62}")

    def _build_ui(self):
        border = ctk.CTkFrame(self, fg_color="#141428", corner_radius=14)
        border.pack(fill="both", expand=True, padx=2, pady=2)
        self.canvas = tk.Canvas(border, width=100, height=100, bg="#141428", highlightthickness=0)
        self.canvas.pack(pady=(10, 0))
        self.time_label = ctk.CTkLabel(border, text="25:00",
                                        font=ctk.CTkFont(FONT_MONO, 24, "bold"), text_color=TEXT)
        self.time_label.pack(pady=(2, 0))
        self.status_label = ctk.CTkLabel(border, text="SESSION ACTIVE",
                                          font=ctk.CTkFont(FONT_MONO, 9), text_color=TEXT_DIM)
        self.status_label.pack(pady=(1, 8))

    def update_time(self, remaining: int, total: int):
        mins, secs = divmod(remaining, 60)
        self.time_label.configure(text=f"{mins:02d}:{secs:02d}")
        fraction = remaining / total if total > 0 else 0
        color = ACCENT_GREEN if fraction > 0.5 else ACCENT_YELLOW if fraction > 0.2 else ACCENT_RED
        self._draw_ring(fraction, color)

    def flash_warning(self):
        self.status_label.configure(text="5 MIN LEFT", text_color=ACCENT_YELLOW)

    def _draw_ring(self, fraction: float, color: str):
        self.canvas.delete("all")
        cx, cy, r, stroke = 50, 50, 38, 9
        self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#1e1e3a", width=stroke)
        if fraction > 0.005:
            self.canvas.create_arc(cx-r, cy-r, cx+r, cy+r,
                                   start=90, extent=-int(360*fraction),
                                   outline=color, width=stroke, style="arc")
        dr = 5
        self.canvas.create_oval(cx-dr, cy-dr, cx+dr, cy+dr, fill=color, outline="")

    def _drag_start(self, e):
        self._dx, self._dy = e.x, e.y

    def _drag_move(self, e):
        self.geometry(f"+{self.winfo_x() + e.x - self._dx}+{self.winfo_y() + e.y - self._dy}")
