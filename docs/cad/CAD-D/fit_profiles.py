"""CAD-D: TRIG-FIX outlines (trigfix_spec.json profiles_rel_B) as lines and arcs in frame B, for Gabriel's sketch.

Greedy segmentation of each closed polygon: from a sharp corner, each segment is grown as far as a line (chord
deviation <= TOL) or a circle (least-squares, |dist - R| <= TOL, R <= R_MAX) still fits; the longer one wins.
Output: docs/cad/CAD-D/trigfix_lines_arcs.json and the markdown tables printed to stdout.
Run: python docs/cad/CAD-D/fit_profiles.py
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SPEC = ROOT / "docs" / "trigger_fix" / "trigfix_spec.json"
OUT = Path(__file__).with_name("trigfix_lines_arcs.json")
TOL = 0.005      # mm, the spec polygons are simplified at 0.002
R_MAX = 150.0


def _line_ok(P):
    a, b = P[0], P[-1]
    d = b - a
    L = np.hypot(*d)
    if L < 1e-9:
        return False
    n = np.array([-d[1], d[0]]) / L
    return np.max(np.abs((P - a) @ n)) <= TOL


def _circle(P):
    A = np.c_[2 * P, np.ones(len(P))]
    b = (P ** 2).sum(1)
    sol, *_ = np.linalg.lstsq(A, b, rcond=None)
    c = sol[:2]
    R = math.sqrt(max(sol[2] + c @ c, 0.0))
    return c, R


def _arc_ok(P):
    if len(P) < 4:
        return None
    c, R = _circle(P)
    if R > R_MAX or R < 0.05:
        return None
    if np.max(np.abs(np.hypot(*(P - c).T) - R)) > TOL:
        return None
    return c, R


def _densify(P, step=0.05):
    out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        k = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
        out += [a + (b - a) * t for t in np.arange(k) / k]
    return np.array(out)


def fit(poly):
    P = np.asarray(poly, float)
    # start at the sharpest original corner, then fit on a 0.05 mm resampling so arcs cannot bulge between vertices
    n = len(P)
    # start at the sharpest corner
    ang = []
    for i in range(n):
        u, v = P[i] - P[i - 1], P[(i + 1) % n] - P[i]
        ang.append(abs(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)))
    s = int(np.argmax(ang))
    D = _densify(np.vstack([P[s:], P[:s]]))
    Q = np.vstack([D, D[:1]])
    segs, i, m = [], 0, len(Q) - 1
    while i < m:
        jl = i + 1
        while jl + 1 <= m and _line_ok(Q[i:jl + 2]):
            jl += 1
        ja, arc = i, None
        j = i + 3
        while j <= m:
            r = _arc_ok(Q[i:j + 1])
            if r is None:
                break
            ja, arc = j, r
            j += 1
        if arc is not None and ja > jl:
            c, R = arc
            th = np.unwrap(np.arctan2(Q[i:ja + 1, 1] - c[1], Q[i:ja + 1, 0] - c[0]))
            sweep = float(th[-1] - th[0])
            segs.append({"type": "arc", "start": Q[i], "end": Q[ja], "centre": c, "R": R, "ccw": sweep > 0,
                         "sweep_deg": math.degrees(sweep)})
            i = ja
        else:
            segs.append({"type": "line", "start": Q[i], "end": Q[jl]})
            i = jl
    return segs


def r4(v):
    return [round(float(x), 4) for x in v]


def check(poly, rows):
    """Hausdorff distance and area of the fitted outline against the spec polygon."""
    from shapely.geometry import Polygon
    pts = []
    for g in rows:
        a, b = np.array(g["start_B"]), np.array(g["end_B"])
        if g["type"] == "line":
            pts += [tuple(a + (b - a) * u) for u in np.linspace(0, 1, 20)[:-1]]
        else:
            c = np.array(g["centre_B"])
            t0 = math.atan2(a[1] - c[1], a[0] - c[0])
            sw = math.radians(g["sweep_deg"])
            pts += [tuple(c + g["R"] * np.array([math.cos(u), math.sin(u)])) for u in np.linspace(t0, t0 + sw, 80)[:-1]]
    f, s = Polygon(pts), Polygon([tuple(q) for q in poly])
    return {"hausdorff_mm": round(f.exterior.hausdorff_distance(s.exterior), 4),
            "area_spec_mm2": round(s.area, 3), "area_fit_mm2": round(f.area, 3)}


def main():
    spec = json.loads(SPEC.read_text())
    res = {"source": "docs/trigger_fix/trigfix_spec.json profiles_rel_B + pivots_B (rest pose, frame B, mm)",
           "method": f"greedy line/arc fit, tolerance {TOL} mm, R <= {R_MAX}", "parts": {}}
    for part in ("nut", "sear", "trigger"):
        piv = np.array(spec["pivots_B"][part])
        poly = [piv + np.array(q) for q in spec["profiles_rel_B"][part]]
        segs = fit(poly)
        rows = []
        for k in segs:
            d = {"type": k["type"], "start_B": r4(k["start"]), "end_B": r4(k["end"])}
            if k["type"] == "arc":
                d.update({"centre_B": r4(k["centre"]), "R": round(float(k["R"]), 4), "ccw": k["ccw"],
                          "sweep_deg": round(k["sweep_deg"], 2)})
            rows.append(d)
        res["parts"][part] = {"pivot_B": r4(piv), "n_vertices": len(poly), "n_lines": sum(r["type"] == "line" for r in rows),
                              "n_arcs": sum(r["type"] == "arc" for r in rows), "check": check(poly, rows),
                              "segments": rows}
        print(f"\n### {part}: pivot B{tuple(r4(piv))}, {len(poly)} vertices -> "
              f"{res['parts'][part]['n_lines']} lines + {res['parts'][part]['n_arcs']} arcs; fit check {res['parts'][part]['check']}\n")
        print("| # | type | start B (x, z) | end B (x, z) | centre B | R |\n|---|---|---|---|---|---|")
        for i, r in enumerate(rows, 1):
            print(f"| {i} | {r['type']} | {tuple(r['start_B'])} | {tuple(r['end_B'])} | "
                  f"{tuple(r['centre_B']) if 'centre_B' in r else ''} | {r.get('R', '')} |")
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
