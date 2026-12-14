"""FE-1212 trial 4 (run from the repo root: python docs/fe/fe1212/fine_lock_run.py) two-density run under the coordinator's 22:15 rules (lock, commit watch)."""
import os, sys, time, subprocess, datetime, psutil
LOCK = "C:/PX2work/fe_cache/heavy_solve.lock"
PY = "C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe"
def log(*a): print(datetime.datetime.now().strftime("%H:%M:%S"), *a, flush=True)
def free():
    vm = psutil.virtual_memory(); sw = psutil.swap_memory()
    import ctypes
    class MS(ctypes.Structure):
        _fields_=[("l",ctypes.c_ulong),("ml",ctypes.c_ulong),("tp",ctypes.c_ulonglong),("ap",ctypes.c_ulonglong),
                  ("tf",ctypes.c_ulonglong),("af",ctypes.c_ulonglong),("tv",ctypes.c_ulonglong),("av",ctypes.c_ulonglong),("ae",ctypes.c_ulonglong)]
    m=MS(); m.l=ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return vm.available/2**30, m.af/2**30   # RAM avail, commit avail (page file)
def browser():
    for p in psutil.process_iter(["name","cmdline"]):
        try:
            if (p.info["name"] or "").lower().startswith("msedge") and any(k in " ".join(p.info["cmdline"] or []) for k in ("px2perf","px2fe","px2limbroot")):
                return True
        except Exception: pass
    return False
NEED=float(os.environ.get("PX2_LOCK_COMMIT_GB", "8.5"))  # session 11: the submodel (< 4 GB) waits for less
t0=time.time(); ok=0
while True:
    ram, com = free(); br = browser()
    ok = ok+10 if (com>=NEED and ram>=min(4, NEED) and not br and not os.path.exists(LOCK)) else 0
    if int(time.time()-t0) % 60 < 10: log(f"wait ram {ram:.1f} commit {com:.1f} browser {br} held {ok}s")
    if ok >= 20: break
    if time.time()-t0 > 3000: log("TIMEOUT waiting"); sys.exit(3)
    time.sleep(10)
with open(LOCK, "w", newline="\n") as f: f.write(f"FE-1212, pid {os.getpid()}, {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n")
log("lock written")
proc=None; rc=None
try:
    env=dict(os.environ)  # session 8: the caller's PX2_CAM_* win; the defaults are trial 4's
    env.setdefault("PX2_CAM_STEP", "docs/fe/inputs/LeftCam_2026-12-12_trial4.step")
    env.setdefault("PX2_CAM_TRIAL", "3.214034,15.996704,4.5,0.5,0.3")
    env.setdefault("PX2_CAM_OUT", "cam1212_trial4.json")
    cmd = sys.argv[1:] or ["docs/fe/fe1212/run_cam1212.py", "E35"]  # or another script (the submodel runner)
    proc=subprocess.Popen([PY, *cmd], env=env)
    log("runner pid", proc.pid)
    while proc.poll() is None:
        ram, com = free()
        if com < 1.2:
            log(f"LOW COMMIT {com:.2f} GB: stopping own ccx")
            for c in psutil.Process(proc.pid).children(recursive=True):
                if "ccx" in c.name().lower(): log("kill ccx", c.pid); c.kill()
            proc.kill(); rc="killed"; break
        time.sleep(5)
    rc = rc or proc.returncode
finally:
    try:  # session 8: the runner may already be gone (a crash here left the lock behind at 22:44)
        if proc and proc.poll() is None:
            for c in psutil.Process(proc.pid).children(recursive=True): c.kill()
            proc.kill()
    except psutil.Error:
        pass
    try: os.remove(LOCK); log("lock removed")
    except FileNotFoundError: pass
log("runner rc", rc)
