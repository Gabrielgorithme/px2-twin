"""FE-BOW: CalculiX 3D FE on Winder for Tensioner.step and LimbClamp.step (frame B), mapped to the twin.

Usage:
    python docs/fe/crosscheck/fe_bow.py tensioner [winder|local]
    python docs/fe/crosscheck/fe_bow.py clamp_probe [winder|local]
    python docs/fe/crosscheck/fe_bow.py clamp [winder|local]
    python docs/fe/crosscheck/fe_bow.py all [winder|local]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import bow_geom as BG
from tools import fe
from tools.fe.mesh import build_mesh, face_mask

OUT_TENS = HERE / "fe_bow_tensioner.json"
OUT_CLAMP = HERE / "fe_bow_limb_clamp.json"

# Tensioner coordinates & load directions (TENS-ROOT2 / CAD-A3)
KB = [-190.5, 38.5]
KC = [-196.9545, 39.9895]
LEG_DIR = (-0.88765141, -0.46051599)
K2 = [round(KC[0] + 2.0 * LEG_DIR[0], 4), round(KC[1] + 2.0 * LEG_DIR[1], 4)]
DB = {"brace": [0.7533, 0.6577], "rear stop": [0.9213, 0.3889]}
DC = {"brace": [0.7703, 0.6377], "rear stop": [0.9334, 0.3588]}

# Reference loads (N) from TENS-ROOT2, BAL-04, DRY-PAST, and p2_pick twin
TENS_LOADS = {
    "c_leg2_shot_E40": 1829.835,
    "b_shot_E40": 1708.440,
    "c_latched_E40": 804.816,
    "b_latched_E40": 753.320,
    "p2_pick_latched_E35": 493.5,
    "p2_pick_shot_E35": 1321.8,
    "p2_pick_dryfire_EA300_E35": 1704.5,
    "p2_pick_dryfire_EA1200_E35": 3787.1,
    "bal04_dryfire_EA300_E35": 1657.2,
    "bal04_dryfire_EA300_E40": 1894.0,
    "bal04_dryfire_EA1200_E35": 3689.5,
    "drypast_b_EA300_E35": 3443.0,
    "drypast_c_EA300_E35": 3487.0,
    "drypast_b_EA1200_E35": 7284.0,
}

# LimbClamp loads (N, clamp_N = both limbs; 1 LimbClamp carries 0.5 * clamp_N)
CLAMP_N_SHOT_E40 = 1985.0
CLAMP_N_REAR_E40 = 879.8
TIP_DIRS = {"brace": (83.237, 78.834, 114.644), "full draw": (371.057, 561.415, 672.957)}
X_EXIT_C, X_FAR_C = 19.0, 3.75


def clamp_split(kind: str = "brace") -> tuple[float, float, float]:
    V, N, F = TIP_DIRS[kind]
    v, n = 0.5 * V / F, 0.5 * N / F
    xe, xf = X_EXIT_C - BG.PIN_LOC[0], X_FAR_C - BG.PIN_LOC[0]
    Re = (-xf * v + (-BG.PIN_LOC[1]) * n) / (xe - xf)
    return Re, v - Re, n


def _box_loc(lo_loc, hi_loc, pad=0.05):
    corners = np.array(
        [[x, y, z] for x in (lo_loc[0], hi_loc[0]) for y in (lo_loc[1], hi_loc[1]) for z in (lo_loc[2], hi_loc[2])],
        float,
    )
    pts_B = BG.clamp_to_B(corners)
    return (pts_B.min(0) - pad).tolist(), (pts_B.max(0) + pad).tolist()


def _tensioner_selectors(knob, d_vec):
    d = np.asarray(d_vec, float) / np.linalg.norm(d_vec)
    bear_sel = {
        "ball": [knob[0] + 1.8 * d[0], knob[1] + 1.8 * d[1], 15.45, 2.8],
        "box": [[-220.0, 20.0, 14.0], [-180.0, 50.0, 16.9]],
        "tol": 0.02,
        "centroid": True,
    }
    top_sel = {
        "plane": ["z", 18.0], "normal": [0, 0, 1],
        "ball": [knob[0] + 4.8 * d[0], knob[1] + 4.8 * d[1], 18.0, 3.3],
        "tol": 0.02, "centroid": True,
    }
    bot_sel = {
        "plane": ["z", 12.9], "normal": [0, 0, -1],
        "ball": [knob[0] - 3.2 * d[0], knob[1] - 3.2 * d[1], 12.9, 3.2],
        "tol": 0.02, "centroid": True,
    }
    return d, bear_sel, top_sel, bot_sel


_ARM_CACHE: dict[tuple, float] = {}


def _tensioner_couple_arm(knob, d_vec) -> float:
    """Measure the exact d-lever arm between top flange (+d) and bottom washer (-d) patches on a fast 2D surface mesh."""
    key = (round(knob[0], 4), round(knob[1], 4), round(d_vec[0], 4), round(d_vec[1], 4))
    if key in _ARM_CACHE:
        return _ARM_CACHE[key]
    import gmsh
    d, _, top_sel, bot_sel = _tensioner_selectors(knob, d_vec)
    gmsh.initialize(interruptible=False)
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        BG.tensioner_half(gmsh)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 1.2)
        gmsh.option.setNumber("Mesh.MeshSizeMin", 0.5)
        gmsh.model.mesh.generate(2)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        _, _, ntags = gmsh.model.mesh.getElements(2, -1)
        order = np.argsort(tags)
        V = xyz.reshape(-1, 3)[order]
        F = np.searchsorted(tags[order], np.concatenate([t.reshape(-1, 3) for t in ntags]))
    finally:
        gmsh.finalize()
    P = V[F]
    xc = P.mean(1)
    cr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    area = 0.5 * np.linalg.norm(cr, axis=1)
    nrm = cr / np.maximum(2.0 * area[:, None], 1e-12)

    def sel_mask(s):
        m = np.abs(xc[:, 2] - s["plane"][1]) <= s["tol"]
        bl = s["ball"]
        m &= np.linalg.norm(xc - np.array(bl[:3]), axis=1) <= bl[3] + s["tol"]
        dn = np.array(s["normal"], float)
        m &= (nrm @ (dn / np.linalg.norm(dn))) > 0.5
        return m

    mt, mb = sel_mask(top_sel), sel_mask(bot_sel)
    if not (mt.any() and mb.any()):
        raise RuntimeError(f"Empty flange/washer selector for knob={knob}: top={mt.sum()}, bot={mb.sum()}")
    ct_t = (xc[mt] * area[mt, None]).sum(0) / area[mt].sum()
    ct_b = (xc[mb] * area[mb, None]).sum(0) / area[mb].sum()
    arm = float((ct_t[:2] - ct_b[:2]) @ d)
    _ARM_CACHE[key] = arm
    return arm


def tensioner_case(
    name: str,
    knob: list[float],
    d_vec: list[float],
    Ts_N: float,
    peak_in: dict | list,
    plastic: bool = False,
    converge: bool = True,
    h_peak: float = 0.15,
) -> dict:
    d, bear_sel, top_sel, bot_sel = _tensioner_selectors(knob, d_vec)
    arm = _tensioner_couple_arm(knob, d)
    F_couple = Ts_N * (20.0 - 15.45) / arm
    sym_sel = fe.plane("y", BG.TENS_Y_SYM, tol=0.02)
    clamp_sel = {"plane": ["y", 10.5], "box": [[-255.0, 10.4, 12.5], [-224.5, 10.6, 23.5]], "tol": 0.02}

    mat = (
        {"name": "7075-T6-ep", "E": 71700.0, "nu": 0.33, "Sy": 503.0, "plastic": [[503.0, 0.0], [572.0, 0.05]]}
        if plastic else "7075-T6"
    )
    h_base = 2.2 if plastic else 1.6
    fields = (
        [
            "Min(2.2, 0.75 + 0.35 * Sqrt(Max(0,-219.5-x,x+196.5)^2 + Max(0,9.0-y,y-22.0)^2))",
            f"Min(2.2, 1.0 + 0.35 * Max(0, Sqrt((x-({knob[0]}))^2+(y-({knob[1]}))^2)-8))",
        ]
        if plastic else [
            "Min(1.6, 0.6 + 0.3 * Sqrt(Max(0,-219.5-x,x+196.5)^2 + Max(0,9.0-y,y-22.0)^2))",
            f"Min(1.6, 0.8 + 0.3 * Max(0, Sqrt((x-({knob[0]}))^2+(y-({knob[1]}))^2)-8))",
        ]
    )
    return dict(
        name=name,
        geometry={"py": "docs.fe.crosscheck.bow_geom:tensioner_half"},
        material=mat,
        h=h_base,
        h_peak=h_peak,
        curvature=0,
        algo3d=10,
        fields=fields,
        fix=[fe.fix(sym_sel, "y"), fe.fix(clamp_sel, "xyz")],
        loads=[
            fe.force(bear_sel, [Ts_N * d[0], Ts_N * d[1], 0.0]),
            fe.force(top_sel, [0.0, 0.0, -F_couple]),
            fe.force(bot_sel, [0.0, 0.0, +F_couple]),
        ],
        peak_in=peak_in,
        allowable=503.0,
        converge=converge,
        nlgeom=plastic,
        first_inc=0.25 if plastic else 0.25,
    )


def _tens_regions(r, knob):
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    rk = np.hypot(X[:, 0] - knob[0], X[:, 1] - knob[1])
    regs = {
        "root": (X[:, 0] > -220.5) & (X[:, 0] < -196.5) & (X[:, 1] > 10.65) & (X[:, 1] < 21.0) & (rk > 4.5),
        "wing": (X[:, 1] >= 21.0) & (rk > 4.5),
        "bearing_zone": rk <= 4.5,
    }
    out = {}
    for k, m in regs.items():
        if m.any():
            i = int(np.argmax(np.where(m, vm, -1.0)))
            out[k] = dict(vm_MPa=round(float(vm[i]), 2), at_B=[round(float(v), 2) for v in X[i]])
    return out


def run_tensioner(where="winder"):
    cases = [
        (
            "c_leg2_shot_E40",
            K2,
            DC["brace"],
            TENS_LOADS["c_leg2_shot_E40"],
            # Exclude r<=4.5 bearing zone by selecting wing leg-end (x < -202.5) and root
            [{"box": [[-220.5, 10.65, 12.5], [-196.5, 21.0, 23.5]]},
             {"box": [[-220.0, 21.0, 12.5], [-202.8, 48.0, 18.5]]}],
            False,
            True,
        ),
        (
            "b_shot_E40",
            KB,
            DB["brace"],
            TENS_LOADS["b_shot_E40"],
            [{"box": [[-220.5, 10.65, 12.5], [-196.5, 21.0, 23.5]]},
             {"box": [[-190.0, 21.0, 12.5], [-182.0, 36.0, 18.5]]}],
            False,
            True,
        ),
        (
            "c_latched_E40",
            KC,
            DC["rear stop"],
            TENS_LOADS["c_latched_E40"],
            {"box": [[-220.5, 10.65, 12.5], [-196.5, 21.0, 23.5]]},
            False,
            True,
        ),
        (
            "c_leg2_dryfire_EA300_p2pick",
            K2,
            DC["brace"],
            TENS_LOADS["p2_pick_dryfire_EA300_E35"],
            [{"box": [[-220.5, 10.65, 12.5], [-196.5, 21.0, 23.5]]},
             {"box": [[-220.0, 21.0, 12.5], [-202.8, 48.0, 18.5]]}],
            False,
            True,
        ),
        (
            "c_leg2_dryfire_2300N_ep",
            K2,
            DC["brace"],
            2300.0,
            [{"box": [[-220.5, 10.65, 12.5], [-196.5, 21.0, 23.5]]},
             {"box": [[-220.0, 21.0, 12.5], [-202.8, 48.0, 18.5]]}],
            True,
            False,  # nonlinear EP solve inside [503, 572] MPa plastic hardening band (~548 MPa elastic; collapse onset ~2575-3209 N)
        ),
    ]
    out = {"step": "docs/fe/inputs/Tensioner.step", "material": "7075-T6 (Sy 503 MPa)", "cases": {}}
    for cname, knob, d_vec, load_N, peak_in, plastic, conv in cases:
        c = tensioner_case(f"febow_tens_{cname}", knob, d_vec, load_N, peak_in, plastic=plastic, converge=conv)
        if plastic:
            # Lean (~45k node) mesh with h=0.45 at converged root peak so EP nlgeom solves quickly on Winder
            c["refine"] = [
                {"at": [-217.39, 12.75, 17.86], "r": 1.2, "h": 0.45},
            ]
        for attempt in range(3):
            try:
                r = fe.solve(c, where=where)
                break
            except fe.FEError as exc:
                if attempt < 2 and ("stopped responding" in str(exc) or "ssh timed out" in str(exc)):
                    import time
                    time.sleep(15)
                    continue
                raise
        app = np.array(r["applied"], float)
        reac = np.array(r["reaction"], float)
        # Equilibrium check on loaded components (x, y) — note y has symmetry reaction
        eq_err_x_pct = 100.0 * abs(app[0] + reac[0]) / max(np.linalg.norm(app[:2]), 1e-6)
        eq_err_z_pct = 100.0 * abs(app[2] + reac[2]) / max(np.linalg.norm(app[:2]), 1e-6)
        out["cases"][cname] = {
            "fe_key": r["key"],
            "load_N": load_N,
            "knob_B": knob,
            "dir": d_vec,
            "linear": r["linear"],
            "n_nodes": r["n_nodes"],
            "n_elements": r["n_elements"],
            "h_at_peak": round(float(r["h_at_peak"]), 4),
            "peak_vm_MPa": round(float(r["peak_vm"]), 2),
            "peak_at_B": [round(float(v), 3) for v in r["peak_at"]],
            "u_503": round(float(r["u"]), 4),
            "margin_7075": round(503.0 / float(r["peak_vm"]), 3),
            "max_disp_mm": round(float(r["max_disp"]), 4),
            "converged": r["converged"],
            "change_pct": round(float(r["change_pct"]), 2) if r["change_pct"] is not None else None,
            "convergence": r["convergence"],
            "peaks_by_pass": r["peaks_by_pass"],
            "regions": _tens_regions(r, knob),
            "applied_N": [round(float(v), 3) for v in app],
            "reaction_N": [round(float(v), 3) for v in reac],
            "eq_err_x_pct": round(float(eq_err_x_pct), 4),
            "eq_err_z_pct": round(float(eq_err_z_pct), 4),
            "solve_s": round(float(r["solve_s"]), 1),
            "mem_GB": round(float(r["mem_GB"]), 2),
            "max_peeq": round(float(r.get("max_peeq", 0.0)), 5) if "max_peeq" in r else None,
        }
    c_shot = out["cases"]["c_leg2_shot_E40"]
    c_lat = out["cases"]["c_latched_E40"]
    k_shot = c_shot["peak_vm_MPa"] / c_shot["load_N"]
    k_lat = c_lat["peak_vm_MPa"] / c_lat["load_N"]
    out["derived_loads"] = {
        "E35_p2pick_latched": {"load_N": TENS_LOADS["p2_pick_latched_E35"], "vm_MPa": round(k_lat * TENS_LOADS["p2_pick_latched_E35"], 2), "margin_503": round(503.0 / (k_lat * TENS_LOADS["p2_pick_latched_E35"]), 3)},
        "E35_p2pick_shot_154gr": {"load_N": TENS_LOADS["p2_pick_shot_E35"], "vm_MPa": round(k_shot * TENS_LOADS["p2_pick_shot_E35"], 2), "margin_503": round(503.0 / (k_shot * TENS_LOADS["p2_pick_shot_E35"]), 3)},
        "E35_p2pick_dryfire_EA300": {"load_N": TENS_LOADS["p2_pick_dryfire_EA300_E35"], "vm_MPa": out["cases"]["c_leg2_dryfire_EA300_p2pick"]["peak_vm_MPa"], "margin_503": out["cases"]["c_leg2_dryfire_EA300_p2pick"]["margin_7075"]},
        "E35_p2pick_dryfire_EA1200": {"load_N": TENS_LOADS["p2_pick_dryfire_EA1200_E35"], "linear_vm_MPa": round(k_shot * TENS_LOADS["p2_pick_dryfire_EA1200_E35"], 2), "ep_collapse_fraction": 0.8474, "ep_collapse_load_N": 3209.0, "status": "FAILS (plastic hinge collapse above ~3209 N before 3787.1 N)"},
        "E35_drypast_b_EA300": {"load_N": TENS_LOADS["drypast_b_EA300_E35"], "linear_vm_MPa": round(k_shot * TENS_LOADS["drypast_b_EA300_E35"], 2), "status": "FAILS (yields/collapses past ~3209 N)"},
        "E35_drypast_c_EA300": {"load_N": TENS_LOADS["drypast_c_EA300_E35"], "linear_vm_MPa": round(k_shot * TENS_LOADS["drypast_c_EA300_E35"], 2), "status": "FAILS (yields/collapses past ~3209 N)"},
        "E35_drypast_b_EA1200": {"load_N": TENS_LOADS["drypast_b_EA1200_E35"], "linear_vm_MPa": round(k_shot * TENS_LOADS["drypast_b_EA1200_E35"], 2), "status": "FAILS (2.27x collapse load)"},
    }
    OUT_TENS.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Wrote", OUT_TENS)


def clamp_rigid_case(F_clamp: float = CLAMP_N_SHOT_E40, kind: str = "brace", converge: bool = True) -> dict:
    Re, Rf, n = clamp_split(kind)
    pin_B = BG.clamp_to_B([BG.PIN_LOC[0], BG.PIN_LOC[1], 0.0])
    z_axis_B = BG.clamp_vec_B([0.0, 0.0, 1.0]).tolist()
    # Loaded arc 0..135 deg in local frame: x_loc >= 10 - 0.7072*3.025, y_loc >= -7.743 - 0.01, z_loc -17..-9.1
    arc_sel = {
        **fe.cyl(pin_B, z_axis_B, BG.PIN_LOC[2], tol=0.04),
        "box": _box_loc([BG.PIN_LOC[0] - 0.7072 * BG.PIN_LOC[2] - 0.01, BG.PIN_LOC[1] - 0.01, -17.01],
                        [20.0, 0.0, -9.1], 0.1),
    }
    exit_sel = {"box": _box_loc([17.5, -3.3, -12.45], [20.0, -2.5, 14.5], 0.1),
                "normal": BG.clamp_vec_B([0, 1, 0]).tolist(), "centroid": True}
    far_sel = {"box": _box_loc([3.0, -2.57, -12.45], [4.5, -2.53, 14.5], 0.1),
               "normal": BG.clamp_vec_B([0, 1, 0]).tolist(), "centroid": True}
    floor_sel = {"box": _box_loc([2.98, -2.56, -15.0], [3.02, 2.56, 13.95], 0.1),
                 "normal": BG.clamp_vec_B([1, 0, 0]).tolist(), "centroid": True}

    p_blind_B = BG.clamp_to_B([12.1, -5.3, -9.0]).tolist()
    p_wall_B = BG.clamp_to_B([14.0, -4.0, 2.0]).tolist()
    p_pin_B = BG.clamp_to_B([10.0, -7.743, -13.0]).tolist()
    p_zstop_B = BG.clamp_to_B([19.5, -7.5, -17.0]).tolist()
    p_xstop_B = BG.clamp_to_B([10.0, 0.0, 22.58]).tolist()
    return dict(
        name="febow_clamp_rigid_e40",
        geometry={"py": "docs.fe.crosscheck.clamp_geom:limb_clamp_rigid"},
        material="7075-T6",
        h=1.0,
        h_peak=0.15,
        curvature=0,
        algo3d=10,
        refine=[
            {"at": p_wall_B, "r": 12.0, "h": 0.6},
            {"at": p_pin_B, "r": 5.0, "h": 0.6},
            {"at": p_blind_B, "r": 0.9, "h": 0.15 if converge else 0.25},
            {"at": p_zstop_B, "r": 1.0, "h": 0.45},
            {"at": p_xstop_B, "r": 1.0, "h": 0.45},
        ],
        fix=[
            fe.fix(arc_sel, "x", cyl=[pin_B.tolist(), z_axis_B]),
            fe.fix({"ball": p_zstop_B + [0.8], "centroid": True}, "z"),
            fe.fix(
                {"ball": p_xstop_B + [0.8], "centroid": True},
                "x",
                cyl=[BG.clamp_to_B([10.0 - 1000.0, 0.0, 22.58]).tolist(), z_axis_B],
            ),
        ],
        loads=[
            fe.force(exit_sel, BG.clamp_vec_B([0.0, -Re * F_clamp, 0.0]).tolist()),
            fe.force(far_sel, BG.clamp_vec_B([0.0, -Rf * F_clamp, 0.0]).tolist()),
            fe.force(floor_sel, BG.clamp_vec_B([-n * F_clamp, 0.0, 0.0]).tolist()),
        ],
        # Peak window = tension-side wall as a plate (z_loc -7..14.8, away from singular blind-end corner z=-9)
        peak_in={"box": _box_loc([4.0, -5.6, -7.0], [20.0, -2.5, 14.8], 0.01)},
        allowable=503.0,
        clamp_skip=0.0,
        converge=converge,
    )


def clamp_assembly_case(
    F_clamp: float = CLAMP_N_SHOT_E40,
    kind: str = "brace",
    converge: bool = True,
    h_blind: float = 0.14,
    h_base: float | None = None,
    h_wall: float = 0.65,
    name: str | None = None,
) -> dict:
    """Self-equilibrating 3-body assembly: 6X25 steel pin contact + bolted ExtLimbClamp (M3 ties) + split-face contact.

    100 % of the 992.5 N limb load passes through the 6X25 axle pin (no grounded LimbSeat); only a tiny rigid-body
    axial z-stop (< 1 N) prevents free axial drift along the frictionless pin.
    """
    Re, Rf, n = clamp_split(kind)
    pin_B = BG.clamp_to_B([BG.PIN_LOC[0], BG.PIN_LOC[1], 0.0])
    z_axis_B = BG.clamp_vec_B([0.0, 0.0, 1.0]).tolist()

    exit_sel = {"box": _box_loc([17.5, -3.3, -12.45], [20.0, -2.5, 14.5], 0.1),
                "normal": BG.clamp_vec_B([0, 1, 0]).tolist(), "body": 0, "centroid": True}
    far_sel = {"box": _box_loc([3.0, -2.57, -12.45], [4.5, -2.53, 14.5], 0.1),
               "normal": BG.clamp_vec_B([0, 1, 0]).tolist(), "body": 0, "centroid": True}
    floor_sel = {"box": _box_loc([2.98, -2.56, -15.0], [3.02, 2.56, 13.95], 0.1),
                 "normal": BG.clamp_vec_B([1, 0, 0]).tolist(), "body": 0, "centroid": True}

    bore_sel = {**fe.cyl(pin_B, z_axis_B, BG.PIN_LOC[2], tol=0.04),
                "box": _box_loc([6.5, -7.6, -17.01], [13.5, -4.6, -8.99], 0.1), "body": 0}
    pin_sel = {**fe.cyl(pin_B, z_axis_B, BG.PIN_LOC[2], tol=0.04), "body": 1}
    ext_bore = {**fe.cyl(pin_B, z_axis_B, BG.PIN_LOC[2], tol=0.04), "body": 2}

    split_0 = {"box": _box_loc([-0.05, -7.55, -17.05], [20.05, -7.45, -8.95], 0.02),
               "normal": BG.clamp_vec_B([0, -1, 0]).tolist(), "body": 0, "centroid": True}
    split_2 = {"box": _box_loc([-0.05, -7.55, -17.05], [20.05, -7.45, -8.95], 0.02),
               "normal": BG.clamp_vec_B([0, 1, 0]).tolist(), "body": 2, "centroid": True}

    m3_1_0 = {**fe.cyl(BG.clamp_to_B([3.493, -5.5, -13.0]), BG.clamp_vec_B([0, 1, 0]), 1.25, tol=0.04), "body": 0}
    m3_1_2 = {**fe.cyl(BG.clamp_to_B([3.493, -10.5, -13.0]), BG.clamp_vec_B([0, 1, 0]), 1.25, tol=0.04), "body": 2}
    m3_2_0 = {**fe.cyl(BG.clamp_to_B([16.507, -5.5, -13.0]), BG.clamp_vec_B([0, 1, 0]), 1.25, tol=0.04), "body": 0}
    m3_2_2 = {**fe.cyl(BG.clamp_to_B([16.507, -10.5, -13.0]), BG.clamp_vec_B([0, 1, 0]), 1.25, tol=0.04), "body": 2}

    pin_end_lo = {"box": _box_loc([6.5, -11.0, -17.02], [13.5, -4.5, -16.98], 0.05), "body": 1}
    pin_end_hi = {"box": _box_loc([6.5, -11.0, -9.12], [13.5, -4.5, -9.08], 0.05), "body": 1}

    p_wall_B = BG.clamp_to_B([14.0, -4.0, 2.0]).tolist()
    p_pin_B = BG.clamp_to_B([10.0, -7.743, -13.0]).tolist()
    p_blind_B = BG.clamp_to_B([12.1, -5.3, -9.0]).tolist()
    p_zstop_B = BG.clamp_to_B([19.5, -7.5, -17.0]).tolist()

    return dict(
        name=name or ("febow_clamp_assembly_e40" if converge else "febow_clamp_assembly_probe"),
        geometry={"py": "docs.fe.crosscheck.clamp_geom:limb_clamp_assembly"},
        material=["7075-T6", "steel", "7075-T6"],
        h=h_base if h_base is not None else (1.6 if converge else 1.8),
        h_peak=0.2,
        curvature=0,
        algo3d=10,
        refine=[
            {"at": p_wall_B, "r": 12.0, "h": h_wall},
            {"at": p_pin_B, "r": 5.5, "h": 0.75},
            {"at": p_blind_B, "r": 0.65 if h_blind <= 0.11 else 0.8, "h": h_blind},
            {"at": p_zstop_B, "r": 1.0, "h": 0.5},
        ],
        fix=[
            fe.fix(pin_end_lo, "xyz"),
            fe.fix(pin_end_hi, "xy"),
            fe.fix({"ball": p_zstop_B + [0.9], "body": 0, "centroid": True}, "z"),
        ],
        ties=[
            fe.tie(m3_1_0, m3_1_2, "xyz"),
            fe.tie(m3_2_0, m3_2_2, "xyz"),
        ],
        contacts=[
            fe.contact(bore_sel, pin_sel, mu=0.0, k=5 * 71700.0),
            fe.contact(ext_bore, pin_sel, mu=0.0, k=5 * 71700.0),
            fe.contact(split_0, split_2, mu=0.0, k=5 * 71700.0),
        ],
        loads=[
            fe.force(exit_sel, BG.clamp_vec_B([0.0, -Re * F_clamp, 0.0]).tolist()),
            fe.force(far_sel, BG.clamp_vec_B([0.0, -Rf * F_clamp, 0.0]).tolist()),
            fe.force(floor_sel, BG.clamp_vec_B([-n * F_clamp, 0.0, 0.0]).tolist()),
        ],
        first_inc=0.5,
        peak_in={"box": _box_loc([4.0, -5.6, -7.0], [20.0, -2.5, 14.8], 0.01), "body": 0},
        allowable=[503.0, 1300.0, 503.0],
        clamp_skip=0.0,
        converge=converge,
    )


def _solve_with_retry(case_dict: dict, where: str):
    for attempt in range(3):
        try:
            return fe.solve(case_dict, where=where)
        except fe.FEError as exc:
            if attempt < 2 and ("stopped responding" in str(exc) or "ssh timed out" in str(exc)):
                import time
                time.sleep(15)
                continue
            raise


def _clamp_regions(r) -> dict:
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    Xl = (X - BG.T_CLAMP) @ BG.R_CLAMP.T
    disp_0 = np.linalg.norm(f["disp"][nb == 0], axis=1)
    rp = np.hypot(Xl[:, 0] - BG.PIN_LOC[0], Xl[:, 1] + 7.743)
    regs = {
        "tension_wall_plate_z_gt_m7": (nb == 0) & (Xl[:, 1] < -2.5) & (Xl[:, 1] > -5.6) & (Xl[:, 0] > 4.0) & (Xl[:, 2] > -7.0) & (Xl[:, 2] < 14.8),
        "tension_wall_lower_edge_z_m9_to_14p8": (nb == 0) & (Xl[:, 1] < -2.5) & (Xl[:, 1] > -5.6) & (Xl[:, 0] > 4.0) & (Xl[:, 2] > -9.0) & (Xl[:, 2] < 14.8),
        "blind_end_pin_corner": (nb == 0) & (Xl[:, 2] > -9.6) & (Xl[:, 2] < -8.4) & (rp > 2.8) & (rp < 4.2),
        "tab_and_wall_root": (nb == 0) & (Xl[:, 2] <= -9.0) & (rp > 3.6),
        "end_wall_and_corners": (nb == 0) & (Xl[:, 0] < 4.0) & (Xl[:, 2] < 14.8),
        "slot_end_wall_pure": (nb == 0) & (Xl[:, 0] < 4.0) & (Xl[:, 1] > -3.5) & (Xl[:, 2] > -12.5) & (Xl[:, 2] < 14.8),
    }
    out = {"max_disp_clamp_mm": round(float(disp_0.max()), 4)}
    for k, m in regs.items():
        if m.any():
            i = int(np.argmax(np.where(m, vm, -1.0)))
            out[k] = dict(
                vm_MPa=round(float(vm[i]), 2),
                at_loc=[round(float(v), 2) for v in Xl[i]],
                at_B=[round(float(v), 2) for v in X[i]],
            )
    return out


def run_clamp(where="winder", probe_only=False):
    out = {"step": "docs/fe/inputs/LimbClamp.step", "load_N": CLAMP_N_SHOT_E40, "models": {}, "blind_end_corner_study": []}
    if probe_only:
        c = clamp_assembly_case(converge=False, h_blind=0.25, h_base=1.8, h_wall=0.85, name="febow_clamp_assy_probe")
        r = _solve_with_retry(c, where)
        app, reac = np.array(r["applied"]), np.array(r["reaction"])
        eq_pct = 100.0 * np.linalg.norm(app + reac) / max(np.linalg.norm(app), 1e-6)
        r_pin = np.array(r["reactions"]["FIX0"]) + np.array(r["reactions"]["FIX1"])
        pin_frac = 100.0 * np.linalg.norm(r_pin) / max(np.linalg.norm(app), 1e-6)
        regs = _clamp_regions(r)
        print(
            "PROBE:", r["key"], "disp:", regs["max_disp_clamp_mm"], "eq_err%:", round(eq_pct, 4),
            "pin_load%:", round(pin_frac, 3), "z_stop_N:", r["reactions"]["FIX2"][2],
            "plate_MPa:", regs["tension_wall_plate_z_gt_m7"]["vm_MPa"],
            "blind_MPa:", regs["blind_end_pin_corner"]["vm_MPa"],
        )
        return

    for label, c in [
        ("rigid_pin_baseline", clamp_rigid_case(converge=True)),
        ("assembly_contact", clamp_assembly_case(converge=True, h_blind=0.14, h_base=1.6, h_wall=0.65)),
    ]:
        r = _solve_with_retry(c, where)
        app, reac = np.array(r["applied"]), np.array(r["reaction"])
        eq_pct = 100.0 * np.linalg.norm(app + reac) / max(np.linalg.norm(app), 1e-6)
        regs = _clamp_regions(r)
        entry = {
            "fe_key": r["key"],
            "linear": r["linear"],
            "n_nodes": r["n_nodes"],
            "n_elements": r["n_elements"],
            "h_at_peak": round(float(r["h_at_peak"]), 4),
            "peak_vm_MPa": round(float(r["peak_vm"]), 2),
            "peak_at_B": [round(float(v), 3) for v in r["peak_at"]],
            "peak_at_loc": [round(float(v), 2) for v in ((np.array(r["peak_at"]) - BG.T_CLAMP) @ BG.R_CLAMP.T)],
            "u_503": round(float(r["u"]), 4),
            "margin_7075": round(503.0 / float(r["peak_vm"]), 3),
            "converged": r["converged"],
            "change_pct": round(float(r["change_pct"]), 2) if r["change_pct"] is not None else None,
            "convergence": r["convergence"],
            "peaks_by_pass": r["peaks_by_pass"],
            "regions": regs,
            "applied_N": [round(float(v), 3) for v in app],
            "reaction_N": [round(float(v), 3) for v in reac],
            "reactions_per_fix": r["reactions"],
            "eq_err_pct": round(float(eq_pct), 4),
            "peak_cpress_MPa": r.get("peak_cpress"),
            "max_penetration_mm": r.get("max_penetration"),
            "solve_s": round(float(r["solve_s"]), 1),
            "mem_GB": round(float(r["mem_GB"]), 2),
        }
        if label == "assembly_contact":
            r_pin = np.array(r["reactions"]["FIX0"]) + np.array(r["reactions"]["FIX1"])
            r_pin_loc = r_pin @ BG.R_CLAMP.T
            entry["pin_reaction_N"] = [round(float(v), 3) for v in r_pin]
            entry["pin_reaction_loc_N"] = [round(float(v), 3) for v in r_pin_loc]
            entry["pin_load_fraction_pct"] = round(float(100.0 * np.linalg.norm(r_pin) / max(np.linalg.norm(app), 1e-6)), 3)
            entry["z_stop_reaction_N"] = [round(float(v), 4) for v in r["reactions"]["FIX2"]]
        out["models"][label] = entry

    # Blind-end bore corner mesh refinement study (only finished Winder solves recorded)
    assy = out["models"]["assembly_contact"]
    corner_runs = []
    for h_b, c_b in [
        (0.25, clamp_assembly_case(converge=False, h_blind=0.25, h_base=1.8, h_wall=0.85, name="febow_clamp_assy_probe")),
        (0.14, None),
        (0.09, clamp_assembly_case(converge=False, h_blind=0.09, h_base=1.9, h_wall=0.9, name="febow_clamp_assy_h009")),
    ]:
        if c_b is None:
            corner_runs.append({
                "h_blind_mm": h_b,
                "fe_key": assy["fe_key"],
                "n_nodes": assy["n_nodes"],
                "blind_end_vm_MPa": assy["regions"]["blind_end_pin_corner"]["vm_MPa"],
                "at_loc": assy["regions"]["blind_end_pin_corner"]["at_loc"],
                "at_B": assy["regions"]["blind_end_pin_corner"]["at_B"],
                "eq_err_pct": assy["eq_err_pct"],
                "pin_load_fraction_pct": assy["pin_load_fraction_pct"],
                "solve_s": assy["solve_s"],
                "mem_GB": assy["mem_GB"],
            })
            continue
        rb = _solve_with_retry(c_b, where)
        app_b, reac_b = np.array(rb["applied"]), np.array(rb["reaction"])
        eq_b = 100.0 * np.linalg.norm(app_b + reac_b) / max(np.linalg.norm(app_b), 1e-6)
        r_pin_b = np.array(rb["reactions"]["FIX0"]) + np.array(rb["reactions"]["FIX1"])
        pin_frac_b = 100.0 * np.linalg.norm(r_pin_b) / max(np.linalg.norm(app_b), 1e-6)
        reg_b = _clamp_regions(rb)
        bc = reg_b["blind_end_pin_corner"]
        corner_runs.append({
            "h_blind_mm": h_b,
            "fe_key": rb["key"],
            "n_nodes": rb["n_nodes"],
            "blind_end_vm_MPa": bc["vm_MPa"],
            "at_loc": bc["at_loc"],
            "at_B": bc["at_B"],
            "eq_err_pct": round(float(eq_b), 4),
            "pin_load_fraction_pct": round(float(pin_frac_b), 3),
            "solve_s": round(float(rb["solve_s"]), 1),
            "mem_GB": round(float(rb["mem_GB"]), 2),
        })
    out["blind_end_corner_study"] = corner_runs

    OUT_CLAMP.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Wrote", OUT_CLAMP)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    where = sys.argv[2] if len(sys.argv) > 2 else "winder"
    if mode in ("tensioner", "all"):
        run_tensioner(where=where)
    if mode == "clamp_probe":
        run_clamp(where=where, probe_only=True)
    if mode in ("clamp", "all"):
        run_clamp(where=where, probe_only=False)
