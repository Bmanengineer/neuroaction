import random
import threading
import tkinter as tk
import customtkinter as ctk

try:
    import winsound
    _SOUND = True
except ImportError:
    _SOUND = False

BG = "#0a0a0f"
CARD_BG = "#0d1117"
ACCENT = "#00ff88"
ACCENT_BLUE = "#00aaff"
ACCENT_YELLOW = "#ffaa00"
DANGER = "#ff3366"
TEXT_DIM = "#555577"
TEXT_BRIGHT = "#e0e0ff"
FONT_MONO = "Consolas"

DIFF_COLORS = {"easy": ACCENT_BLUE, "medium": ACCENT, "hard": DANGER}
RAIN_TRAIL = ["#00ff88", "#00cc6a", "#009944", "#006633", "#004422", "#002211", "#001108"]
RAIN_CHARS = "01アイウエオカキクケサシスタチツナニヌハヒフマミムヤユラリルワン"


class ChallengeScreen(ctk.CTkToplevel):
    def __init__(self, master, engine, session_mgr, settings, on_complete, adapt_msg=None):
        super().__init__(master)
        self.engine = engine
        self.session_mgr = session_mgr
        self.settings = settings
        self.on_complete = on_complete
        self._adapt_msg = adapt_msg

        self._problems: list = []
        self._current_idx: int = 0
        self._wrong_count: int = 0
        self._rain_running: bool = False
        self._rain_cols: list = []
        self._submit_enabled: bool = False

        self._setup_window()
        self._build_rain_canvas()
        self._build_ui()
        self._load_problems()
        self._start_glitch()
        self.after(80, self._focus)

    def _setup_window(self):
        self.configure(fg_color=BG)
        self.attributes("-fullscreen", True)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", lambda: None)
        self.bind("<Escape>", lambda e: "break")
        self.bind("<Alt-F4>", lambda e: "break")
        self.bind("<Return>", lambda e: self._handle_return())

    def _handle_return(self):
        if self._submit_enabled:
            self._submit()

    def _focus(self):
        self.lift()
        self.focus_force()
        if hasattr(self, "answer_entry"):
            self.answer_entry.focus_set()

    def destroy(self):
        self._rain_running = False
        super().destroy()

    def _build_rain_canvas(self):
        self.bg_canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.after(200, self._init_rain)

    def _init_rain(self):
        if not self.winfo_exists():
            return
        w = self.winfo_screenwidth()
        h = self.winfo_screenheight()
        col_w = 24
        n_cols = w // col_w
        self._rain_cols = [
            {"x": i * col_w + 12, "y": random.randint(-h, 0), "speed": random.uniform(10, 28)}
            for i in range(n_cols)
        ]
        self._rain_running = True
        self._animate_rain()

    def _animate_rain(self):
        if not self._rain_running or not self.winfo_exists():
            return
        try:
            self.bg_canvas.delete("rain")
        except Exception:
            return
        h = self.winfo_screenheight()
        for col in self._rain_cols:
            head_y = int(col["y"])
            for j in range(8):
                cy = head_y - j * 18
                if 0 < cy < h:
                    color = RAIN_TRAIL[min(j, len(RAIN_TRAIL) - 1)]
                    self.bg_canvas.create_text(
                        col["x"], cy, text=random.choice(RAIN_CHARS),
                        fill=color, font=(FONT_MONO, 12), tags="rain",
                    )
            col["y"] += col["speed"] * 0.55
            if col["y"] - 8 * 18 > h:
                col["y"] = random.randint(-300, -40)
                col["speed"] = random.uniform(10, 28)
        self.after(70, self._animate_rain)

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=3)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_top()
        self._build_card()
        self._build_bottom()

    def _build_top(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, sticky="nsew", padx=60, pady=(40, 0))
        ctk.CTkLabel(top, text="NEUROACTION",
                     font=ctk.CTkFont(FONT_MONO, 13, "bold"), text_color=ACCENT).pack(anchor="w")
        self.title_label = ctk.CTkLabel(top, text="COGNITIVE TAX REQUIRED",
                                         font=ctk.CTkFont(FONT_MONO, 44, "bold"), text_color=TEXT_BRIGHT)
        self.title_label.pack(anchor="w", pady=(6, 4))
        ctk.CTkLabel(top, text="Prove your focus. Earn your session.",
                     font=ctk.CTkFont(FONT_MONO, 16), text_color=TEXT_DIM).pack(anchor="w")
        if self._adapt_msg:
            banner = ctk.CTkFrame(top, fg_color="#001a0d", corner_radius=6)
            banner.pack(anchor="w", pady=(12, 0))
            ctk.CTkLabel(banner, text=f"  AUTO-SCALED: {self._adapt_msg}  ",
                         font=ctk.CTkFont(FONT_MONO, 13, "bold"), text_color=ACCENT).pack(padx=4, pady=6)
            self.after(4000, lambda: banner.destroy() if banner.winfo_exists() else None)

    def _build_card(self):
        outer = ctk.CTkFrame(self, fg_color="transparent")
        outer.grid(row=1, column=0, sticky="nsew", padx=160, pady=16)
        outer.grid_rowconfigure(0, weight=1)
        outer.grid_columnconfigure(0, weight=1)
        self.card = ctk.CTkFrame(outer, fg_color=CARD_BG, corner_radius=20,
                                  border_width=1, border_color="#1a1a35")
        self.card.grid(row=0, column=0, sticky="nsew")
        self.card.grid_rowconfigure(0, weight=1)
        self.card.grid_columnconfigure(0, weight=1)
        self._inner = ctk.CTkFrame(self.card, fg_color="transparent")
        self._inner.grid(row=0, column=0, sticky="nsew", padx=70, pady=36)
        self._inner.grid_columnconfigure(0, weight=1)

        hdr = ctk.CTkFrame(self._inner, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        hdr.grid_columnconfigure(1, weight=1)
        self.diff_badge = ctk.CTkLabel(hdr, text="  MEDIUM  ",
                                        font=ctk.CTkFont(FONT_MONO, 11, "bold"),
                                        fg_color=ACCENT, text_color="#0a0a0f", corner_radius=4, width=90)
        self.diff_badge.grid(row=0, column=0, sticky="w")
        self.type_badge = ctk.CTkLabel(hdr, text="  MATH  ",
                                        font=ctk.CTkFont(FONT_MONO, 11, "bold"),
                                        fg_color="#1a1a35", text_color=TEXT_DIM, corner_radius=4, width=80)
        self.type_badge.grid(row=0, column=0, sticky="w", padx=(100, 0))
        self.progress_label = ctk.CTkLabel(hdr, text="Problem 1 of 3",
                                            font=ctk.CTkFont(FONT_MONO, 13), text_color=TEXT_DIM)
        self.progress_label.grid(row=0, column=1, sticky="e")

        self.progress_bar = ctk.CTkProgressBar(self._inner, height=4,
                                                fg_color="#1a1a2e", progress_color=ACCENT)
        self.progress_bar.grid(row=1, column=0, sticky="ew", pady=(0, 36))
        self.progress_bar.set(0)

        self.problem_label = ctk.CTkLabel(self._inner, text="__ + __ = ?",
                                           font=ctk.CTkFont(FONT_MONO, 68, "bold"),
                                           text_color=TEXT_BRIGHT, wraplength=900)
        self.problem_label.grid(row=2, column=0, pady=(0, 6))

        self.hint_label = ctk.CTkLabel(self._inner, text="",
                                        font=ctk.CTkFont(FONT_MONO, 14), text_color=TEXT_DIM)
        self.hint_label.grid(row=3, column=0, pady=(0, 28))

        row4 = ctk.CTkFrame(self._inner, fg_color="transparent")
        row4.grid(row=4, column=0)

        self.answer_entry = tk.Entry(
            row4, font=(FONT_MONO, 22), width=14,
            fg=TEXT_BRIGHT, bg="#10101f", insertbackground=TEXT_BRIGHT,
            relief="flat", highlightthickness=2,
            highlightbackground="#252545", highlightcolor=ACCENT,
            justify="center",
            disabledbackground="#080810", disabledforeground="#333355",
        )
        self.answer_entry.pack(side="left", padx=(0, 14), ipady=15)
        self.answer_entry.bind("<Return>", lambda e: self._submit())

        self.submit_btn = ctk.CTkButton(row4, text="SUBMIT  ->",
                                         font=ctk.CTkFont(FONT_MONO, 16, "bold"),
                                         fg_color=ACCENT, hover_color="#00cc6a",
                                         text_color="#0a0a0f", width=150, height=58,
                                         corner_radius=10, command=self._submit)
        self.submit_btn.pack(side="left")

        self.feedback_label = ctk.CTkLabel(self._inner, text="",
                                            font=ctk.CTkFont(FONT_MONO, 17, "bold"), text_color=ACCENT)
        self.feedback_label.grid(row=5, column=0, pady=(18, 0))

    def _build_bottom(self):
        bot = ctk.CTkFrame(self, fg_color="transparent")
        bot.grid(row=2, column=0, sticky="nsew", padx=60, pady=(0, 28))
        stats = self.session_mgr.stats
        ctk.CTkLabel(bot,
                     text=f"Streak: {stats.get('streak', 0)} days   |   Problems: {stats.get('total_problems', 0)}   |   Today: {stats.get('sessions_today', 0)} sessions",
                     font=ctk.CTkFont(FONT_MONO, 13), text_color=TEXT_DIM).pack(side="left")

    def _load_problems(self):
        diff = self.settings.get("difficulty", "medium")
        count = int(self.settings.get("count", 3))
        self._problems = self.engine.generate_batch(diff, count)
        self._current_idx = 0
        self.diff_badge.configure(text=f"  {diff.upper()}  ",
                                   fg_color=DIFF_COLORS.get(diff, ACCENT))
        self._show_problem()

    def _show_problem(self):
        c = self._problems[self._current_idx]
        ctype = c["type"]
        total = len(self._problems)
        done = self._current_idx
        self.progress_label.configure(text=f"Problem {done + 1} of {total}")
        self.progress_bar.set(done / total)
        self.feedback_label.configure(text="")
        self.answer_entry.configure(highlightbackground="#252545")
        self._wrong_count = 0

        if ctype == "math":
            self.type_badge.configure(text="  MATH  ", text_color=TEXT_DIM)
            self.problem_label.configure(text=c["display"],
                                          font=ctk.CTkFont(FONT_MONO, 68, "bold"), text_color=TEXT_BRIGHT)
            self.hint_label.configure(text="")
            self._set_entry_mode("number")
        elif ctype == "memory":
            self.type_badge.configure(text="  MEMORY  ", text_color=ACCENT_YELLOW)
            self.problem_label.configure(text=c["display"],
                                          font=ctk.CTkFont(FONT_MONO, 54, "bold"), text_color=ACCENT_YELLOW)
            self.hint_label.configure(text="MEMORIZE THIS SEQUENCE", text_color=ACCENT_YELLOW)
            self._set_entry_mode("locked")
            self._start_memory_timer(c)
        elif ctype == "typing":
            self.type_badge.configure(text="  TYPING  ", text_color=ACCENT_BLUE)
            self.problem_label.configure(text=f'"{c["display"]}"',
                                          font=ctk.CTkFont(FONT_MONO, 38, "bold"), text_color=ACCENT_BLUE)
            self.hint_label.configure(text="TYPE THIS PHRASE EXACTLY", text_color=ACCENT_BLUE)
            self._set_entry_mode("text")

    def _set_entry_mode(self, mode: str):
        self.answer_entry.delete(0, "end")
        if mode == "locked":
            self._submit_enabled = False
            self.answer_entry.configure(state="disabled")
            self.submit_btn.configure(state="disabled")
        else:
            self._submit_enabled = True
            self.answer_entry.configure(state="normal", bg="#10101f",
                                         highlightbackground="#252545")
            self.submit_btn.configure(state="normal")
            self.after(80, self.answer_entry.focus_set)

    def _start_memory_timer(self, challenge: dict):
        total_steps = 70
        self.progress_bar.configure(progress_color=ACCENT_YELLOW)

        def tick(step: int):
            if not self.winfo_exists():
                return
            self.progress_bar.set(step / total_steps)
            if step <= 0:
                self.progress_bar.configure(progress_color=ACCENT)
                self._reveal_memory_input(challenge)
            else:
                self.after(50, lambda: tick(step - 1))
        tick(total_steps)

    def _reveal_memory_input(self, challenge: dict):
        if not self.winfo_exists():
            return
        done = self._current_idx
        self.progress_bar.set(done / len(self._problems))
        self.problem_label.configure(text="?  ?  ?  ?  ?", text_color=TEXT_DIM,
                                      font=ctk.CTkFont(FONT_MONO, 54, "bold"))
        self.hint_label.configure(text="Type the sequence (digits only, no spaces)",
                                   text_color=ACCENT_YELLOW)
        self._set_entry_mode("text")

    def _submit(self):
        if not self._submit_enabled:
            return
        c = self._problems[self._current_idx]
        raw = self.answer_entry.get().strip()
        if not raw:
            return
        ctype = c["type"]
        if ctype == "math":
            try:
                correct = int(raw) == int(c["answer"])
            except ValueError:
                self._flash_error("Enter a number!")
                return
        else:
            correct = raw.lower() == str(c["answer"]).lower()
        if correct:
            self._on_correct()
        else:
            self._wrong_count += 1
            self._on_wrong()

    def _on_correct(self):
        self.feedback_label.configure(text="CORRECT", text_color=ACCENT)
        self.answer_entry.configure(highlightbackground=ACCENT)
        self.session_mgr.record_problem_solved()
        _beep(880, 120)
        self._current_idx += 1
        if self._current_idx >= len(self._problems):
            self.progress_bar.set(1.0)
            self.after(450, self._show_success)
        else:
            self.after(520, self._show_problem)

    def _on_wrong(self):
        self.feedback_label.configure(text="INCORRECT - TRY AGAIN", text_color=DANGER)
        self.answer_entry.configure(highlightbackground=DANGER)
        self.answer_entry.delete(0, "end")
        self.session_mgr.record_problem_wrong()
        _beep(200, 220)
        self.after(900, lambda: self.answer_entry.configure(highlightbackground="#252545") if self.winfo_exists() else None)
        if self._wrong_count >= 3:
            c = self._problems[self._current_idx]
            if c["type"] == "math":
                ans = int(c["answer"])
                self.hint_label.configure(text=f"Hint: between {ans - 5} and {ans + 5}")
            elif c["type"] == "memory":
                self.hint_label.configure(text=f"Hint: starts with {c['answer'][0]}")
            else:
                self.hint_label.configure(text=f"Hint: starts with \"{c['answer'][:4]}...\"")

    def _flash_error(self, msg: str = ""):
        self.feedback_label.configure(text=f"  {msg}", text_color=DANGER)
        self.answer_entry.configure(highlightbackground=DANGER)
        self.after(900, lambda: self.answer_entry.configure(highlightbackground="#252545") if self.winfo_exists() else None)

    def _show_success(self):
        for w in self.card.winfo_children():
            w.destroy()
        frame = ctk.CTkFrame(self.card, fg_color="transparent")
        frame.pack(expand=True, fill="both")
        ctk.CTkLabel(frame, text="ACCESS\nGRANTED",
                     font=ctk.CTkFont(FONT_MONO, 80, "bold"),
                     text_color=ACCENT, justify="center").pack(expand=True, pady=(0, 10))
        ctk.CTkLabel(frame, text="25-minute session is now unlocked",
                     font=ctk.CTkFont(FONT_MONO, 20), text_color=TEXT_DIM).pack(pady=(0, 50))
        _beep_unlock()
        self.after(1550, self.on_complete)

    def _start_glitch(self):
        self.after(2000, self._do_glitch)

    def _do_glitch(self):
        if not self.winfo_exists():
            return
        original = "COGNITIVE TAX REQUIRED"
        chars = list(original)
        idx = random.randint(0, len(chars) - 1)
        if chars[idx] != " ":
            chars[idx] = random.choice(["#", "@", "!", "|", "/", "\\"])
            try:
                self.title_label.configure(text="".join(chars))
                self.after(55, lambda: self.title_label.configure(text=original) if self.winfo_exists() else None)
            except Exception:
                return
        self.after(random.randint(1800, 4500), self._do_glitch)


def _beep(freq: int, ms: int):
    if _SOUND:
        threading.Thread(target=lambda: winsound.Beep(freq, ms), daemon=True).start()


def _beep_unlock():
    if _SOUND:
        def _play():
            for f in [523, 659, 784, 1047]:
                winsound.Beep(f, 110)
        threading.Thread(target=_play, daemon=True).start()
