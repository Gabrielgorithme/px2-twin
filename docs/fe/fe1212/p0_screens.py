"""Pass-0 screens, one after the other under one lock (fine_lock_run). Trials from argv (session 13: trial12);
default: session 12's trials 11 then 10."""
import os, subprocess, sys
PY = sys.executable
for t in (sys.argv[1:] or ["trial11", "trial10"]):
    env = dict(os.environ, PX2_CAM_PASSES="0", PX2_CAM_STEP=f"docs/fe/inputs/LeftCam_2026-12-12_{t}.step",
               PX2_CAM_TRIAL="3.214034,15.996704,4.5,0.6,0.5", PX2_CAM_OUT=f"cam1212_{t}.json")
    print("start", t, flush=True)
    rc = subprocess.call([PY, "docs/fe/fe1212/run_cam1212.py", "E35"], env=env)
    print("done", t, rc, flush=True)
    if rc: sys.exit(rc)
