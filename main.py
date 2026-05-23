import json
import os
import sys
import threading

import customtkinter as ctk
from PIL import Image, ImageDraw

from core.challenge_engine import ChallengeEngine
from core.session_manager import SessionManager
from ui.challenge_screen import ChallengeScreen
from ui.timer_widget import TimerWidget
from ui.settings_screen import SettingsScreen
from ui.dashboard_screen import DashboardScreen
from ui.onboarding_screen import OnboardingScreen

try:
    import pystray
    _TRAY = True
except ImportError:
    _TRAY = False

SETTINGS_FILE = os.path.expanduser("~/.neuroaction_settings.json")


def _make_tray_image(color="#00ff88"):
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([3, 3, 61, 61], fill="#0d0d1a", outline=color, width=5)
    draw.line([(18, 48), (18, 16)], fill=color, width=4)
    draw.line([(18, 16), (46, 48)], fill=color, width=4)
    draw.line([(46, 48), (46, 16)], fill=color, width=4)
    return img


class NeuroActionApp:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
        self.root = ctk.CTk()
        self.root.withdraw()
        self.root.title("NeuroAction")

        self.engine = ChallengeEngine()
        self.session_mgr = SessionManager(duration_minutes=25)
        self.settings = self._load_settings()
        self.challenge_screen = None
        self.timer_widget = None
        self.tray_icon = None

        if _TRAY:
            self._setup_tray()

        self.root.after(120, self._show_onboarding)

    def _load_settings(self):
        defaults = {"difficulty": "medium", "count": 3, "sound": True}
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE) as f:
                    defaults.update(json.load(f))
            except Exception:
                pass
        return defaults

    def _setup_tray(self):
        menu = pystray.Menu(
            pystray.MenuItem("Start Challenge", lambda *_: self.root.after(0, self._show_challenge)),
            pystray.MenuItem("View Intro",      lambda *_: self.root.after(0, self._show_onboarding)),
            pystray.MenuItem("Dashboard",       lambda *_: self.root.after(0, self._show_dashboard)),
            pystray.MenuItem("Settings",        lambda *_: self.root.after(0, self._show_settings)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit",            lambda *_: self.root.after(0, self._exit)),
        )
        self.tray_icon = pystray.Icon("NeuroAction", _make_tray_image("#ff3366"), "NeuroAction", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def _set_tray_color(self, color):
        if self.tray_icon:
            try:
                self.tray_icon.icon = _make_tray_image(color)
            except Exception:
                pass

    def _show_onboarding(self):
        OnboardingScreen(self.root, on_complete=self._on_onboarding_complete)

    def _on_onboarding_complete(self, new_settings):
        self.settings.update(new_settings)
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(self.settings, f)
        except Exception:
            pass
        self._show_challenge()

    def _show_challenge(self):
        if self.challenge_screen and self.challenge_screen.winfo_exists():
            self.challenge_screen.lift()
            return
        new_diff, adapt_msg = self.session_mgr.get_adaptive_difficulty(self.settings.get("difficulty", "medium"))
        if new_diff != self.settings.get("difficulty"):
            self.settings["difficulty"] = new_diff
            try:
                with open(SETTINGS_FILE, "w") as f:
                    json.dump(self.settings, f)
            except Exception:
                pass
        self.challenge_screen = ChallengeScreen(
            self.root, engine=self.engine, session_mgr=self.session_mgr,
            settings=self.settings, on_complete=self._on_challenge_complete, adapt_msg=adapt_msg,
        )

    def _on_challenge_complete(self):
        if self.challenge_screen:
            cs = self.challenge_screen
            self.challenge_screen = None
            self.root.after(200, lambda: cs.destroy() if cs.winfo_exists() else None)

        def _start():
            self.session_mgr.start(
                on_end=lambda: self.root.after(0, self._on_session_end),
                on_warning=lambda: self.root.after(0, self._on_session_warning),
                on_tick=lambda rem, tot: self.root.after(0, lambda: self._on_tick(rem, tot)),
            )
            self._set_tray_color("#00ff88")
            self.timer_widget = TimerWidget(self.root, self.session_mgr)
        self.root.after(1800, _start)

    def _on_tick(self, remaining, total):
        if self.timer_widget and self.timer_widget.winfo_exists():
            self.timer_widget.update_time(remaining, total)

    def _on_session_warning(self):
        if self.timer_widget and self.timer_widget.winfo_exists():
            self.timer_widget.flash_warning()

    def _on_session_end(self):
        if self.timer_widget and self.timer_widget.winfo_exists():
            self.timer_widget.destroy()
        self.timer_widget = None
        self._set_tray_color("#ff3366")
        self._show_challenge()

    def _show_dashboard(self):
        DashboardScreen(self.root, self.session_mgr.stats)

    def _show_settings(self):
        SettingsScreen(self.root, self.settings, self.session_mgr.stats)

    def _exit(self):
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        self.session_mgr.stop()
        self.root.destroy()
        sys.exit(0)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = NeuroActionApp()
    app.run()
