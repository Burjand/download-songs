"""
theme.py - colours and fonts, following Windows' light/dark setting.

The Windows 11 look comes from the optional sv-ttk package; without it the
window uses Tkinter's plain style and everything still works.
"""

import os

try:
    import sv_ttk  # Windows 11 ("Sun Valley") look
except ImportError:
    sv_ttk = None

MONO_FONT = "Consolas" if os.name == "nt" else "DejaVu Sans Mono"
ACCENT_BUTTON = "Accent.TButton" if sv_ttk else "TButton"   # the blue "main action" button
SWITCH = "Switch.TCheckbutton" if sv_ttk else "TCheckbutton"


def windows_dark_mode() -> bool:
    """True if Windows apps are set to dark mode."""
    if os.name != "nt":
        return False
    try:
        import winreg
        key = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except OSError:
        return False


def apply_theme(dark: bool) -> None:
    if sv_ttk:
        sv_ttk.set_theme("dark" if dark else "light")


class Palette:
    """The colours used for text areas, log lines and the status line."""
    def __init__(self, dark: bool):
        self.dark = dark
        self.bg, self.fg = ("#1c1c1c", "#e6e6e6") if dark else ("#ffffff", "#1c1c1c")
        self.ok, self.warn = ("#6ccb5f", "#ffb900") if dark else ("#0f7b0f", "#b35c00")
        self.dim = "#9a9a9a" if dark else "#707070"   # hints and secondary text
        self.log_colors = {  # one per log level (see core/progress.py)
            "info": self.fg,
            "detail": self.dim,
            "success": self.ok,
            "warning": self.warn,
            "error": "#ff6b6b" if dark else "#c42b1c",
        }
