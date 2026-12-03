"""Scan the fitted TRIG-FIX outlines for internal (concave) corners: arcs whose centre lies outside the part and
tangent breaks that turn inward. Run: python docs/trigger_mfg/corners_scan.py [part]"""
import json, math, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
J = json.loads((ROOT / "docs/cad/CAD-D/trigfix_lines_arcs.json").read_text())

def tang(seg, at_end):
    p0, p1 = np.array(seg["start_B"]), np.array(seg["end_B"])
    if seg["type"] == "line":
        d = p1 - p0
    else:
        c = np.array(seg["centre_B"]); p = p1 if at_end else p0
        r = p - c; d = np.array([-r[1], r[0]]) if seg["ccw"] else np.array([r[1], -r[0]])
    return d / np.hypot(*d)

def scan(part):
    segs = J["parts"][part]["segments"]
    P = np.array([s["start_B"] for s in segs])
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    orient = 1 if area > 0 else -1   # +1: CCW (material on the left)
    out = []
    for i, s in enumerate(segs):
        if s["type"] == "arc":
            turn = 1 if s["ccw"] else -1
            if turn != orient:
                out.append((i + 1, "arc", s["R"], s["start_B"], s["end_B"], s["centre_B"], s["sweep_deg"]))
        t_out = tang(s, True); t_in = tang(segs[(i + 1) % len(segs)], False)
        cr = t_out[0] * t_in[1] - t_out[1] * t_in[0]
        ang = math.degrees(math.atan2(cr, t_out @ t_in))
        if abs(ang) > 3 and (1 if ang > 0 else -1) != orient:
            out.append((f"{i + 1}/{(i + 1) % len(segs) + 1}", "vertex", 0.0, s["end_B"], None, None, round(ang, 1)))
    return orient, out

if __name__ == "__main__":
    for part in (sys.argv[1:] or ["nut", "sear", "trigger"]):
        o, rows = scan(part)
        print(f"## {part} orient {o}")
        for r in rows:
            print(r)
