"""Run one dry_fix_tens.py case under C:/PX2work/fe_cache/heavy_solve.lock (coordinator 12-13 12:40)."""
import os, sys, time, subprocess, datetime
from pathlib import Path
LOCK = Path("C:/PX2work/fe_cache/heavy_solve.lock")
PY = "C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe"
args = sys.argv[1:]
while True:
    try:
        fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        break
    except FileExistsError:
        time.sleep(30)
tag = f"DRY-FIX, pid {os.getpid()}, {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n"
os.write(fd, tag.encode()); os.close(fd)
print("lock taken", tag.strip(), flush=True)
try:
    subprocess.run([PY, "docs/dryfire/dry_fix_tens.py", *args], check=False)
finally:
    if LOCK.exists() and LOCK.read_text().startswith(f"DRY-FIX, pid {os.getpid()},"):
        LOCK.unlink()
        print("lock released", flush=True)
