"""TRIG-03 rework 2 (audit TRIG-03.2 F4): R9c bond alone on the bonded area as built, plus the geometry rows
(R11 bore wall, R5 backing, lip, outline beyond R_p) for each variant.

Bonded floors = segments of the generated insert outline that lie on the 7075 body and run parallel to the catch face
(the floors; walls are loaded in compression by the drag, not counted). They already exclude the insert's edge breaks,
the rebate root and the step-top break, and they stop where the R_p periphery leaves the tip without 7075 under it.
Width (`assumed`, the y edges are not in the 2D outline): 6.6 (square ground edges), 6.5 (back long edges deburred
<= 0.05, the build spec), 6.4 (stoned ~0.1, brief 2.1). Drag = mu x N_ns max from the true runs (`simulated`).
R9c: average bond shear <= 10 MPa with no credit for the walls, so the pass does not depend on any wall model.

    python docs/trigger_v3/trig03_bond_asbuilt.py [params.json ...]
Writes docs/trigger_v3/trig03_bond_asbuilt_tables.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
N_MAX = {(517, 0.05): 753.9, (517, 0.15): 780.4, (517, 0.30): 823.8,
         (600, 0.05): 874.9, (600, 0.15): 905.6, (600, 0.30): 956.0}      # simulated, true runs (r9c_runs.py)
WIDTHS = (6.6, 6.5, 6.4)
LIMIT_BOND, R11, R5 = 10.0, 1.5, 1.0


def build(params):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **cand["parameters"], **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    return G, p, L, nut


def rows(params, released_nut):
    from shapely.geometry import LineString, Point
    G, p, L, nut = build(params)
    blade = L["_nut_blade"]
    body = nut.difference(blade)
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t
    floor = wall = 0.0
    c = list(blade.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        seg = LineString([a, b])
        if seg.length < 1e-9:
            continue
        m = np.array(seg.interpolate(0.5, normalized=True).coords[0])
        if body.distance(Point(*m)) > 1e-4:
            continue
        u = (np.array(b) - np.array(a)) / seg.length
        if abs(np.dot(u, t)) > 0.98:
            floor += seg.length
        elif abs(np.dot(u, d)) > 0.98:
            wall += seg.length
    tb = float(p.get("ns_blade_t_mm") or p["blade_t_mm"])
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
    nominal = p["ns_blade_len_in_mm"] + out_len
    bond = {}
    for (F, mu), Nn in N_MAX.items():
        drag = mu * Nn
        bond[f"{F}N_mu{mu:.2f}"] = {"drag_N": round(drag, 1),
                                    **{f"w{w}": round(drag / (floor * w), 2) for w in WIDTHS},
                                    "nominal_footprint_w6.6": round(drag / (nominal * 6.6), 2)}
    # geometry rows
    phi = math.degrees(math.atan2(C[1] - N[1], C[0] - N[0]))
    zone = G._sector(N, 20.0, phi - 1.0, phi + 8.0)
    added = nut.difference(released_nut).difference(blade.buffer(1e-3))
    step = p.get("ns_blade_end_step") or {"len_mm": 0.0, "h_mm": 0.0}
    s_sh = out_len - step["len_mm"]
    back = []
    for s in np.linspace(-p["ns_blade_len_in_mm"] + 0.06, s_sh - 0.06, 40):
        q0 = C + t * s - d * (tb + 1e-3)
        x = LineString([q0, q0 - d * 10]).intersection(body)
        segs = [x] if x.geom_type == "LineString" else list(getattr(x, "geoms", []))
        segs = [g for g in segs if g.length > 0 and Point(q0).distance(g) < 0.01]
        back.append(segs[0].length if segs else 0.0)
    proud = p["blade_t_mm"] - p["blade_pocket_depth_mm"]
    s_in = p["ns_blade_len_in_mm"]
    strip_lip = body.intersection(
        __import__("shapely.geometry", fromlist=["Polygon"]).Polygon(
            [C - t * s_in - d * (proud - 0.01), C + t * out_len - d * (proud - 0.01),
             C + t * out_len + d * 0.6, C - t * s_in + d * 0.6])).area
    geo = {"insert_t": tb, "s_in": s_in, "out_len": round(out_len, 4), "shoulder_s": round(s_sh, 4),
           "bonded_floors_mm": round(floor, 4), "walls_on_7075_mm": round(wall, 4), "nominal_len_mm": round(nominal, 4),
           "R11_bore_wall_mm": round(nut.exterior.distance(Point(*N)) - 1.525, 4),
           "R5_backing_deep_min_mm": round(min(back), 3) if back else None,
           "lip_on_face_mm2": round(strip_lip, 5),
           "nut_r_max_near_catch_edge": round(max(float(np.linalg.norm(np.asarray(xy) - N))
                                                  for gg in getattr(nut.intersection(zone), "geoms", [nut.intersection(zone)])
                                                  for xy in gg.exterior.coords), 4),
           "added_outside_insert_mm2": round(added.area, 6)}
    return geo, bond


def main(files=None):
    files = files or ["docs/trigger_v3/trig03_optA4_params.json", "docs/trigger_v3/trig03_optA2_params.json",
                      "docs/trigger_v3/trig03_optA_params.json"]
    _, _, _, rel = build({})
    out = {"provenance": "N_ns simulated (true runs); areas from the generator (nominal); widths assumed; "
                         "stresses assumed hand calcs", "limit_MPa": LIMIT_BOND, "variants": {}}
    for f in files:
        params = json.loads((ROOT / f).read_text(encoding="utf-8"))
        geo, bond = rows(params, rel)
        out["variants"][f] = {"params": params, "geometry": geo, "bond_alone_MPa": bond}
        print(f"\n== {f}")
        print("   ", geo)
        for k, v in bond.items():
            print(f"   {k}: {v}")
    (HERE / "trig03_bond_asbuilt_tables.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8",
                                                           newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
