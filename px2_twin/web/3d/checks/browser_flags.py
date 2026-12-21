"""One place for the WebGL backend flags of the headless browser tests (audit P-E, 2026-12-21).

Every browser test used to pass ``--use-angle=swiftshader``: WebGL rendered on the CPU while the PC's GPU sat idle.
During a live SolidWorks task one such browser took 72 % of all 12 threads (audit area 9, finding 1). This helper
picks the backend from one environment variable:

    PX2_WEBGL=auto         (default) d3d11 on the GPU when Windows lists a real display adapter, else SwiftShader
    PX2_WEBGL=d3d11        the GPU, always
    PX2_WEBGL=swiftshader  the CPU rasteriser, always (the old behaviour)

Only the files that call ``gpu_flags()`` follow it. The pilot files are test_viewer3d, test_perf and test_toy_perf;
every other browser test keeps its own SwiftShader flags until stage 2 has shown its results identical on d3d11
(the twin's look is locked, and the pages pick lite detail and no shadows on a software renderer:
polish.js isSoftwareRenderer, so a backend change can change what a test exercises). The stage-2 comparison is
in tests/TEST_SETS.md.
"""

from __future__ import annotations

import os
import sys

SWIFTSHADER = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
D3D11 = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]  # as ws_stills.py / ws_record.py / va_shots.py
# Windows adapters that are not a GPU: with only these, d3d11 would be WARP or fail, so SwiftShader is the fallback
_NOT_A_GPU = ("microsoft basic display", "microsoft basic render", "microsoft remote display", "microsoft hyper-v video",
              "citrix", "vmware svga", "virtualbox")

_cached: bool | None = None


def has_gpu() -> bool:
    """True when Windows lists at least one display adapter that is a real GPU (EnumDisplayDevicesW, no subprocess)."""
    global _cached
    if _cached is not None:
        return _cached
    found = False
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes

            class DISPLAY_DEVICEW(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("DeviceName", wintypes.WCHAR * 32),
                            ("DeviceString", wintypes.WCHAR * 128), ("StateFlags", wintypes.DWORD),
                            ("DeviceID", wintypes.WCHAR * 128), ("DeviceKey", wintypes.WCHAR * 128)]

            enum = ctypes.windll.user32.EnumDisplayDevicesW
            i = 0
            while i < 32:
                dd = DISPLAY_DEVICEW()
                dd.cb = ctypes.sizeof(dd)
                if not enum(None, i, ctypes.byref(dd), 0):
                    break
                name = dd.DeviceString.strip().lower()
                if name and not name.startswith(_NOT_A_GPU):
                    found = True
                    break
                i += 1
        except (OSError, AttributeError, ValueError):
            found = False
    _cached = found
    return found


def backend() -> str:
    """'d3d11' or 'swiftshader', from PX2_WEBGL (auto: d3d11 only when a GPU is there)."""
    want = (os.environ.get("PX2_WEBGL") or "auto").strip().lower()
    if want in ("swiftshader", "d3d11"):
        return want
    return "d3d11" if has_gpu() else "swiftshader"


def gpu_flags(*extra: str) -> list[str]:
    """The backend's flags plus ``extra`` (e.g. "--no-proxy-server"), and --no-sandbox when PX2_BROWSER_NO_SANDBOX=1."""
    flags = list(D3D11 if backend() == "d3d11" else SWIFTSHADER) + list(extra)
    if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1" and "--no-sandbox" not in flags:
        flags.append("--no-sandbox")
    return flags
