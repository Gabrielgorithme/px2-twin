"""Reviewer: Gate 3 Monte Carlo with the reviewer's tolerance bands (D12 challenge). Same driver and checks, only the
bands differ. Runs through the Windows wrapper (spawn instead of fork).

Reviewer bands vs D12:
  milled 7075 outline     +-0.05   (D12 +-0.02)  Genmitsu 3030 + 2 mm end mill in 7075: deflection + backlash
  pivot hole in the part  +-0.04   (D12 +-0.02)  hole position on a hobby gantry before reaming
  pivot hole in the plate +-0.04   (D12 +-0.02)  same, plates
  dowel seat              +-0.03   (D12 +-0.02)
  insert face             +-0.08   (unchanged)   engraved + filed +-0.05, bond line +-0.03
  edge break              0.05-0.20 (unchanged); pin clearance 0..0.008 radial (unchanged, H7/h6)

    python docs/trigger_v2/viz/review/gate3_wide.py mc 300 778 audit_out/review_runs/wide.jsonl 0.05,0.15,0.30
"""
import os
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
os.environ.setdefault("GATE3_RUNS_DIR", str(ROOT / "audit_out" / "review_runs" / "wide"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate3_win  # noqa: E402,F401  (spawn patch)
G3 = gate3_win.G3
G3.OFFSET, G3.PIV_PART, G3.PIV_PLATE, G3.DOWEL = 0.05, 0.04, 0.04, 0.03

if __name__ == "__main__":
    import multiprocessing as mp
    mp.freeze_support()
    if sys.argv[1] == "mc":
        G3.mc(*sys.argv[2:6])
    elif sys.argv[1] == "r14":
        G3.r14(*sys.argv[2:])
