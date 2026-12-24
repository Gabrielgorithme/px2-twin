"""Runs on Winder inside sw_run_script: BLOCK pairs of opens (A. Slider, PX2; read-only copies), visible or hidden.
MODE, PAIRS, LABEL are put in front by run_block.py. One JSON line per open in opens.jsonl (written before and after
the open, so a crash shows as a start with no end). Two busy processes give the same processor load in both modes."""
import ctypes
import subprocess
import sys
from ctypes import wintypes

JOB = "C:/PX2work/sw_jobs/SW-CRASH-2/"
LOG = JOB + "opens.jsonl"
MIN_COMMIT_GB = 3.5


class PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in (
        "peak_ws", "ws", "q1", "q2", "q3", "q4", "pagefile", "peak_pagefile", "private")]


class MS(ctypes.Structure):
    _fields_ = [("len", wintypes.DWORD), ("load", wintypes.DWORD)] + [(n, ctypes.c_uint64) for n in (
        "phys", "phys_free", "commit", "commit_free", "virt", "virt_free", "ext")]


def usage(pid):
    k, u = ctypes.windll.kernel32, ctypes.windll.user32
    k.OpenProcess.restype = wintypes.HANDLE
    h = wintypes.HANDLE(k.OpenProcess(0x1000 | 0x0400, False, pid))
    m, n, s = PMC(), wintypes.DWORD(), MS()
    m.cb, s.len = ctypes.sizeof(m), ctypes.sizeof(s)
    k.K32GetProcessMemoryInfo(h, ctypes.byref(m), m.cb)
    k.GetProcessHandleCount(h, ctypes.byref(n))
    gdi, usr = u.GetGuiResources(h, 0), u.GetGuiResources(h, 1)
    k.CloseHandle(h)
    k.GlobalMemoryStatusEx(ctypes.byref(s))
    return {"private_mb": round(m.private / 2**20), "handles": n.value, "gdi": gdi, "user": usr,
            "commit_free_gb": round(s.commit_free / 2**30, 2)}


def log(**kw):
    with open(LOG, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(dict(t=time.strftime("%H:%M:%S"), label=LABEL, mode=MODE, **kw)) + "\n")


assert not docs(), "a document is open: not mine, stop"
pid = swApp.GetProcessID()
burn = [subprocess.Popen([sys.executable, "-c", "import time\nt=time.time()\nwhile time.time()-t<2400: pass"],
                         creationflags=0x08000000) for _ in range(2)]
rows = []
try:
    for i in range(PAIRS):
        for name in ("A. Slider", "PX2"):
            u = usage(pid)
            t_wait = time.time()
            while u["commit_free_gb"] < MIN_COMMIT_GB:          # another program's solve: wait for it
                if time.time() - t_wait > 600:
                    raise RuntimeError(f"free commit {u['commit_free_gb']} GB for 10 min: stop the block")
                time.sleep(5)
                u = usage(pid)
            log(i=i, doc=name, step="open", **u)
            t = time.time()
            if MODE == "hidden":
                swApp.DocumentVisible(False, 1)
                swApp.DocumentVisible(False, 2)
            try:
                d, err, warn = swApp.OpenDoc6(JOB + "Assemblies/" + name + ".SLDASM", 2, 3, "", 0, 0)
            finally:
                if MODE == "hidden":
                    swApp.DocumentVisible(True, 1)
                    swApp.DocumentVisible(True, 2)
            t_open = time.time() - t
            ok, vis, n = d is not None, bool(d.Visible), len(docs())
            out = [x.GetPathName() for x in docs() if "SW-CRASH-2" not in x.GetPathName()]
            t = time.time()
            swApp.CloseDoc(d.GetTitle())
            stay = [x.GetTitle() for x in docs()]       # SolidWorks keeps SliderBody_SlotMaster open by itself, in both modes
            for x in docs():
                swApp.CloseDoc(x.GetTitle())
            log(i=i, doc=name, step="done", stayed=stay, ok=ok, err=err, visible=vis, n_docs=n, open_s=round(t_open, 2),
                close_s=round(time.time() - t, 2), left=len(docs()), outside=out)
            rows.append((name, round(t_open, 1)))
finally:
    for b in burn:
        b.kill()
result = {"rows": rows, "usage": usage(pid)}
