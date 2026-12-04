"""TENS-OPT follow-up: plan outlines of the Tensioner wing (+Y; -Y is the mirror about y -0.05), frame B, mm.

- today: the CAD wing, section of the export pack mesh at z 15.0 (data/cad_exports/2026-11-30_v1, Tensioner-1),
  slot B(-188.19, 27.68) -> B(-193.00, 26.20) (STR-03 section 8).
- (b) widened (TENS-OPT section 6, T1-T2, the reference for mass): today's outline and today's outline moved with the
  knob to (b), joined (convex hull), inside the joggle band (y >= 17.03, x >= -216.54); slot 5.07 mm from (b) along
  the rear-stop cable line.
- new: the slot path of this follow-up (forward end F, the dial to (c), the 5.0 mm take-up leg), a nose at 7.45 mm
  from the slot centre line (AS-SIZE's 4.40 mm ligament round the R3.05 slot, as today), and the straight edges from
  the nose to the two ends of the joggle (the wing's root on the central block): the convex hull of the nose and
  the root line. Its edges follow the cable force lines into the root (handoff, section 9).

The joggle profile (y, z) for the FE is the CAD section at x -205.

    python docs/tens_opt/wing_geom.py   -> prints areas and masses, writes docs/tens_opt/wing_geom.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
CAD10 = ROOT / "data" / "cad_exports" / "tools" / "cad10"

T = 5.1  # wing thickness, z 12.9-18.0
RHO_6061 = 2.70e-3  # g/mm3 (assumed handbook)
SLOT_R = 3.05
NOSE = 7.45  # knob axis to the wing edge (CAD-10 knobslot: 7.45 at z 15), ligament 4.40
NOSE_PROPOSED = 9.45  # proposed: 6.40 mm of ligament round the slot (handoff section 11)
ROOT_Y = 17.03  # wing inner edge on the joggle, z 15 section
ROOT_X = (-216.54, -195.5)
FILL_Y = 14.5  # proposed solid root: wing bottom face carried inward under the central block to y 14.5, R1.0 edge
# (the edge reaches y 13.7: 1.2 mm to the OutPlateV2 face at 12.5)  # rear end of the joggle (flush with the wing's rear edge) .. front end of the inner edge

A = (-188.187, 27.677)
A_REAR = (-193.00, 26.20)
B = (-190.5, 38.5)
B_RS_DIR = (-0.921, -0.389)  # cable line at the rear stop at (b), cam -> knob (candidates.json)
# the new slot (slot_study.py): forward end F (s -0.08 on the (b)->(c) dial), (c) setting C (s 0.993), leg end L
F = (-189.98, 38.38)
C = (-196.9545, 39.9895)
LEG_DIR = (-0.88765141, -0.46051599)
LEG_LEN = 5.0
L = (C[0] + LEG_LEN * LEG_DIR[0], C[1] + LEG_LEN * LEG_DIR[1])


def _cad_tensioner():
    sys.path.insert(0, str(CAD10))
    from load import world  # noqa: E402
    return world("A. Handles-1/Tensioner-1")


def today_outline():
    sys.path.insert(0, str(CAD10))
    from load import section  # noqa: E402
    sec = section(_cad_tensioner(), 15.0)
    g = [g for g in sec.geoms if g.centroid.y > 15 and g.bounds[0] > -220][0]
    return Polygon(g.exterior), Polygon(g.interiors[0])


def joggle_profile(y_fix=7.0, y_max=18.0):
    sys.path.insert(0, str(CAD10))
    from load import section  # noqa: E402
    sec = section(_cad_tensioner(), -205.0, axis=0)
    g = [g for g in sec.geoms if g.centroid.x > 0][0]
    clip = Polygon([(y_fix, 0), (y_max, 0), (y_max, 40), (y_fix, 40)])
    p = Polygon(g.exterior).intersection(clip)
    # the S's top fillet ends 0.05 mm above the wing top (z 18.048 at y 18): made flush with the plate (z 18.0) over
    # its last 0.2 mm, so the FE model has no sliver step where the joggle meets the plate
    p = p.difference(Polygon([(y_max - 0.2, 18.0), (y_max + 1, 18.0), (y_max + 1, 18.2), (y_max - 0.2, 18.2)]))
    p = p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)
    return p.simplify(0.01)


def band():
    return Polygon([(ROOT_X[0], ROOT_Y), (-150, ROOT_Y), (-150, 90), (ROOT_X[0], 90)])


def b_outline():
    today, _ = today_outline()
    moved = translate(today, B[0] - A[0], B[1] - A[1])
    outline = unary_union([today, moved]).convex_hull.intersection(band())
    u = np.array(B_RS_DIR)
    slot = LineString([B, tuple(np.array(B) + 5.07 * u)]).buffer(SLOT_R, 64)
    return outline, slot


def new_slot_path():
    return LineString([F, C, L])


def leg_end(leg_len=None):
    """End of the take-up leg for a leg length (default LEG_LEN: L)."""
    if leg_len is None:
        return L
    return (C[0] + leg_len * LEG_DIR[0], C[1] + leg_len * LEG_DIR[1])


def new_outline(nose_r=None, leg_len=None):
    """nose_r: wing edge distance from the slot centre line (default NOSE, 7.45: AS-SIZE's 4.40 ligament), or a
    triple (r about F, r about C, r about L) for a nose grown locally (TENS-ROOT2); leg_len: take-up leg length
    (default LEG_LEN 5.0)."""
    from shapely.geometry import Point
    cl = LineString([F, C, leg_end(leg_len)])
    slot = cl.buffer(SLOT_R, 64, join_style=1)
    if isinstance(nose_r, (tuple, list)):
        nose = unary_union([Point(q).buffer(r, 64) for q, r in zip(cl.coords, nose_r)]).convex_hull
    else:
        nose = cl.buffer(nose_r or NOSE, 64, join_style=1)
    root = LineString([(ROOT_X[0], ROOT_Y), (ROOT_X[1], ROOT_Y)]).buffer(1e-3)
    outline = unary_union([nose, root]).convex_hull.intersection(band())
    return outline, slot


def outline_design_intent(nose_r=None):
    """The new outline as lines and arcs (for the CAD change list), read off the hull polygon: each run of vertices
    on one of the R7.45 circles about F, C, L is an arc; the straight runs between are the tangent lines and the root
    line. Counter-clockwise from the rear root point."""
    import math
    nose_r = nose_r or NOSE
    outline, _ = new_outline(nose_r)
    pts = list(outline.exterior.coords)[:-1]
    if outline.exterior.is_ccw is False:
        pts = pts[::-1]
    i0 = min(range(len(pts)), key=lambda i: math.hypot(pts[i][0] - ROOT_X[0], pts[i][1] - ROOT_Y))
    pts = pts[i0:] + pts[:i0]
    circ = {"F": F, "C": C, "L": L}

    def on(p):
        for k, c in circ.items():
            if abs(math.hypot(p[0] - c[0], p[1] - c[1]) - nose_r) < 0.03:
                return k
        return None
    runs = []
    for p in pts + [pts[0]]:
        k = on(p)
        if runs and runs[-1]["on"] == k and k is not None:
            runs[-1]["pts"].append(p)
        else:
            runs.append(dict(on=k, pts=[p]))
    out = []
    prev = None
    for r in runs:
        if r["on"] is not None and len(r["pts"]) > 1:
            if prev is not None:
                a, b = prev, r["pts"][0]
                out.append(dict(kind="line", start=a, end=b, length=math.hypot(b[0] - a[0], b[1] - a[1]),
                                angle_deg=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
            out.append(dict(kind="arc", centre=circ[r["on"]], R=nose_r, start=r["pts"][0], end=r["pts"][-1]))
            prev = r["pts"][-1]
        else:
            for p in r["pts"]:
                if prev is not None and math.hypot(p[0] - prev[0], p[1] - prev[1]) > 0.5:
                    out.append(dict(kind="line", start=prev, end=p, length=math.hypot(p[0] - prev[0], p[1] - prev[1]),
                                    angle_deg=math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))))
                prev = p
    return out


def mass_g(outline, slot):
    return (outline.area - slot.area) * T * RHO_6061


def _dirs(row):
    """Force on the knob (knob -> cam) at brace and at the rear stop, from a solved row."""
    return {"brace": [-v for v in row["brace"]["cable_dir_cam_to_knob"]],
            "rear stop": [-v for v in row["rear_stop"]["cable_dir_cam_to_knob"]]}


def fe_jobs(h, h_fine):
    cand = {r["name"]: r for r in json.loads((HERE / "candidates.json").read_text())["rows"]}
    dial = json.loads((HERE / "slot_dial.json").read_text())
    leg = json.loads((HERE / "slot_leg.json").read_text())
    dr = {s: r for s, r in zip(dial["s"], dial["rows"])}
    lr = {k: r for k, r in zip(leg["k"], leg["rows"])}
    t, ts = today_outline()
    b, bs = b_outline()
    n, ns = new_outline()
    base = [("today wing, knob (a)", t.wkt, ts.wkt, A, _dirs(cand["today"])),
            ("(b) widened wing, knob (b)", b.wkt, bs.wkt, B, _dirs(cand["H115"])),
            ("new wing, knob F (forward end)", n.wkt, ns.wkt, F, _dirs(dr[-0.08])),
            ("new wing, knob (b)", n.wkt, ns.wkt, B, _dirs(dr[0.0])),
            ("new wing, knob C ((c) setting)", n.wkt, ns.wkt, C, _dirs(lr[0.0])),
            ("new wing, knob L (leg end)", n.wkt, ns.wkt, L, _dirs(lr[5.0]))]
    jobs = [j + (h, h_fine, None, None) for j in base]  # root as drawn (the CAD's S-joggle)
    jobs += [j + (h, h_fine, None, FILL_Y) for j in base]  # root filled
    # wider nose (outer ligament 4.40 -> 6.40 mm), root filled: the proposed wing
    w, ws = new_outline(NOSE_PROPOSED)
    for lab, knob, dirs in [(j[0], j[3], j[4]) for j in base if j[0].startswith("new wing")]:
        jobs.append((lab.replace("new wing", f"new wing R{NOSE_PROPOSED:g}"), w.wkt, ws.wkt, knob, dirs, h, h_fine, None,
                     FILL_Y))
    return jobs


def main():
    t, ts = today_outline()
    b, bs = b_outline()
    n, ns = new_outline()
    out = {}
    for lab, (o, s) in {"today": (t, ts), "(b) widened": (b, bs), "new": (n, ns)}.items():
        out[lab] = dict(outline_area=o.area, slot_area=s.area, net_area=o.area - s.area, mass_g_6061=mass_g(o, s),
                        bounds=o.bounds, outline=[list(map(float, p)) for p in o.simplify(0.02).exterior.coords],
                        slot=[list(map(float, p)) for p in s.simplify(0.02).exterior.coords])
        print(f"{lab:<12} outline {o.area:7.1f} slot {s.area:6.1f} net {o.area - s.area:7.1f} mm2  "
              f"{mass_g(o, s):5.2f} g per wing (6061, t 5.1)  bounds {np.round(o.bounds, 2)}")
    out["slot_path"] = dict(F=F, C=C, L=L, leg_dir=LEG_DIR, leg_len=LEG_LEN,
                            dial_len=float(np.hypot(C[0] - F[0], C[1] - F[1])),
                            dial_angle_deg=float(np.degrees(np.arctan2(C[1] - F[1], C[0] - F[0]))),
                            leg_angle_deg=float(np.degrees(np.arctan2(LEG_DIR[1], LEG_DIR[0]))))
    di = outline_design_intent()
    out["design_intent"] = di
    for e in di:
        print({k: (round(v, 3) if isinstance(v, float) else [round(float(t), 3) for t in v] if isinstance(v, tuple) else v)
               for k, v in e.items()})
    print("slot path", {k: (np.round(v, 3).tolist() if isinstance(v, tuple) else round(v, 3)) for k, v in out["slot_path"].items()})
    (HERE / "wing_geom.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
