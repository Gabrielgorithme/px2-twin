"""DRY-FIX continuation 2 (Gabriel 12-13 10:15: no stops; cam and Tensioner rework only).

Cam spots at the four unstopped judging corners (knob b / C, limb E 35 / 40, string EA 222.5 / 270.2 kN), read by
superposition of the two p1 solves (dry_fix_superpose.py), and the stress factor each spot needs for no yield
(vm / 503). Loads: dry_loads.json 'dry solved' / 'stop' (simulated).

    python docs/dryfire/dry_fix_unstopped.py   -> docs/dryfire/dry_fix_unstopped.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from docs.dryfire import dry_fix_superpose as S  # noqa: E402

L = json.loads((HERE / "dry_loads.json").read_text(encoding="utf-8"))["cases"]
S.CASES = []
for case in ("b E35", "b E40", "C E35", "C E40"):
    for ea in ("222.5", "270.2"):
        st = L[case]["runs"][ea]["dry solved"]["stop"]
        S.CASES.append((f"dry {case} EA {ea}", st["Tp"], st["Ts"]))

if __name__ == "__main__":
    res = S.main("6d73cfe274a7bebe", "247358bfc05c288b")
    for lab, c in res["cases"].items():
        c["need_factor"] = {k: round(r["vm_MPa"] / 503.0, 3) for k, r in c["spots"].items()}
    (HERE / "dry_fix_unstopped.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
