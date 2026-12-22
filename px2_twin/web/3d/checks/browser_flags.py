"""One place for the WebGL backend flags of the headless browser tests (audit P-E, 2026-12-21).

Every browser test used to pass ``--use-angle=swiftshader``: WebGL rendered on the CPU while the PC's GPU sat idle.
During a live SolidWorks task one such browser took 72 % of all 12 threads (audit area 9, finding 1). This helper
picks the backend from one environment variable:

    PX2_WEBGL=auto         (default) d3d11 on the GPU when Windows lists a real graphics card, else SwiftShader
    PX2_WEBGL=d3d11        the GPU, always
    PX2_WEBGL=swiftshader  the CPU rasteriser, always (the old behaviour)

Only the files that call ``gpu_flags()`` follow it: test_viewer3d, test_perf, test_toy_perf (pilot) and, since 12-22,
the Play files listed in TEST_SETS.md with their comparison. Every other browser test keeps its own SwiftShader flags
until stage 2 has shown its results identical on d3d11 (the twin's look is locked, and the pages pick lite detail and
no shadows on a software renderer: polish.js isSoftwareRenderer, so a backend change can change what a test exercises).
The stage-2 comparison is in TEST_SETS.md at the repo root.
"""

from __future__ import annotations

import os
import sys

SWIFTSHADER = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
D3D11 = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]  # as ws_stills.py / ws_record.py / va_shots.py
# DXGI adapters that are not a GPU, beside those DXGI itself flags as software: d3d11 would be WARP or fail on them
_NOT_A_GPU = ("microsoft basic display", "microsoft basic render", "microsoft remote display", "microsoft hyper-v video",
              "citrix", "vmware svga", "virtualbox")

_cached: bool | None = None


def dxgi_adapters() -> list[tuple[str, bool]]:
    """(name, is_software) of every adapter DXGI lists: the same list Edge's D3D11 backend picks from. It works in every
    Windows session. EnumDisplayDevicesW, used here until 12-22, lists nothing in the session SSH starts programs in, so
    the suite on Winder fell back to SwiftShader although its browser reaches the graphics card."""
    import ctypes
    from ctypes import wintypes

    class GUID(ctypes.Structure):
        _fields_ = [("a", wintypes.DWORD), ("b", wintypes.WORD), ("c", wintypes.WORD), ("d", ctypes.c_ubyte * 8)]

    class DESC1(ctypes.Structure):  # DXGI_ADAPTER_DESC1
        _fields_ = [("Description", wintypes.WCHAR * 128), ("VendorId", wintypes.UINT), ("DeviceId", wintypes.UINT),
                    ("SubSysId", wintypes.UINT), ("Revision", wintypes.UINT), ("DedicatedVideoMemory", ctypes.c_size_t),
                    ("DedicatedSystemMemory", ctypes.c_size_t), ("SharedSystemMemory", ctypes.c_size_t),
                    ("LuidLow", wintypes.DWORD), ("LuidHigh", wintypes.LONG), ("Flags", wintypes.UINT)]

    def method(obj, index, *argtypes):  # one COM call by its place in the interface's table
        table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *argtypes)(table[index])

    iid = GUID(0x770AAE78, 0xF26F, 0x4DBA, (ctypes.c_ubyte * 8)(0xA8, 0x29, 0x25, 0x3C, 0x83, 0xD1, 0xB3, 0x87))  # IDXGIFactory1
    factory, out = ctypes.c_void_p(), []
    if ctypes.WinDLL("dxgi").CreateDXGIFactory1(ctypes.byref(iid), ctypes.byref(factory)) < 0 or not factory:
        return out
    try:
        for i in range(32):
            ad = ctypes.c_void_p()
            if method(factory, 12, wintypes.UINT, ctypes.POINTER(ctypes.c_void_p))(factory, i, ctypes.byref(ad)) != 0:
                break  # EnumAdapters1: DXGI_ERROR_NOT_FOUND after the last one
            try:
                d = DESC1()
                if method(ad, 10, ctypes.POINTER(DESC1))(ad, ctypes.byref(d)) == 0:  # GetDesc1
                    out.append((d.Description.strip(), bool(d.Flags & 2)))  # 2: DXGI_ADAPTER_FLAG_SOFTWARE
            finally:
                method(ad, 2)(ad)  # Release
    finally:
        method(factory, 2)(factory)
    return out


def has_gpu() -> bool:
    """True when DXGI lists at least one adapter that is a real GPU (no subprocess; works over SSH too)."""
    global _cached
    if _cached is None:
        found = False
        if sys.platform == "win32":
            try:
                found = any(name and not soft and not name.lower().startswith(_NOT_A_GPU) for name, soft in dxgi_adapters())
            except (OSError, AttributeError, ValueError):
                found = False
        _cached = found
    return _cached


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
