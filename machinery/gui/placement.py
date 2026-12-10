"""
placement.py - the window opens where you left it, with the same size.

Saved in the settings when the app closes ("window_geometry", e.g.
"820x700+100+50" = width x height + left + top, and "window_maximized").
A saved place is only used if the window would still be reachable: after
unplugging a second monitor, the window could otherwise open off-screen.
"""

import os
import re

_GEOMETRY = re.compile(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)")
REACHABLE = 100  # px of the title bar that must be on screen to drag the window back


def parse(geometry: str) -> tuple[int, int, int, int] | None:
    """(width, height, left, top), or None if it isn't a geometry string."""
    match = _GEOMETRY.fullmatch(geometry or "")
    return tuple(int(v) for v in match.groups()) if match else None


def screen_area(root) -> tuple[int, int, int, int]:
    """(left, top, width, height) of all monitors together."""
    if os.name == "nt":
        import ctypes
        metric = ctypes.windll.user32.GetSystemMetrics
        return metric(76), metric(77), metric(78), metric(79)  # the "virtual screen"
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()


def fits(geometry: str, area: tuple[int, int, int, int]) -> bool:
    """Would a window at this geometry have its title bar on screen?"""
    place = parse(geometry)
    if place is None:
        return False
    width, _, left, top = place          # the height doesn't matter: only the title bar must show
    a_left, a_top, a_width, a_height = area
    visible = min(left + width, a_left + a_width) - max(left, a_left)
    return visible >= min(REACHABLE, width) and a_top <= top <= a_top + a_height - 40


def restore(root, settings: dict) -> None:
    """Put the window where it was last time (if that is still on screen)."""
    geometry = settings["window_geometry"]
    if geometry and fits(geometry, screen_area(root)):
        root.geometry(geometry)
    if settings["window_maximized"]:
        try:
            root.state("zoomed")                 # Windows
        except Exception:
            root.attributes("-zoomed", True)     # Linux


def current(root, settings: dict) -> dict:
    """The settings to save for the window as it is now. When maximized, the
    normal size from before is kept, so un-maximizing next time restores it."""
    try:
        maximized = root.state() == "zoomed" or bool(root.attributes("-zoomed"))
    except Exception:
        maximized = False
    root.update_idletasks()
    geometry = settings["window_geometry"] if maximized else root.geometry()
    return {"window_geometry": geometry, "window_maximized": maximized}
