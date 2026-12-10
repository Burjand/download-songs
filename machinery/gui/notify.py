"""
notify.py - getting your attention when a long task ends while you are in
another window: the taskbar button flashes (until you come back to the app)
and Windows plays its usual sound.

Only after tasks longer than LONG_TASK seconds, and only if the window is
not in front: while you are watching it, the status line is enough.
"""

import os

LONG_TASK = 30  # seconds


def _hwnd(root) -> int:
    """The window's Windows handle (of its outer frame, the one on the taskbar)."""
    return int(root.wm_frame(), 16)


def is_in_front(root) -> bool:
    """True if the app's window is the one you are using right now."""
    if root.state() == "iconic":  # minimized
        return False
    if os.name == "nt":
        import ctypes
        return ctypes.windll.user32.GetForegroundWindow() == _hwnd(root)
    return root.focus_displayof() is not None


def get_attention(root, ok: bool) -> None:
    """Flash the taskbar button and play the "done" (or "problem") sound."""
    if os.name != "nt":
        root.bell()
        return
    import ctypes
    import winsound
    from ctypes import wintypes

    class FLASHWINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("hwnd", wintypes.HWND), ("dwFlags", wintypes.DWORD),
                    ("uCount", wintypes.UINT), ("dwTimeout", wintypes.DWORD)]

    FLASHW_ALL, FLASHW_TIMERNOFG = 0x3, 0xC  # caption and taskbar, until the window is in front
    info = FLASHWINFO(ctypes.sizeof(FLASHWINFO), _hwnd(root), FLASHW_ALL | FLASHW_TIMERNOFG, 0, 0)
    ctypes.windll.user32.FlashWindowEx(ctypes.byref(info))
    winsound.MessageBeep(winsound.MB_ICONASTERISK if ok else winsound.MB_ICONEXCLAMATION)
