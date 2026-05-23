import json
import os
import threading
import time
from datetime import date, datetime

STATS_FILE = os.path.expanduser("~/.neuroaction_stats.json")


class SessionManager:
    def __init__(self, duration_minutes: int = 25):
        self.duration = duration_minutes * 60
        self._remaining = 0
        self._running = False
        self._thread = None
        self._on_end = None
        self._on_warning = None
        self._on_tick = None
        self._session_correct = 0
        self._session_wrong = 0
        self.stats = self._load_stats()

    def start(self, on_end=None, on_warning=None, on_tick=None):
        self.stop()
        self._on_end = on_end
        self._on_warning = on_warning
        self._on_tick = on_tick
        self._remaining = self.duration
        self._running = True
        self._session_correct = 0
        self._session_wrong = 0
        self._record_session()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def is_active(self) -> bool:
        return self._running

    def get_remaining(self) -> int:
        return self._remaining

    def record_problem_solved(self):
        self.stats["total_problems"] += 1
        self._session_correct = getattr(self, "_session_correct", 0) + 1
        today = str(date.today())
        self._ensure_today(today)
        self.stats["daily_history"][today]["problems"] += 1
        self._save_stats()

    def record_problem_wrong(self):
        self._session_wrong = getattr(self, "_session_wrong", 0) + 1

    def get_adaptive_difficulty(self, current: str) -> tuple:
        correct = getattr(self, "_session_correct", 0)
        wrong = getattr(self, "_session_wrong", 0)
        total = correct + wrong
        if total < 3:
            return current, None
        accuracy = correct / total
        order = ["easy", "medium", "hard"]
        idx = order.index(current) if current in order else 1
        if accuracy >= 0.85 and idx < 2:
            new = order[idx + 1]
            return new, f"{current.upper()} -> {new.upper()}"
        if accuracy < 0.45 and idx > 0:
            new = order[idx - 1]
            return new, f"{current.upper()} -> {new.upper()}"
        return current, None

    def _run(self):
        while self._running and self._remaining > 0:
            time.sleep(1)
            self._remaining -= 1
            if self._on_tick:
                self._on_tick(self._remaining, self.duration)
            if self._remaining == 300 and self._on_warning:
                self._on_warning()
        if self._running:
            self._running = False
            if self._on_end:
                self._on_end()

    def _record_session(self):
        today = str(date.today())
        if self.stats["last_date"] != today:
            self.stats["sessions_today"] = 0
            if self.stats["last_date"]:
                last = datetime.strptime(self.stats["last_date"], "%Y-%m-%d").date()
                diff = (date.today() - last).days
                self.stats["streak"] = self.stats["streak"] + 1 if diff == 1 else 1
            else:
                self.stats["streak"] = 1
            self.stats["last_date"] = today
        self.stats["sessions_today"] += 1
        self.stats["total_sessions"] += 1
        self._ensure_today(today)
        self.stats["daily_history"][today]["sessions"] += 1
        self._save_stats()

    def _ensure_today(self, today: str):
        if "daily_history" not in self.stats:
            self.stats["daily_history"] = {}
        if today not in self.stats["daily_history"]:
            self.stats["daily_history"][today] = {"sessions": 0, "problems": 0}

    def _load_stats(self) -> dict:
        defaults = {
            "total_problems": 0,
            "total_sessions": 0,
            "streak": 0,
            "last_date": None,
            "sessions_today": 0,
            "daily_history": {},
        }
        if os.path.exists(STATS_FILE):
            try:
                with open(STATS_FILE) as f:
                    defaults.update(json.load(f))
            except Exception:
                pass
        return defaults

    def _save_stats(self):
        try:
            with open(STATS_FILE, "w") as f:
                json.dump(self.stats, f)
        except Exception:
            pass
