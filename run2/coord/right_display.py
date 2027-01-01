"""Moves a program's windows to the right-hand display (Gabriel 2027-01-01: "agent softwares should be opened on the right display so left OLED
doesn't get persistent interfaces").
    python -I run2/coord/right_display.py SLDWORKS.exe [Fusion360.exe ...]      look: --dry
Only windows of the programs named, only those whose middle is on another display; size kept (made smaller if it doesn't fit), a maximised window is
maximised again there. Nothing is activated or brought to the front. Does nothing with one display."""
import ctypes
import os
import sys
from ctypes import wintypes as W

u, k = ctypes.windll.user32, ctypes.windll.kernel32
u.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
k.OpenProcess.restype = W.HANDLE
PROC = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
MON = ctypes.WINFUNCTYPE(W.BOOL, W.HMONITOR, W.HDC, ctypes.POINTER(W.RECT), W.LPARAM)
MAXIMISE_QUIET, RESTORE_QUIET = 3, 4                         # SW_MAXIMIZE, SW_SHOWNOACTIVATE
NO_Z_NO_ACTIVATE = 0x0004 | 0x0010


class Info(ctypes.Structure):
    _fields_ = [("cbSize", W.DWORD), ("rcMonitor", W.RECT), ("rcWork", W.RECT), ("dwFlags", W.DWORD)]


def displays():
    """work areas (left, top, right, bottom), left to right"""
    out = []

    def one(h, _dc, _r, _l):
        i = Info(cbSize=ctypes.sizeof(Info))
        u.GetMonitorInfoW(h, ctypes.byref(i))
        out.append(tuple(getattr(i.rcWork, a) for a in ("left", "top", "right", "bottom")))
        return True
    u.EnumDisplayMonitors(None, None, MON(one), 0)
    return sorted(out)


def target(rect, work):
    """where a window goes on the work area `work`: (x, y, w, h), or None if its middle is there already"""
    x0, y0, x1, y1 = rect
    l, t, r, b = work
    if l <= (x0 + x1) / 2 < r and t <= (y0 + y1) / 2 < b:
        return None
    w, h = min(x1 - x0, r - l), min(y1 - y0, b - t)
    return l + (r - l - w) // 2, t + (b - t - h) // 2, w, h


def exe_of(hwnd):
    pid = W.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    p = k.OpenProcess(0x1000, False, pid.value)                # query limited information
    if not p:
        return ""
    try:
        b, n = ctypes.create_unicode_buffer(1024), W.DWORD(1024)
        return os.path.basename(b.value).lower() if k.QueryFullProcessImageNameW(W.HANDLE(p), 0, b, ctypes.byref(n)) else ""
    finally:
        k.CloseHandle(W.HANDLE(p))


def move(names, dry=False):
    """-> lines: what was moved"""
    u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    areas = displays()
    if len(areas) < 2:
        return []
    names, right, done = {n.lower() for n in names}, areas[-1], []

    def one(h, _l):
        r = W.RECT()
        if not u.IsWindowVisible(h) or u.IsIconic(h) or exe_of(h) not in names:
            return True
        u.GetWindowRect(h, ctypes.byref(r))
        if r.right - r.left < 50 or r.bottom - r.top < 50:
            return True
        to = target((r.left, r.top, r.right, r.bottom), right)
        if to:
            t = ctypes.create_unicode_buffer(200)
            u.GetWindowTextW(h, t, 200)
            done.append(f"{t.value or '(no title)'}: ({r.left}, {r.top}) -> ({to[0]}, {to[1]})")
            if not dry:
                big = u.IsZoomed(h)
                if big:
                    u.ShowWindowAsync(h, RESTORE_QUIET)
                u.SetWindowPos(h, None, *to, NO_Z_NO_ACTIVATE | (0x4000 if not big else 0))      # async for a busy program
                if big:
                    u.ShowWindowAsync(h, MAXIMISE_QUIET)
        return True
    u.EnumWindows(PROC(one), 0)
    return done


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--dry"]
    if not a:
        sys.exit(__doc__)
    for line in move(a, "--dry" in sys.argv) or ["nothing to move"]:
        print(line)
