"""
recycle.py - sending files to the Windows Recycle Bin (so they can be restored).

Uses Windows' own SHFileOperationW through ctypes (part of Python), so no
extra package is needed. "Allow undo" is what makes it the Recycle Bin
instead of a permanent delete.
"""

import ctypes
import os
import shutil
from pathlib import Path

from ..processes import run_quiet

_FO_DELETE = 3
_FOF_SILENT = 0x0004           # no progress window
_FOF_NOCONFIRMATION = 0x0010   # the app already asked
_FOF_ALLOWUNDO = 0x0040        # Recycle Bin, not a permanent delete
_FOF_NOERRORUI = 0x0400        # errors come back to us instead of a Windows dialog


def _from_list(paths: list[Path]) -> str:
    """The list format Windows expects: full paths separated by NUL, ending in two NULs."""
    return "".join(str(Path(p).resolve()) + "\0" for p in paths) + "\0"


def to_recycle_bin(paths: list[Path]) -> None:
    """Send the files to the Recycle Bin. Raises OSError if Windows refuses."""
    if not paths:
        return
    if os.name != "nt":
        if shutil.which("gio") is None:
            raise OSError("the Recycle Bin is only available on Windows")
        run_quiet(["gio", "trash", "--", *map(str, paths)])  # the Linux desktop's equivalent
        return
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT),
                    ("pFrom", wintypes.LPCWSTR), ("pTo", wintypes.LPCWSTR),
                    ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", wintypes.LPVOID), ("lpszProgressTitle", wintypes.LPCWSTR)]

    names = ctypes.create_unicode_buffer(_from_list(paths))
    op = SHFILEOPSTRUCTW(hwnd=None, wFunc=_FO_DELETE, pFrom=ctypes.cast(names, wintypes.LPCWSTR),
                         pTo=None, fFlags=_FOF_ALLOWUNDO | _FOF_NOCONFIRMATION | _FOF_SILENT | _FOF_NOERRORUI)
    result = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    if result != 0 or op.fAnyOperationsAborted:
        raise OSError(f"Windows couldn't move the files to the Recycle Bin (code {result})")
