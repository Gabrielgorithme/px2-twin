"""Put the Windows process environment back after gmsh.

gmsh.initialize() cuts the process PATH to about 315 characters and adds PYTHONPATH, behind os.environ's back.
CreateProcess searches that cut PATH, so a later subprocess.run(["git", ...]) in the same process fails with
WinError 2 when git's folder was in the part cut off (merge suites of 12-23 and 12-24). os.environ itself is
untouched: it is the reference to restore from. Nothing to do on other systems.
"""

from __future__ import annotations

import os

KEYS = ("PATH", "PYTHONPATH", "PYTHONHOME")


def restore() -> list[str]:
    """Set every key of KEYS that differs from os.environ back to it; returns the keys that had been changed."""
    if os.name != "nt":
        return []
    import ctypes

    k32 = ctypes.windll.kernel32
    buf = ctypes.create_unicode_buffer(32768)
    changed = []
    for k in KEYS:
        now = buf.value if k32.GetEnvironmentVariableW(k, buf, len(buf)) else ""
        want = os.environ.get(k)
        if now != (want or ""):
            k32.SetEnvironmentVariableW(k, want)
            changed.append(k)
    return changed
