"""python run_blocks.py PAIRS N LOG: N visible and N hidden blocks, alternated V H H V..., one Winder call each. A file
scratch/PAUSE holds the next block; three failed blocks in a row stop it."""
import os
import subprocess
import sys
import time

here = os.path.dirname(os.path.abspath(__file__))
pairs, n, log = sys.argv[1], int(sys.argv[2]), sys.argv[3]
pause = os.path.join(os.path.dirname(log), "PAUSE")
order = [m for k in range(n) for m in (("visible", "hidden") if k % 2 == 0 else ("hidden", "visible"))]
fails = 0
for k, mode in enumerate(order):
    while os.path.exists(pause):
        time.sleep(3)
    t = time.time()
    p = subprocess.run([sys.executable, os.path.join(here, "run_block.py"), mode, pairs, f"b{k}"], capture_output=True, text=True)
    fails = fails + 1 if p.returncode else 0
    tail = "" if not p.returncode else " | " + p.stderr[-700:].replace("\n", " ")
    with open(log, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{time.strftime('%H:%M:%S')} b{k} {mode} rc {p.returncode} {time.time() - t:.0f} s{tail}\n")
    if fails >= 3:
        break
    if p.returncode:
        time.sleep(60)
