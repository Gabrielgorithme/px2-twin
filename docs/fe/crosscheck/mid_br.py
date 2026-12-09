"""FE-CCX cross-check 1: MID-BR's MidPlateV2 front bridge (in-house 2D plane-stress LST) re-run in 3D with CalculiX.

    python docs/fe/crosscheck/mid_br.py extract   # MID-BR's load point, hole radii, groove prism -> inputs/ (once)
    python docs/fe/crosscheck/mid_br.py run       # tools/fe on Winder -> mid_br_results.json
    python docs/fe/crosscheck/mid_br.py pick      # MID-BR's merged pick (two plates tied) -> mid_br_pick_results.json

Same plate (the twin's SliderBody_MidPlateV2#1, frame B, |y| 3.5-7.5), same supports (the four rear holes held),
same load (MID-BR's governing L1 cocking point, MidPlateV2 share 1.0, the "Mid alone, front free" bound: pin forces
spread over the 3.0 mm slider flat on the flank in contact, friction mu 0.2 in x), same groove (CAD-CARW's 66.1 mm2
stow sweep + 0.3 removed over |y| 3.5-6.2, its outer sliver over 6.2-7.5). The difference: a real 3D solid (C3D10)
instead of a membrane with a layered thickness, so the groove's 1.3 mm web bends out of plane.
MID-BR is read from docs/carriage/MID-BR (after its merge) or from PX2_MIDBR_DIR (its worktree, read only).
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
INP = HERE / "inputs"
OUT = HERE / "mid_br_results.json"
PART = "SliderBody_MidPlateV2#1"
REAR_HOLES = [(-229.9, 6.0), (-215.9, 6.0), (-195.4, 9.6), (-186.0, 16.0)]
Z_FLANK = {"front_low": 14.9, "front_up": 19.1, "rear_low": 2.9, "rear_up": 9.1}
FLAT = 3.0
WINDOW = dict(x=(-26.0, 8.0), z=(6.0, 23.6))   # MID-BR's bridge window


def extract():
    import trimesh

    from tools.fe.twin import part_mesh   # before MID-BR's root goes on the path (its tools/ has no fe yet)
    src = Path(os.environ.get("PX2_MIDBR_DIR", REPO / "docs" / "carriage" / "MID-BR"))
    root = src.parents[2]
    sys.path[:0] = [str(src), str(root), str(root / "docs" / "carriage" / "CAR-W")]
    import bridge_study as BS
    import geom
    loads = {}
    for mus, lname in ((1.0, "L1 cocking"), (-1.0, "L1 let-down")):
        for p in BS.stroke_loads(mus):
            if any(abs(p["string_x_B"] - s) < 0.05 for s in (-138.64, -130.14)):
                loads[f"{lname} @ {p['string_x_B']:.2f}"] = dict(
                    string_x_B=p["string_x_B"], F_E40_N=p["F_N"], N1_N=p["N1_N"], N2_N=p["N2_N"], xF=p["xF"], xR=p["xR"],
                    f_front=list(map(float, p["f_front"])), f_rear=list(map(float, p["f_rear"])),
                    flank_front=p["flank_front"], flank_rear=p["flank_rear"])
    m = part_mesh(PART)
    V = m.vertices
    radii = []
    for cx, cz in REAR_HOLES:
        d = np.hypot(V[:, 0] - cx, V[:, 2] - cz)
        radii.append(float(d[d < 1.8].max()))
    geo, plate, cx = geom.load_all()
    g = geom.groove_polys(geo, plate, cx)
    prisms = []
    for band, (y0, y1) in (("inner", (3.4, 6.2)), ("outer", (6.2, 7.6))):
        poly = g[band].buffer(0.01)
        for pg in getattr(poly, "geoms", [poly]):
            if pg.area < 0.05:
                continue
            pr = trimesh.creation.extrude_polygon(pg, y1 - y0)
            T = np.array([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0], [0, 0, 0, 1]], float)   # (u, v, w) -> (u, y1 - w, v)
            pr.apply_transform(T)
            prisms.append(pr)
    groove = trimesh.boolean.union(prisms, engine="manifold") if len(prisms) > 1 else prisms[0]
    INP.mkdir(exist_ok=True)
    groove.export(INP / "groove_66p1_prism.stl")
    two_d = json.loads((src / "bridge_study_metrics.json").read_text(encoding="utf-8"))
    ref = {}
    for lvl in ("0.35", "0.2"):
        for k in ("as drawn | Mid alone, front free (bound)", "groove 66.1 | Mid alone, front free (bound)",
                  "as drawn | Mid + OutPlateV2 tied at the front screws", "groove 66.1 | Mid + OutPlateV2 tied at the front screws"):
            w = two_d["levels"][lvl][k]["L1 cocking"]["by_share"]["bound: all on MidPlateV2"]["worst"]
            ref[f"{k} | h0 {lvl}"] = dict(bridge_vm=w["bridge_vm"], at=w["bridge_at"], string_x_B=w["string_x_B"])
    (INP / "mid_br_inputs.json").write_text(json.dumps(dict(
        source="MID-BR bridge_study.py (in-house 2D, not merged at FE-CCX time; read from its worktree)",
        loads=loads, rear_hole_radii=radii, groove_area_inner_mm2=round(g["inner"].area, 2),
        groove_area_outer_mm2=round(g["outer"].area, 2), two_d_reference=ref), indent=1), encoding="utf-8", newline="\n")
    print("inputs written:", list(loads), "hole radii", [round(r, 3) for r in radii], "groove", round(g["inner"].area, 1), "mm2")


def flank(x0, name):
    z = Z_FLANK[name]
    nz = 1.0 if name.endswith("low") else -1.0     # a low flank faces up into the slot, an upper flank faces down
    return {"box": [[x0 - FLAT / 2, 3.0, z - 0.7], [x0 + FLAT / 2, 8.0, z + 0.7]], "normal": [0, 0, nz], "tol": 0.02,
            "centroid": True}


def case(load_key: str, grooved: bool, h_peak=None) -> dict:
    from tools import fe
    I = json.loads((INP / "mid_br_inputs.json").read_text(encoding="utf-8"))
    p = I["loads"][load_key]
    holes = [fe.cyl([cx, 0, cz], [0, 1, 0], r, tol=0.03) for (cx, cz), r in zip(REAR_HOLES, I["rear_hole_radii"])]
    g = {"part": PART}
    if grooved:
        g["minus"] = [str((INP / "groove_66p1_prism.stl").relative_to(REPO)).replace("\\", "/")]
    (x0, x1), (z0, z1) = WINDOW["x"], WINDOW["z"]
    return dict(
        name=("midbr_groove" if grooved else "midbr_asdrawn") + "_" + load_key.split("@")[1].strip().replace("-", "m").replace(".", "p"),
        geometry=g, material="6061-T6", h=2.5, h_peak=h_peak,
        refine=[dict(at=[-8.0, 5.5, 15.0], r=14.0, h=0.6),
                dict(at=[p["xF"], 5.5, Z_FLANK[p["flank_front"]]], r=2.5, h=0.5),
                dict(at=[p["xR"], 5.5, Z_FLANK[p["flank_rear"]]], r=2.5, h=0.5)],
        fix=[fe.fix(holes)],
        loads=[fe.force(flank(p["xF"], p["flank_front"]), [p["f_front"][0], 0.0, p["f_front"][1]]),
               fe.force(flank(p["xR"], p["flank_rear"]), [p["f_rear"][0], 0.0, p["f_rear"][1]])],
        peak_in={"box": [[x0, 3.0, z0], [x1, 8.0, z1]]})


def run(where="winder"):
    from tools import fe
    I = json.loads((INP / "mid_br_inputs.json").read_text(encoding="utf-8"))
    res = {"what": __doc__.split("\n\n")[1], "two_d_reference": I["two_d_reference"], "cases": {}}
    for lk in I["loads"]:
        if not lk.startswith("L1 cocking"):
            continue
        for grooved in (False, True):
            c = case(lk, grooved)
            r = fe.solve(c, where=where)
            res["cases"][f"{'groove 66.1' if grooved else 'as drawn'} | {lk}"] = dict(
                case=c["name"], key=r["key"], peak_vm_MPa=round(r["peak_vm"], 1), at_B=[round(v, 2) for v in r["peak_at"]],
                u_6061=round(r["u"], 3), convergence=r["convergence"], change_pct=r["change_pct"], h_at_peak=round(r["h_at_peak"], 3),
                peaks_by_pass=r["peaks_by_pass"], n_nodes=r["n_nodes"], reactions=r["reactions"], applied=r["applied"],
                solve_s=round(r["solve_s"], 1), mem_GB=round(r["mem_GB"], 2))
    res["labels"] = {"stress": "simulated (CalculiX C3D10, linear elastic)", "loads": "simulated (MID-BR / twin carriage "
                     "statics, E 40), share 1.0 assumed bound", "supports": "assumed (rear holes held), as MID-BR"}
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: (v["peak_vm_MPa"], v["at_B"], v["convergence"]) for k, v in res["cases"].items()}, indent=1))


OUT_PICK = HERE / "mid_br_pick_results.json"
OUT_PART = "SliderBody_OutPlateV2#1"
FINAL_SET = "px2_2026-12-07_final"   # FE-EXPORT: the complete CAD (TWIN-EXP2)
FRONT_HOLES = [((10.28, 18.0), 1.55), ((9.5, 0.97), 1.55)]   # polygon 1.58-1.62; straight mid-edge nodes on coarse chords lie lower


def pick_case(front_y_held: bool, drawn: bool = False, h_peak=None, final_cad: bool = False) -> dict:
    """MID-BR's pick (merged 12-06, D1): MidPlateV2 in 7075-T6 with the 66.1 groove (untrimmed: the basis of its design
    values), tied to OutPlateV2 (6061-T6) at the two front screws (mean ring displacement, as its 2D tie), rear holes
    of both plates held, governing L1 point string_x -130.14 (140.7 N at E40), share 1.0 on MidPlateV2.
    front_y_held: the front screw rings also held in y (MID-BR's 3D submodel: front block clamped in the stack).
    drawn: the groove as MID-BR drew it for CAD (groove_outline.json: sweep + fin trim + R1.1, 68.41 + 2.83 mm2).
    final_cad (FE-EXPORT): both plates as the CAD has them in mesh set px2_2026-12-07_final (stow groove and CAD-STOW /
    CAD-E edits included, no groove prism cut), same loads, supports, ties and refinement."""
    from tools import fe
    I = json.loads((INP / "mid_br_inputs.json").read_text(encoding="utf-8"))
    p = I["loads"]["L1 cocking @ -130.14"]
    rear = [fe.cyl([cx, 0, cz], [0, 1, 0], r, tol=0.03) for (cx, cz), r in zip(REAR_HOLES, I["rear_hole_radii"])]
    fr = lambda body: [fe.cyl([cx, 0, cz], [0, 1, 0], r, tol=0.15, body=body, centroid=True) for (cx, cz), r in FRONT_HOLES]  # noqa: E731
    groove = str((INP / ("groove_drawn_68p41_prism.stl" if drawn else "groove_66p1_prism.stl")).relative_to(REPO)).replace("\\", "/")
    fix = [fe.fix(rear)] + ([fe.fix(fr(0) + fr(1), "y")] if front_y_held else [])
    (x0, x1), (z0, z1) = WINDOW["x"], WINDOW["z"]
    geometry = {"part": PART, "minus": [groove], "also": [{"part": OUT_PART}]}
    if final_cad:
        geometry = {"part": PART, "mesh_set": FINAL_SET, "also": [{"part": OUT_PART}]}
    return dict(
        name="midbr_pick_" + ("final_" if final_cad else "drawn_" if drawn else "") + ("fronty" if front_y_held else "tieonly"),
        geometry=geometry,
        material=["7075-T6", "6061-T6"], allowable=455.0, h=2.5, h_peak=h_peak,
        refine=[dict(at=[-8.0, 5.5, 15.0], r=14.0, h=0.6),
                dict(at=[p["xF"], 5.5, Z_FLANK[p["flank_front"]]], r=2.5, h=0.5),
                dict(at=[p["xR"], 5.5, Z_FLANK[p["flank_rear"]]], r=2.5, h=0.5)]
        + [dict(at=[cx, y, cz], r=2.0, h=0.4) for (cx, cz), _ in FRONT_HOLES for y in (5.5, 11.5)]
        # drawn groove: the boolean leaves sliver facets on the inner face; at (-165.7, 3.5, 23) gmsh made a flat tet
        + ([dict(at=[-167.0, 3.5, 23.0], r=3.0, h=0.3)] if drawn and not final_cad else []),
        fix=fix,
        ties=[fe.tie(a, b, "xz" if front_y_held else "xyz") for a, b in zip(fr(0), fr(1))],
        loads=[fe.force(dict(flank(p["xF"], p["flank_front"]), body=0), [p["f_front"][0], 0.0, p["f_front"][1]]),
               fe.force(dict(flank(p["xR"], p["flank_rear"]), body=0), [p["f_rear"][0], 0.0, p["f_rear"][1]])],
        peak_in={"box": [[x0, 3.0, z0], [x1, 8.0, z1]], "body": 0})


def pick(where="winder"):
    from tools import fe
    res = {"what": pick_case.__doc__, "midbr_3d": {"h 0.40": 95.7, "h 0.30": 113.8, "at h 0.30": [-7.74, 17.74, 4.85],
                                                    "design (x1.3)": 147.9, "2D h0 0.2": 105.0}, "cases": {}}
    for drawn, fy in ((False, True), (False, False), (True, True), (True, False)):
        c = pick_case(fy, drawn)
        r = fe.solve(c, where=where)
        f = r.fields()
        X, vm, body = f["nodes"], f["vm"], None
        res["cases"][c["name"]] = dict(
            key=r["key"], peak_vm_MPa=round(r["peak_vm"], 1), at_B=[round(v, 2) for v in r["peak_at"]],
            u_455=round(r["u"], 3), convergence=r["convergence"], change_pct=r["change_pct"],
            h_at_peak=round(r["h_at_peak"], 3), peaks_by_pass=r["peaks_by_pass"], n_nodes=r["n_nodes"],
            reactions=r["reactions"], applied=r["applied"], solve_s=round(r["solve_s"], 1), mem_GB=round(r["mem_GB"], 2),
            max_disp_mm=round(float(np.abs(f["disp"]).max()), 4))
    res["labels"] = {"stress": "simulated (CalculiX C3D10, linear elastic)", "loads": "simulated (MID-BR / twin carriage "
                     "statics, E 40), share 1.0 assumed bound", "supports": "assumed as MID-BR (rear holes held, front "
                     "screws a mean-displacement tie; front y held or not)"}
    OUT_PICK.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: (v["peak_vm_MPa"], v["at_B"], v["peaks_by_pass"]) for k, v in res["cases"].items()}, indent=1))


def pick_final(where="winder"):
    """FE-EXPORT: MID-BR's pick case (front y held, the twin's governing case d1c49) on the final CAD plates."""
    from tools import fe
    c = pick_case(True, final_cad=True)
    r = fe.solve(c, where=where)
    f = r.fields()
    res = json.loads(OUT_PICK.read_text(encoding="utf-8"))
    res["cases"][c["name"]] = dict(
        key=r["key"], peak_vm_MPa=round(r["peak_vm"], 1), at_B=[round(v, 2) for v in r["peak_at"]],
        u_455=round(r["u"], 3), convergence=r["convergence"], change_pct=r["change_pct"],
        h_at_peak=round(r["h_at_peak"], 3), peaks_by_pass=r["peaks_by_pass"], n_nodes=r["n_nodes"],
        reactions=r["reactions"], applied=r["applied"], solve_s=round(r["solve_s"], 1), mem_GB=round(r["mem_GB"], 2),
        max_disp_mm=round(float(np.abs(f["disp"]).max()), 4))
    OUT_PICK.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res["cases"][c["name"]], indent=1))


def away():
    """Peak von Mises in the bridge window at distances >= d from the (singular) peak point, finest pass."""
    from tools import fe
    res = json.loads(OUT_PICK.read_text(encoding="utf-8"))
    (x0, x1), (z0, z1) = WINDOW["x"], WINDOW["z"]
    for name, v in res["cases"].items():
        f = fe.load(v["key"]).fields()
        X, vm = f["nodes"], f["vm"]
        w = (X[:, 0] >= x0) & (X[:, 0] <= x1) & (X[:, 2] >= z0) & (X[:, 2] <= z1) & (X[:, 1] > 3.0) & (X[:, 1] < 8.0)
        dist = np.linalg.norm(X - np.array(v["at_B"]), axis=1)
        v["vm_beyond_mm"] = {}
        for d in (0.1, 0.2, 0.5, 1.0, 2.0):
            k = w & (dist >= d)
            i = np.nonzero(k)[0][np.argmax(vm[k])]
            v["vm_beyond_mm"][str(d)] = [round(float(vm[i]), 1), [round(float(t), 2) for t in X[i]]]
    OUT_PICK.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: v["vm_beyond_mm"] for k, v in res["cases"].items()}, indent=1))


def edge_check(where="winder"):
    """Drawn groove, tie only: the groove floor's sharp edge away from the reported peak, refined by hand at two
    densities (the tool's convergence passes only refine at the peak)."""
    from tools import fe
    res = json.loads(OUT_PICK.read_text(encoding="utf-8"))
    spots = [[-11.08, 6.2, 19.1], [-4.47, 6.2, 15.86]]
    out = {}
    for hh in (0.15, 0.075):
        c = pick_case(False, True)
        c["name"] += f"_edge{int(hh * 1000)}"
        c["converge"] = False
        c["refine"] = c["refine"] + [dict(at=s_, r=1.0, h=hh) for s_ in spots]
        r = fe.solve(c, where=where, quiet=True)
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        out[str(hh)] = {}
        for s_ in spots:
            k = np.linalg.norm(X - np.array(s_), axis=1) < 1.0
            i = np.nonzero(k)[0][np.argmax(vm[k])]
            out[str(hh)][str(s_)] = [round(float(vm[i]), 1), [round(float(t), 2) for t in X[i]]]
        out[str(hh)]["peak"] = [round(r["peak_vm"], 1), [round(t, 2) for t in r["peak_at"]]]
    res["groove_edge_check"] = out
    OUT_PICK.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


def export(where="winder"):
    """The demo field for the stress-texture view: MidPlateV2 as drawn at MID-BR's governing L1 point."""
    from tools import fe
    lk = "L1 cocking @ -138.64"
    I = json.loads((INP / "mid_br_inputs.json").read_text(encoding="utf-8"))
    p = I["loads"][lk]
    r = fe.solve(case(lk, False), where=where, quiet=True)
    fe.map_to_twin(r, PART, load_case="L1_cocking_string_x_-138.64_as_drawn",
                   load=(f"carriage pins on MidPlateV2 (share 1.0 bound, front free): front {p['f_front']} N at x {p['xF']:.2f}, "
                         f"rear {p['f_rear']} N at x {p['xR']:.2f} (x, z frame B); string {p['F_E40_N']:.1f} N at E40, "
                         f"string_x_B {p['string_x_B']:.2f}"),
                   source="FE-CCX cross-check of MID-BR (docs/fe/crosscheck/mid_br.py)")


if __name__ == "__main__":
    {"extract": extract, "run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "winder"),
     "pick": lambda: pick(sys.argv[2] if len(sys.argv) > 2 else "winder"),
     "pick_final": lambda: pick_final(sys.argv[2] if len(sys.argv) > 2 else "winder"), "away": away, "edge": edge_check,
     "export": lambda: export(sys.argv[2] if len(sys.argv) > 2 else "winder")}[sys.argv[1]]()
