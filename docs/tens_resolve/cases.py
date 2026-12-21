"""TENSIONER-RESOLVE: the Tensioner as it is in his CAD (Tensioner_2026-12-20.step, 19 772.8 mm3) under 1 kN of cable
tension at each CableKnob (b), both wings, through tools/fe (CalculiX on Winder). Linear: every row scales by Ts.

Model (TENS-ROOT / TENS-ROOT2's, moved onto the CAD solid; `assumed` where not stated):
- support "clamp": the rear block's two outer side faces (y +10.5 / -10.6, x < -224.5) fixed: the handle cheeks
  pressed on them by the M4x30 cross bolt and the riser screws (TENS-ROOT2's baseline; the governing spots are
  >= 6 mm from it);
- knob load per wing, cable direction d (b, brace: TENS-ROOT's (0.7533, 0.6577), y mirrored on the -y wing): the M6
  shank bears on the slot wall (cosine bearing, faces within 3.8 mm of the knob axis, z 11.4-17.0 straight wall)
  with 1 kN along d; the cable height above the bearing (groove z 20.0 - wall mid z 14.2 = 5.8 mm) is a couple carried
  by the knob flange on the wing top (z 18, +d side) and the washer under it (z 10.4, -d side): equal and opposite z
  forces on two patches, P = 1000 * 5.8 / lever, lever = their centroids' spacing along d (shapely, `patches()`);
- peaks read in the wing (y >= 21) and the root box (TENS-ROOT's x -222..-196, y 9..22), not within 4.5 mm of a knob
  axis (the load patches: bearing and patch-edge artefacts, as TENS-ROOT2's "wing" region), not at the clamp;
- 7075-T6 E 71.7 GPa nu 0.33, Sy 460 (static minimum, material_7075.md); two-mesh convergence on each peak (tools/fe);
  TET10 with straight mid-edge nodes, no high-order optimisation (curved-node optimisation on the STEP's B-spline
  faces passed the 2.8 GB meshing guard; straight-sided as TENS-ROOT; the 0.5 mm local size keeps the faceting small).

    python docs/tens_resolve/cases.py [--background]   -> prints the keys; results in C:/PX2work/fe_cache/<key>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))

KNOB = (-190.5, 38.5)  # CableKnob#1 at (b), twin mesh set px2_2026-12-21 (box centre)
Y_SYM = -0.05
D = np.array([0.7533, 0.6577]) / np.hypot(0.7533, 0.6577)
Z_TOP, Z_BOT, Z_WALL = 18.0, 10.4, (11.4, 17.0)
Z_CABLE = 20.0
E_ARM = Z_CABLE - 0.5 * (Z_WALL[0] + Z_WALL[1])  # 5.8 mm
TOP = dict(off=4.5, r=3.0)   # flange patch: ball centred K + 4.5 d on the top face, r 3.0 (inside R7.5)
BOT = dict(off=-4.0, r=2.0)  # washer patch: ball centred K - 4.0 d on the bottom face, r 2.0 (inside R6.0)
MASK_R = 4.5


def mirror(p):
    return (p[0], 2 * Y_SYM - p[1])


def patches():
    """Centroid of the material under each patch (plan section of the twin's Tensioner#1, which matches the STEP
    to 0.24 mm), and the lever between the two along d."""
    from shapely.geometry import Point, Polygon
    from tools.fe.twin import part_mesh
    m = part_mesh("Tensioner#1")
    K = np.array(KNOB)
    out = {}
    for name, z, pp in (("top", Z_TOP - 0.05, TOP), ("bot", Z_BOT + 0.05, BOT)):
        tot = None
        for e in m.section([0, 0, 1], [0, 0, z]).discrete:
            q = Polygon(np.asarray(e)[:, :2]).buffer(0)
            tot = q if tot is None else tot.symmetric_difference(q)
        c0 = K + pp["off"] * D
        patch = tot.intersection(Point(*c0).buffer(pp["r"], 128))
        c = np.array(patch.centroid.coords[0])
        out[name] = dict(centre=c0.round(4).tolist(), area_mm2=round(patch.area, 2),
                         full_disc=round(patch.area / (np.pi * pp["r"] ** 2), 3), centroid=c.round(4).tolist(),
                         along_d=round(float((c - K) @ D), 4))
    lever = out["top"]["along_d"] - out["bot"]["along_d"]
    out["lever_mm"] = round(lever, 4)
    out["P_N_per_kN"] = round(1000.0 * E_ARM / lever, 2)
    return out


def case(which: str, pt: dict):
    from tools import fe
    P = pt["P_N_per_kN"]
    loads, nc = [], []
    for sgn in (1, -1):
        K = KNOB if sgn == 1 else mirror(KNOB)
        d = np.array([D[0], sgn * D[1]])
        ct = np.array(K) + TOP["off"] * d
        cb = np.array(K) + BOT["off"] * d
        lo, hi = [K[0] - 3.8, K[1] - 3.8, Z_WALL[0] - 0.01], [K[0] + 3.8, K[1] + 3.8, Z_WALL[1] + 0.01]
        loads.append(fe.bearing({"box": [lo, hi], "normal": [-d[0], -d[1], 0.0]}, [1000.0 * d[0], 1000.0 * d[1], 0.0]))
        loads.append(fe.force({"plane": ["z", Z_TOP], "ball": [ct[0], ct[1], Z_TOP, TOP["r"]]}, [0, 0, -P]))
        loads.append(fe.force({"plane": ["z", Z_BOT], "ball": [cb[0], cb[1], Z_BOT, BOT["r"]]}, [0, 0, P]))
        for z in (Z_BOT, 0.5 * (Z_BOT + Z_TOP), Z_TOP):
            nc.append(dict(where=f"knob load patch {'+y' if sgn == 1 else '-y'} (excluded as TENS-ROOT2's wing region)",
                           at_B=[K[0], K[1], z], radius_mm=MASK_R))
    fix = [fe.fix({"plane": ["y", 10.5], "box": [[-251, 10.4, 13.0], [-224.5, 10.6, 23.5]]}),
           fe.fix({"plane": ["y", 2 * Y_SYM - 10.5], "box": [[-251, -10.7, 13.0], [-224.5, -10.5, 23.5]]})]
    peak_in = {"wing": {"box": [[-230, 21.0, 10.0], [-175, 52, 19.0]]},
               "root": {"box": [[-222.0, 9.0, 10.0], [-196.0, 22.0, 23.5]]}}[which]
    return dict(name=f"TENSRES_b_brace_{which}", geometry={"py": "docs.tens_resolve.geom:build", "cache_tag": "tens1220_v1"},
                material={"name": "7075-T6 (Sy 460 min)", "E": 71700.0, "nu": 0.33, "Sy": 460.0},
                fix=fix, loads=loads, h=1.0,
                refine=[dict(at=[KNOB[0], KNOB[1], 14.2], r=10.0, h=0.5), dict(at=[mirror(KNOB)[0], mirror(KNOB)[1], 14.2], r=10.0, h=0.5),
                        dict(at=[-216.0, 13.0, 17.0], r=7.0, h=0.5), dict(at=[-216.0, -13.1, 17.0], r=7.0, h=0.5)],
                peak_in=peak_in, not_converged=nc, converge=True, tol_pct=5.0,
                second_order_linear=1, high_order_optimize=0)


def case_cove(r: float, pt: dict):
    """The root case with the concave block-side / plate-underside edge rounded r (geom.build_cove): the
    machined edge with his corner-radius cutters (the CAD's sharp edge is singular, +16 % on the last halving)."""
    c = case("root", pt)
    c["name"] = f"TENSRES_b_brace_root_r{str(r).replace('.', '')}"
    c["geometry"] = {"py": "docs.tens_resolve.geom:build_cove", "args": {"r": r}, "cache_tag": f"tens1220_cove_v2_r{r}"}
    c["refine"] = c["refine"] + [dict(at=[-218.4, 10.5, 17.9], r=1.0, h=r / 2),
                                 dict(at=[-218.4, -10.6, 17.9], r=1.0, h=r / 2)]
    return c


def main():
    from tools import fe
    pt = patches()
    print(json.dumps(pt))
    (HERE / "patches.json").write_text(json.dumps(pt, indent=1) + "\n", encoding="utf-8", newline="\n")
    bg = "--background" in sys.argv
    todo = [(w, case(w, pt)) for w in ("wing", "root")] + ([(f"root r{r}", case_cove(r, pt)) for r in (0.2, 0.5)]
                                                                   if "--cove" in sys.argv else [])
    # --cove: the edge-rounded variants. NOT results: the coincident-face fuse left a slit on the edge line (r 0.5:
    # 743 MPa/kN, +46 %); kept only so the key in manifest.d can be traced
    for w, c in todo:
        print(w, fe.case_key(c))
        if "--keys" not in sys.argv:
            fe.solve(c, background=bg)


if __name__ == "__main__":
    main()
