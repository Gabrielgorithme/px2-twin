"""HANDLE-MILL-PLAN: HANDLE-MILL-REST's key check (rest/keyreach.py) again with the long links' set-screw holes at another angle -> keyreach.json. Handle down is the first angle; geometry only, simulated.
The screws in the long links' handle end: M3x5 with M3x3 on top (8 mm, was 10). Run: python keys.py 40"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REST = HERE.parent / "rest"
deg = sys.argv[1]
src = (REST / "keyreach.py").read_text(encoding="utf-8")
for a, b, n in (("X.tl + 30)", f"X.tl + {deg})", 4), ("else 30)", f"else {deg})", 1), ("11.9, 10.0,", "11.9, 8.0,", 2), ('10.0: "two M3x5"', '8.0: "M3x5 and M3x3"', 1),
                ('(HERE / "keyreach.json").write_text(', 'PLAN.write_text(', 1), ('NEW_BOW = "C:/PX2work/wt2/w5/scratch', f'NEW_BOW = "{HERE.parents[4].as_posix()}/scratch', 1)):
    assert src.count(a) == n, (a, src.count(a))
    src = src.replace(a, b)
exec(compile(src, str(REST / "keyreach.py"), "exec"), {"__file__": str(REST / "keyreach.py"), "__name__": "__main__", "PLAN": HERE / "keyreach.json"})
