"""HANDLE-MILL-PLAN: HANDLE-MILL-REST's key check (rest/keyreach.py) again with the long links' set-screw holes at another angle -> keyreach.json. Handle down is the first angle; geometry only, simulated.
The screws as in screws.json: long links M2.5x3 at the bow end, M2.5x5 with M2.5x3 on top at the handle end (8 mm, was 10); short link as HANDLE-MILL-REST. Hex key 1.3 for the M2.5, arms 42 and 13 (assumed), 1.5 for the M3. "room_over_screw": the nearest neighbour above the screw's own 3.0 circle, along its axis from where it ends (null: nothing within 90), at every pose of the scene. Run: python keys.py 36"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REST = HERE.parent / "rest"
deg = sys.argv[1]
OVER = '''out = {}


def over(tri, c, a, v, w, mouth):
    """rays round the screw's edge and inside it, from 0.5 under its end"""
    o = np.array([c + a * (mouth - 0.5) + (v * math.cos(g) + w * math.sin(g)) * r for r in (0.0, 0.8, 1.5) for g in np.linspace(0, 2 * math.pi, 24, endpoint=False)])
    b = cast(tri, o, np.tile(a, (len(o), 1)), 90.0)[1].min()
    return None if not np.isfinite(b) else round(float(b) - 0.5, 2)
'''
src = (REST / "keyreach.py").read_text(encoding="utf-8")
for a, b, n in (("X.tl + 30)", f"X.tl + {deg})", 4), ("else 30)", f"else {deg})", 1), ("11.9, 10.0,", "11.9, 8.0,", 2), ('10.0: "two M3x5"', '8.0: "M2.5x5 and M2.5x3"', 1), ('3.0: "one M3x3"', '3.0: "one M2.5x3" if "long" in job else "one M3x3"', 1),                 ('for i in (0, 4, 8, 13):', 'for i in range(len(POSES)):', 1), ('row = {"axis_free"', 'row = {"room_over_screw": over(T_[~mine], c, a, v, w, mouth), "axis_free"', 1),
                ('out = {}\n', OVER, 1), ('("short_arm_in", SHORT, LONG), ("long_arm_in", LONG, SHORT)', '("short_arm_in", *((13.0, 42.0) if "long" in job else (SHORT, LONG))), ("long_arm_in", *((42.0, 13.0) if "long" in job else (LONG, SHORT)))', 1),
                ('(HERE / "keyreach.json").write_text(', 'PLAN.write_text(', 1), ('NEW_BOW = "C:/PX2work/wt2/w5/scratch', f'NEW_BOW = "{HERE.parents[4].as_posix()}/scratch', 1)):
    assert src.count(a) == n, (a, src.count(a))
    src = src.replace(a, b)
exec(compile(src, str(REST / "keyreach.py"), "exec"), {"__file__": str(REST / "keyreach.py"), "__name__": "__main__", "PLAN": HERE / "keyreach.json"})
