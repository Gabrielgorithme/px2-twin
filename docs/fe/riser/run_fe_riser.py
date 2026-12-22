"""FE-RISER runner: CalculiX (tools/fe, Winder) on the parts that hold the limb roots.

Stage 'ret': the CylLimbRetainer posts (Top#1 upper-left, Bottom#1 lower-left, Top#2: a second Top retainer the
12-05 CAD also places in the lower-left slot, see the handoff), meshed from the closed twin GLB solids, 6061-T6.
Each retainer is held where it sits in the riser (flange seat face, flange rim, boss: bonded to a rigid riser,
assumed) and loaded by the limb's crown reaction (docs/fe/riser/loads.py) on the crown face along the contact line
at the sim's contact abscissa, over the limb's z band (straight part of the post: the limb edge clears the R~1.5
post-root fillet, assumed). Right-side parts are the y-mirror (checked in register_fields.py).

Results: docs/fe/riser/results.json (checkpoint scratch/fe_riser_ckpt.json). Run:
  python docs/fe/riser/run_fe_riser.py --stage ret
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from px2_twin.core.allowables import SY_7075_MPA  # noqa: E402
from tools import fe  # noqa: E402
from docs.fe.riser.loads import B, N0, Z_LOWER, Z_UPPER, load_cases  # noqa: E402

OUT = Path(__file__).resolve().parent / "results.json"
CKPT = REPO / "scratch" / "fe_riser_ckpt.json"
AX = B(15.3429, -7.0)  # post axis (the M5x50 axis in the CAD: (-269.80, 69.95))
Z = [0.0, 0.0, 1.0]
ALLOW_6061 = 276.0
# FE-RISER-MAT: the riser bodies (RiserLeft#1, RiserRight#1) are 7075-T6 (Gabriel 12-09: "In this case I'll make it
# 7075"; CAD material to change at the next CAD pass). The solves keep their 6061-T6 case dicts (material and
# allowable are part of the cache key: changing them would re-solve the same stresses); every riser-body record is
# re-quoted at Sy 460 MPa (503 before ALLOWABLE-7075) by requote_riser_bodies (stage 'mat7075'). Stiffness effect of E 68.9 -> 71.7 GPa on the
# riser bodies alone: stresses move 0 to +4.1 % (bound), inside the 5 % two-density band; see the FE-RISER-MAT handoff.
ALLOW_7075 = SY_7075_MPA
RISER_BODY_MATERIAL = ("7075-T6 Sy 460 MPa (Gabriel 12-09: 'In this case I'll make it 7075'; CAD material to change "
                       "at the next CAD pass); solved with E 68.9 GPa (6061-T6 case dict), E 71.7 GPa moves the "
                       "riser-body stresses by 0 to +4.1 % (FE-RISER-MAT)")
RISER_BODIES = ("RiserLeft#1", "RiserRight#1")


def is_riser_body(part: str) -> bool:
    """Records quoted on a riser body (RiserLeft#1, its submodels and rear-corner check, RiserRight#1)."""
    return any(part == b or part.startswith(b + " ") for b in RISER_BODIES)


def requote_riser_bodies(res: dict) -> int:
    """Re-quote every riser-body record of results.json at the 7075-T6 allowable: u = peak_vm / 460, the 6061-T6
    value kept as u_6061 (history). No solve; idempotent. Returns the number of records changed."""
    n = 0
    for c in res["cases"].values():
        if not is_riser_body(c["part"]):
            continue
        if "u_6061" not in c:
            c["u_6061"] = c["u"]
        u = c["peak_vm"] / ALLOW_7075
        if c.get("u") != u or c.get("allowable_MPa") != ALLOW_7075:
            n += 1
        c.update(u=u, allowable_MPa=ALLOW_7075, material=RISER_BODY_MATERIAL)
    return n

# retainer layouts (z of the faces read from the twin GLB: seat face, flange top, boss end, straight post band)
RET = {
    "TopCylLimbRetainer#1": dict(seat=25.9, seat_n=-1.0, flange=(25.9, 29.9), boss=(24.65, 25.9), boss_end=24.65,
                                 post=(33.0, Z_UPPER[1]), root=(29.85, 32.4), corner_z=29.9, limb=Z_UPPER),
    "BottomCylLimbRetainer#1": dict(seat=20.9, seat_n=1.0, flange=(16.9, 20.9), boss=(20.9, 22.15), boss_end=22.15,
                                    post=(Z_LOWER[0], 13.8), root=(14.4, 16.95), corner_z=16.9, limb=Z_LOWER),
    "TopCylLimbRetainer#2": dict(seat=20.9, seat_n=1.0, flange=(16.9, 20.9), boss=(20.9, 22.15), boss_end=22.15,
                                 post=(Z_LOWER[0], 13.8), root=(14.4, 16.95), corner_z=16.9, limb=Z_LOWER),
}


def _ret_fix(g: dict) -> list:
    z0, z1 = g["flange"]
    b0, b1 = g["boss"]
    return [
        fe.fix({"plane": ["z", g["seat"]], "normal": [0, 0, g["seat_n"]], "tol": 0.03}),
        fe.fix({"cyl": [AX, Z, 12.35], "tol": 0.08, "box": [[-400, -200, z0 - 0.01], [-200, 200, z1 + 0.01]]}),
        fe.fix({"cyl": [AX, Z, 4.85], "tol": 0.08, "box": [[-400, -200, b0 - 0.01], [-200, 200, b1 + 0.01]]}),
        fe.fix({"plane": ["z", g["boss_end"]], "tol": 0.03}),
    ]


# screw-head relief cuts through the post-root blend (three M3x16 flange screws at -165, -75, +15 deg about the post
# axis in B; GLB radial profile r 5.0 down to the flange face, i.e. no fillet): sharp inside corners, never quoted
RELIEF_DEG = (-165.0, -75.0, 15.0)


def ret_not_converged(part: str, lc: dict | None = None) -> list[dict]:
    g = RET[part]
    out = []
    if lc is not None:  # the end of the assumed uniform line load next to the post-root blend
        zc = g["post"][0] if g["seat_n"] < 0 else g["post"][1]
        out.append(dict(where="end of the crown line load next to the post-root blend (load model, not geometry)",
                        at_B=B(lc["crown_s"], -2.15, zc), radius_mm=1.5,
                        note="the uniform line load stops here (limb edge assumed to clear the R~2 root blend): "
                             "Top#1 latched 133.0 MPa at 0.66 mm from it, +9.9 % on refinement; depends on how the "
                             "limb edge actually bears, never quoted as a stress"))
    for a in RELIEF_DEG:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(dict(where=f"post root at the M3 screw-head relief cut ({a:+.0f} deg about the post axis)",
                        at_B=[AX[0] + 5.0 * ca, AX[1] + 5.0 * sa, g["corner_z"]], radius_mm=2.0,
                        note="sharp inside corner where the relief cut meets the flange face (no fillet in the CAD); "
                             "grows with refinement; on the -75 deg cut (-n side) always in compression"))
    return out


def retainer_case(part: str, lc: dict, h: float = 1.0) -> dict:
    g = RET[part]
    crown = B(lc["crown_s"], -2.15)
    F = [-N0[0] * lc["crown_N"], -N0[1] * lc["crown_N"], 0.0]
    p0, p1 = g["post"]
    patch = {"cyl": [crown, Z, 0.0], "tol": 1.2, "normal": list(N0), "centroid": True,
             "box": [[-400, -200, p0 + 1.2], [-200, 200, p1 - 1.2]]}  # tol 1.2 inflates the box back to p0..p1
    z0, z1 = g["root"]
    tc = B(15.3429, -7.0 + 5.6)  # post-root blend on the tension (+n) side
    nm = part.split("#")[0].replace("CylLimbRetainer", "Ret") + part.split("#")[1]
    return dict(
        name=f"riser_{nm}_{lc['name']}",
        # the 12-05_b STEP (true R~2 root blend): the faceted twin GLB blend did not converge (+7.7 % at h 0.09)
        geometry=str(REPO / "docs" / "fe" / "inputs" / "riser" / (part.replace("#", "_") + ".step")),
        material="6061-T6",
        fix=_ret_fix(g),
        loads=[fe.force(patch, F)],
        h=h,
        refine=[{"at": [tc[0], tc[1], 0.5 * (z0 + z1)], "r": 3.0, "h": 0.3}],
        peak_in={"box": [[tc[0] - 3.2, tc[1] - 3.2, z0], [tc[0] + 3.2, tc[1] + 3.2, z1]]},
        not_converged=ret_not_converged(part, lc),
        second_order_linear=1,  # straight-edged C3D10: gmsh ScaledJac fails on the STEP's tangent blends (as FE-CAM)
        high_order_optimize=0,
        allowable=ALLOW_6061,
    )


# ---------------------------------------------------------------------------------------------- limb holders
INPUTS = REPO / "docs" / "fe" / "inputs" / "riser"
T0 = [math.cos(math.radians(15.0)), math.sin(math.radians(15.0)), 0.0]
BIG = 1.0e5  # a plane of the rotated limb frame, selected as a cylinder of huge radius (flatness error < 0.02 mm)


def nplane(n_val: float, tol: float = 0.05, **kw) -> dict:
    """Faces on the plane n = n_val of the left-limb root frame."""
    return {"cyl": [B(0.0, n_val - BIG), Z, BIG], "tol": tol, **kw}


def splane(s_val: float, tol: float = 0.05, **kw) -> dict:
    return {"cyl": [B(s_val - BIG, 0.0), Z, BIG], "tol": tol, **kw}


def zbox(z0: float, z1: float) -> list:
    return [[-400.0, -200.0, z0], [-200.0, 200.0, z1]]


NEG_N = [-N0[0], -N0[1], 0.0]
NEG_T = [-T0[0], -T0[1], 0.0]


def rear_holder_case(lc: dict, h: float = 1.2) -> dict:
    """RearLimbHolder#1 (12-05_b STEP): both left limbs' rear reaction on the flats (n 2.5) and their axial push on the
    butt face (s -58); held on the riser edge face (n 4.0) and under the three M4x8 heads (counterbore floors n 6.5):
    bonded, i.e. the preloaded M4 joint does not open or slip (assumed; checked against the screw loads)."""
    R, P = lc["rear_N"], lc["axial_N"]
    loads = []
    for z0, z1 in ((32.5, 56.6), (-9.8, 14.3)):  # upper / lower flat
        loads.append(fe.force(nplane(2.5, normal=NEG_N, box=zbox(z0, z1)), [N0[0] * R, N0[1] * R, 0.0]))
    for z0, z1 in ((30.0, 56.6), (-9.8, 16.8)):  # butt face over each limb's z band
        loads.append(fe.force(splane(-58.0, normal=T0, box=zbox(z0, z1)), [NEG_T[0] * P, NEG_T[1] * P, 0.0]))
    return dict(
        name=f"riser_RearHolder1_{lc['name']}",
        geometry=str(INPUTS / "RearLimbHolder_1.step"),
        material="6061-T6",
        fix=[fe.fix(nplane(4.0, normal=NEG_N, box=zbox(16.7, 30.1))),
             fe.fix(nplane(6.5, normal=list(N0), box=zbox(19.0, 27.8)))],
        loads=loads,
        h=h,
        allowable=ALLOW_6061,
        # the slot-top inside corner next to the butt lip governs; with the larger butt push the peak moves along
        # it and the automatic ball missed it once (shot: fake-convergence guard), so lock it here
        # (latched: both slot corners locked after its first run hit the guard at the upper one on a re-mesh)
        **({"refine": [{"at": [-342.7, 55.8, 29.0], "r": 2.5, "h": 0.3}, {"at": [-342.7, 55.8, 18.0], "r": 2.5, "h": 0.3}],
            "h_peak": 0.15} if lc["name"].startswith("latched") else
           {"refine": [{"at": [-342.7, 55.8, 29.0], "r": 2.5, "h": 0.3}], "h_peak": 0.15}),
    )


def front_holder_case(lc: dict, cushion_N: float, h: float = 0.8) -> dict:
    """FrontLimbHolder#1 (12-05_b STEP): the LimbCushion (TPU) reaction on its two seats (n 9.5, s 8.4..15.4), pushing
    +n; held on the riser edge face (n 10.0) and under the two M4x8 heads on the outer face (n 12.5): bonded (assumed)."""
    loads = [fe.force(nplane(9.5, normal=NEG_N, box=zbox(z0, z1)), [N0[0] * cushion_N, N0[1] * cushion_N, 0.0])
             for z0, z1 in ((33.2, 48.4), (-1.6, 13.6))]
    heads = [fe.fix({"cyl": [B(s_c, 12.5, 23.4), list(N0), 2.05], "tol": 1.45, **{"box": zbox(19.0, 27.8)},
                     "normal": list(N0)}) for s_c in (7.93, 15.93)]
    return dict(
        name=f"riser_FrontHolder1_{lc['name']}",
        geometry=str(INPUTS / "FrontLimbHolder_1.step"),
        material="6061-T6",
        fix=[fe.fix(nplane(10.0, normal=NEG_N, box=zbox(16.7, 30.1)))] + heads,
        loads=loads,
        h=h,
        allowable=ALLOW_6061,
        # the two 3 mm arms that carry the cushions are cantilevers from the slot: lock their roots (z 30.05 / 16.75)
        # along the whole width (the automatic ball did not refine there on the first run)
        # session 2: the arm roots at h 0.45 (h 0.3 everywhere passed the 2.8 GB meshing limit with the new balls)
        refine=[{"at": B(s_, 11.0, z_), "r": 2.2, "h": 0.45} for z_ in (30.3, 16.5) for s_ in (4.4, 7.4, 10.4, 13.4,
                                                                                             16.4, 19.4)]
        # session 2: with the seat-step corners masked, the peak is on the outer face (n 12.5) at the arm level,
        # between the two M4 heads (s ~11); pass A had found it elsewhere, so it was never refined: lock it, both arms
        + [{"at": B(s_, 12.5, z_), "r": 2.0, "h": 0.3} for z_ in (30.1, 16.7) for s_ in (9.1, 11.1, 13.1)],
        h_peak=0.15,
        not_converged=front_not_converged(),
    )


def front_holder_fine_case(lc: dict, cushion_N: float) -> dict:
    """The outer-face line (n 12.5, z 30.1 and 16.7) where the peak wanders between near-equal points (154-157 MPa at
    s 8.6-11.1 in every mesh, so the automatic peak ball misses it): one mesh with the whole line at h 0.15, compared
    with the h 0.3 solve by fe.check_convergence at the fine peak (two explicit solves, CALCULIX.md)."""
    c = front_holder_case(lc, cushion_N)
    c["name"] = c["name"].replace("FrontHolder1", "FrontHolder1Fine")
    # the upper arm line only (every peak so far, 154-157 MPa, sat there; the lower one is its mirror about the
    # holder's mid-plane): 14 balls on both lines passed the 2.8 GB meshing limit
    c["refine"] = list(c["refine"]) + [{"at": B(s_, 12.5, 30.1), "r": 1.2, "h": 0.15} for s_ in (7.6, 9.1, 10.6, 12.1)]
    c["converge"] = False
    return c


def front_not_converged() -> list[dict]:
    """The two seat-step inside corners of the FrontLimbHolder (STEP edges at n 9.5, z 13.6 and 33.2, s 3.43..20.43):
    the seat face meets the step face at 90 deg with no fillet in the CAD, and the cushion load patch ends on the same
    edge. Session 1: 236 MPa there, +24.3 % on refinement. A chain of balls along each edge; the arm roots (z 16.75 /
    30.05, n 10.0) are 3.2 mm away and stay in the peak search."""
    out = []
    for z_ in (13.6, 33.2):
        for s_ in (3.43, 5.13, 6.83, 8.53, 10.23, 11.93, 13.63, 15.33, 17.03, 18.73, 20.43):
            out.append(dict(where=f"seat-step inside corner (n 9.5, z {z_}) at s {s_:.2f}", at_B=B(s_, 9.5, z_),
                            radius_mm=1.2,
                            note="sharp 90 deg inside corner (no fillet in the CAD) where the loaded cushion seat ends; "
                                 "grows with refinement (+24 % in session 1); never quoted as a stress"))
    return out


# ---------------------------------------------------------------------------------------------- right-side parts
# The right half of the riser is the y-mirror of the left half shifted 0.10 mm further in -y (twin node boxes:
# retainers y 57.62..82.28 left, -82.38..-57.72 right; FrontLimbHolder 81.84..90.10 / -90.20..-81.94). Each right part
# is solved on its own STEP solid with the left case mirrored: y -> -y - RIGHT_DY.
RIGHT_DY = 0.10
RIGHT_OF = {"TopCylLimbRetainer#3": "TopCylLimbRetainer#1", "BottomCylLimbRetainer#2": "BottomCylLimbRetainer#1",
            "RearLimbHolder#2": "RearLimbHolder#1", "FrontLimbHolder#2": "FrontLimbHolder#1"}


def _mp(p):
    return [p[0], -p[1] - RIGHT_DY, p[2]]


def _mv(v):
    return [v[0], -v[1], v[2]]


def _msel(sel: dict) -> dict:
    out = dict(sel)
    if "cyl" in sel:
        out["cyl"] = [_mp(sel["cyl"][0]), _mv(sel["cyl"][1]), sel["cyl"][2]]
    if "box" in sel:
        lo, hi = sel["box"]
        out["box"] = [[lo[0], -hi[1] - RIGHT_DY, lo[2]], [hi[0], -lo[1] - RIGHT_DY, hi[2]]]
    if "normal" in sel:
        out["normal"] = _mv(sel["normal"])
    if "plane" in sel:
        assert sel["plane"][0] == "z", "only z planes are mirror-invariant"
    return out


def mirror_case(case: dict, right_part: str) -> dict:
    """The left case mirrored onto the right part's own STEP solid."""
    c = dict(case)
    left = RIGHT_OF[right_part]
    c["geometry"] = str(INPUTS / (right_part.replace("#", "_") + ".step"))
    c["name"] = case["name"].replace(left.split("#")[0].replace("CylLimbRetainer", "Ret").replace("LimbHolder", "Holder")
                                     + left.split("#")[1],
                                     right_part.split("#")[0].replace("CylLimbRetainer", "Ret").replace("LimbHolder", "Holder")
                                     + right_part.split("#")[1])
    assert c["name"] != case["name"], c["name"]
    c["fix"] = [dict(f, on=_msel(f["on"])) for f in case["fix"]]
    c["loads"] = [dict(ld, on=_msel(ld["on"]), force=_mv(ld["force"])) for ld in case["loads"]]
    if case.get("refine"):
        c["refine"] = [dict(r, at=_mp(r["at"])) for r in case["refine"]]
    if case.get("peak_in"):
        c["peak_in"] = _msel(case["peak_in"])
    if case.get("not_converged"):
        c["not_converged"] = [dict(n, at_B=_mp(n["at_B"])) for n in case["not_converged"]]
    return c


# session 4: Winder is away (coordinator 12-09 07:00); PX2_FE_WHERE=local runs on the MSI (a local solve has its own cache key)
WHERE = __import__("os").environ.get("PX2_FE_WHERE", "winder")
# FE-RISER2 session 5: the client wait includes the Winder queue (pass 1 came back 11 s after a 3720 s wait);
# PX2_FE_TIMEOUT raises it without changing the cache key (the timeout is not part of the case)
TIMEOUT_S = float(__import__("os").environ.get("PX2_FE_TIMEOUT", "3600"))


def solve_retry(slot: str, case: dict, tries: int = 5):
    """checkpoint_solve with a retry when the shared Winder runner reports Winder unreachable (seen twice on 12-09)."""
    import time
    for k in range(tries):
        try:
            return fe.checkpoint_solve(CKPT, slot, case, post_fn=post_spots, where=WHERE, timeout_s=TIMEOUT_S)
        except fe.FEError as e:
            if "unreachable" not in str(e) or k == tries - 1:
                raise
            print(f"[retry {k + 1}] {e}", flush=True)
            time.sleep(90)


def post_spots(r) -> dict:
    ra = r.get("reaction_audit") or {}
    up = r.get("unmasked_peak") or {}
    return dict(peak_vm=r["peak_vm"], peak_at=r["peak_at"], u=r["u"], converged=r["converged"],
                change_pct=r.get("change_pct"), eq_err_pct=ra.get("equilibrium_error_pct"),
                eq_ok=ra.get("equilibrium_ok"), unmasked=dict(vm=up.get("vm"), at=up.get("at")))


RET_RUNS = (("TopCylLimbRetainer#1", "latched_E40"), ("BottomCylLimbRetainer#1", "latched_E40"),
            ("TopCylLimbRetainer#2", "latched_E40"), ("TopCylLimbRetainer#1", "brace_E40"),
            ("BottomCylLimbRetainer#1", "brace_E40"))


def run_ret(runs=RET_RUNS) -> dict:
    lcs = load_cases()
    out = {}
    for part, st in runs:
        if True:
            c = retainer_case(part, lcs[st])
            slot = c["name"]
            print(f"--- {slot}", flush=True)
            r = solve_retry(slot, c)
            out[slot] = dict(part=part, state=st, fe_key=r["key"], load=lcs[st], **post_spots(r),
                             reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
            del r
            gc.collect()
    return out


CUSHION_NOMINAL = dict(N=398.7, source="docs/strings/clamp_edge_pick_results.json results.asis_tpu50w5_E35.states.full "
                       "cushion_R_N_per_limb (TPU 95A E 50 MPa nominal, assumed; draw_force root option)")


def run_hold() -> dict:
    lcs = load_cases()
    out = {}
    jobs = [(rear_holder_case(lcs[st]), "RearLimbHolder#1", st, None)
            for st in ("latched_E40", "shot_154gr_E40", "dry_fire_EA300_E40")]
    jobs.append((front_holder_case(lcs["latched_E40"], CUSHION_NOMINAL["N"]), "FrontLimbHolder#1", "latched_E40",
                 CUSHION_NOMINAL))
    for c, part, st, extra in jobs:
        slot = c["name"]
        print(f"--- {slot}", flush=True)
        r = solve_retry(slot, c)
        out[slot] = dict(part=part, state=st, fe_key=r["key"], load=lcs[st], cushion=extra, **post_spots(r),
                         reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
        del r
        gc.collect()
    return out


# ---------------------------------------------------------------------------------------------- riser model
ASSEMBLY_LEFT = INPUTS / "RiserLeft_assembly.step"
RISER_SEAT_BODY = fe.fix({"plane": ["z", 23.0], "normal": [0, 0, -1], "tol": 0.03,
                          "box": [[-306.2, 0.0, 22.9], [-235.5, 17.8, 23.1]]})
RISER_SEAT_CLAMP = fe.fix({"plane": ["z", 27.0], "normal": [0, 0, 1], "tol": 0.03,
                           "box": [[-305.7, 0.0, 26.9], [-241.8, 18.5, 27.1]]})
HOLDER_X = (-347.0, -313.0)  # RearLimbHolder#1 box x -345.9..-314.5: its load faces only, never the riser's


def _web_ring_peak() -> list:
    """Peak search on the riser itself around the retainer pocket: the web between the two seats (z 22.2..24.6, the
    bosses excluded) and the pocket wall ring r 12.6..16.8 about the post axis over the riser thickness."""
    return [{"box": [[AX[0] - 12.4, AX[1] - 12.4, 22.2], [AX[0] + 12.4, AX[1] + 12.4, 24.6]]},
            {"cyl": [AX, Z, 14.7], "tol": 2.1, "box": [[-400.0, -200.0, 19.1], [-200.0, 200.0, 27.8]]}]


def riser_not_converged() -> list[dict]:
    """Edges of the bonded (fused) interfaces: the retainer flange's outer edge on the pocket floor (r 12.35 on the
    r 12.5 pocket, z 25.9 upper, 20.9 lower): a sharp re-entrant corner of the bonded-joint model, never quoted."""
    out = []
    for z_ in (25.9, 20.9):
        for k in range(12):
            a = math.radians(30.0 * k)
            out.append(dict(where=f"retainer flange edge on the pocket floor (z {z_}, {30 * k} deg)",
                            at_B=[AX[0] + 12.4 * math.cos(a), AX[1] + 12.4 * math.sin(a), z_], radius_mm=1.0,
                            note="edge of the bonded seat (preloaded joint modelled as fused): support-model corner"))
    return out


def riser_case(lc: dict, h: float = 1.5) -> dict:
    """RiserLeft#1 with the parts screwed to it fused on their shared faces (docs/fe/riser/geom.py fuse_left), held
    bonded on its body seat (z 23, under the four M4x18 and the M4x12 countersunk) and under the RiserClamp (z 27):
    preloaded joints, no slip (assumed). Loaded by the same limb tractions as the part models: crown line load on the
    upper (TopCylLimbRetainer#1) and lower (BottomCylLimbRetainer#1) retainer, rear flats and butt push on the
    RearLimbHolder; no cushion (default root model)."""
    ret_u = retainer_case("TopCylLimbRetainer#1", lc)
    ret_l = retainer_case("BottomCylLimbRetainer#1", lc)
    rh = rear_holder_case(lc)
    loads = list(ret_u["loads"]) + list(ret_l["loads"])
    for ld in rh["loads"]:
        on = dict(ld["on"])
        lo, hi = on["box"]
        on["box"] = [[HOLDER_X[0], lo[1], lo[2]], [HOLDER_X[1], hi[1], hi[2]]]
        loads.append(dict(ld, on=on))
    return dict(
        name=f"riser_RiserLeftAsm_{lc['name']}",
        geometry=str(ASSEMBLY_LEFT),
        material="6061-T6",
        fix=[RISER_SEAT_BODY, RISER_SEAT_CLAMP],
        loads=loads,
        h=h,
        refine=[{"at": [AX[0], AX[1], 23.4], "r": 15.0, "h": 0.8}],
        peak_in=_web_ring_peak(),
        not_converged=riser_not_converged(),
        second_order_linear=1,
        high_order_optimize=0,
        allowable=ALLOW_6061,
    )


RISER_REAR_CORNERS = ([-342.2, 56.75, 28.34], [-342.2, 56.75, 18.46])


def riser_rear_corner_case(lc: dict) -> dict:
    """Session 2: the latched riser model read 369 MPa at the riser's rear end (s -58, n -1.0, the ends of the
    R~1.8 slot face z 18.3..28.5 next to the rear holder's butt lip), outside the pocket peak window. Same model, the
    peak read there with the two corners locked at h 0.3: does it converge or grow (a sharp corner)?"""
    c = riser_case(lc)
    c["name"] = f"riser_RiserLeftAsmRear_{lc['name']}"
    c["refine"] = list(c["refine"]) + [{"at": p, "r": 2.0, "h": 0.3} for p in RISER_REAR_CORNERS]
    c["peak_in"] = [{"ball": [*p, 2.5]} for p in RISER_REAR_CORNERS]
    c["h_peak"] = 0.15
    return c


def riser_rear_not_converged() -> list[dict]:
    """Session 2 result of riser_rear_corner_case: 369 -> 984 MPa (+42 % from local h 0.3 to 0.15): singular. The
    ends of the R~1.8 slot face at the riser's rear end, where the fused RearLimbHolder's butt lip sits (s -58)."""
    return [dict(where=f"riser rear end, corner of the R~1.8 slot face next to the rear holder's butt lip (z {p[2]})",
                 at_B=p, radius_mm=2.0,
                 note="sharp corner of the riser at the bonded (fused) rear-holder interface: 369 MPa at h 1.5, 984 MPa "
                      "at h 0.15 (+42 % per halving, riser_RiserLeftAsmRear_latched_E40); never quoted")
            for p in RISER_REAR_CORNERS]


RISER_RUNS = ("latched_E40", "shot_154gr_E40", "dry_fire_EA300_E40")


def run_riser(runs=RISER_RUNS) -> dict:
    lcs = load_cases()
    out = {}
    for st in runs:
        c = riser_case(lcs[st])
        slot = c["name"]
        print(f"--- {slot}", flush=True)
        r = solve_retry(slot, c)
        out[slot] = dict(part="RiserLeft#1", state=st, fe_key=r["key"], load=lcs[st], **post_spots(r),
                         reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
        del r
        gc.collect()
    return out


RIGHT_RUNS = (("FrontLimbHolder#2", "latched_E40"), ("TopCylLimbRetainer#3", "latched_E40"),
              ("BottomCylLimbRetainer#2", "latched_E40"), ("RearLimbHolder#2", "latched_E40"),
              ("RearLimbHolder#2", "shot_154gr_E40"), ("RearLimbHolder#2", "dry_fire_EA300_E40"))


def run_right(runs=RIGHT_RUNS) -> dict:
    lcs = load_cases()
    out = {}
    for part, st in runs:
        left = RIGHT_OF[part]
        extra = None
        if left.startswith("Front"):
            extra = CUSHION_NOMINAL
            base = front_holder_case(lcs[st], CUSHION_NOMINAL["N"])
        elif left.startswith("Rear"):
            base = rear_holder_case(lcs[st])
        else:
            base = retainer_case(left, lcs[st])
        c = mirror_case(base, part)
        slot = c["name"]
        print(f"--- {slot}", flush=True)
        r = solve_retry(slot, c)
        out[slot] = dict(part=part, mirror_of=left, state=st, fe_key=r["key"], load=lcs[st], cushion=extra,
                         **post_spots(r), reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
        del r
        gc.collect()
    return out


# ---------------------------------------------------------------------------------------------- session 3
ASSEMBLY_RIGHT = INPUTS / "RiserRight_assembly.step"


def riser_right_case(lc: dict) -> dict:
    """RiserRight#1 with its parts fused (geom.py fuse_right): riser_case mirrored (y -> -y - RIGHT_DY) onto the right
    assembly, the support boxes padded 0.1 mm in y (the mirrored box edge falls on the riser's inner face)."""
    base = riser_case(lc)
    c = dict(base)
    c["name"] = base["name"].replace("RiserLeftAsm", "RiserRightAsm")
    c["geometry"] = str(ASSEMBLY_RIGHT)
    fixes = []
    for f in base["fix"]:
        on = _msel(f["on"])
        lo, hi = on["box"]
        on["box"] = [[lo[0], lo[1] - 0.1, lo[2]], [hi[0], hi[1] + 0.1, hi[2]]]
        fixes.append(dict(f, on=on))
    c["fix"] = fixes
    c["loads"] = [dict(ld, on=_msel(ld["on"]), force=_mv(ld["force"])) for ld in base["loads"]]
    c["refine"] = [dict(r, at=_mp(r["at"])) for r in base["refine"]]
    c["peak_in"] = [_msel(sel) for sel in base["peak_in"]]
    # FE-RISER2 session 3: the shot solve (3beeac592c37e423) peaked in a gap of the 30-deg flange-ring chain, as the
    # left dry fire did: the shot (and dry fire) mask the ring densely like riser_dry_case; latched keeps its solved key
    nc = base["not_converged"] if lc["name"] == "latched_E40" else riser_flange_ring_dense()
    c["not_converged"] = [dict(n, at_B=_mp(n["at_B"])) for n in nc]
    if lc["name"] == "dry_fire_EA300_E40":  # the slot ends of riser_dry_case, mirrored (the dry fire's governing spot)
        c["refine"] = list(c["refine"]) + [{"at": _mp(p_), "r": 2.5, "h": 0.3} for p_ in RISER_SLOT_SPOTS]
        c["peak_in"] = list(c["peak_in"]) + [{"ball": [*_mp(p_), 3.0]} for p_ in RISER_SLOT_SPOTS]
        c["h_peak"] = 0.15
    if WHERE == "local":  # session 4: fits the MSI (PARDISO needed ~13 GB); FE-RISER2: PARDISO on Winder
        c["solver"] = "ITERATIVE CHOLESKY"
    return c


# Session 3, for session 4: the dry-fire riser solve (riser_RiserLeftAsm_dry_fire_EA300_E40, 606b230d42945f75) did not
# converge: its window peak (102.8 MPa, +18.7 %) sits on the lower retainer's bonded flange edge between two of the
# 30-deg balls, and outside the window, read from the field away from every listed ball, the riser reads up to 344 MPa
# at the R1.5 ends of the row of slots at y 22.65-25.65 next to the body seat (x -302 .. -250), unconverged (h 1.5).
# This case answers both: the flange edge masked every 10 deg, the slot ends locked at h 0.3 and read there.
RISER_SLOT_SPOTS = ([-285.78, 23.92, 24.92], [-278.58, 23.88, 26.0], [-286.46, 22.32, 21.32])


def riser_flange_ring_dense() -> list[dict]:
    """The bonded flange edge on the pocket floor (r 12.4, z 25.9 / 20.9) masked continuously (every 10 deg, r 1.3:
    2.2 mm spacing): the 30-deg chain of riser_not_converged() left gaps where the dry-fire peak landed."""
    out = []
    for z_ in (25.9, 20.9):
        for k in range(36):
            a = math.radians(10.0 * k)
            out.append(dict(where=f"retainer flange edge on the pocket floor (z {z_}, {10 * k} deg)",
                            at_B=[AX[0] + 12.4 * math.cos(a), AX[1] + 12.4 * math.sin(a), z_], radius_mm=1.3,
                            note="edge of the bonded seat (preloaded joint modelled as fused): support-model corner"))
    return out


def riser_dry_case(lc: dict) -> dict:
    c = riser_case(lc)
    c["name"] = f"riser_RiserLeftAsmSlot_{lc['name']}"
    c["refine"] = list(c["refine"]) + [{"at": p_, "r": 2.5, "h": 0.3} for p_ in RISER_SLOT_SPOTS]
    c["peak_in"] = list(c["peak_in"]) + [{"ball": [*p_, 3.0]} for p_ in RISER_SLOT_SPOTS]
    c["not_converged"] = riser_flange_ring_dense()
    c["h_peak"] = 0.15
    # session 4: on the MSI (<= 3 GB per script) PARDISO needs ~12 GB for this model; ccx's iterative Cholesky solver
    # keeps only the matrix and its incomplete factor
    if WHERE == "local":  # FE-RISER2: on Winder the default PARDISO (direct, the solver of every other riser solve)
        c["solver"] = "ITERATIVE CHOLESKY"
    return c


# RiserClamp#1 (12-05_b STEP): one plate over both risers, eight M4 in counterbores (floor z 32, head seat r 3.55)
# through the clamp and the riser into the body. Screw axes (x, y) from the STEP counterbore faces.
CLAMP_SCREWS = [(x_, y_) for x_ in (-292.44, -262.44) for y_ in (13.45, -13.55)] + [
    (x_, y_) for x_ in (-284.44, -269.44) for y_ in (4.45, -4.55)]
CLAMP_SEAT_L = {"plane": ["z", 27.0], "normal": [0, 0, -1], "tol": 0.03, "box": [[-306.0, 5.5, 26.9], [-241.5, 18.6, 27.1]]}
CLAMP_SEAT_R = {"plane": ["z", 27.0], "normal": [0, 0, -1], "tol": 0.03,
                "box": [[-306.0, -18.7, 26.9], [-241.5, -5.6, 27.1]]}


def clamp_not_converged() -> list[dict]:
    """The edge of each bonded M4 head seat (counterbore floor, r 3.55 at z 32) and the through-hole mouth under it:
    support-model edges of the preloaded joint (bonded head), never quoted."""
    return [dict(where=f"M4 head seat on the counterbore floor at ({x_}, {y_}) (bonded support edge)",
                 at_B=[x_, y_, 32.0], radius_mm=4.6,
                 note="edge of the head seat held bonded (preloaded M4, assumed): support-model corner, never quoted")
            for x_, y_ in CLAMP_SCREWS]


CLAMP_GROOVE_END = [-251.14, -0.14, 30.17]  # latched peak: front end of the central groove's R~1.2 bottom


def clamp_case(state: str, res_cases: dict, h: float = 1.0) -> dict:
    """RiserClamp#1 loaded by what each riser pushes into it: minus the clamp-seat reaction (FIX1) of the solved
    RiserLeft assembly in the same state, on the left underside (z 27), and its y-mirror on the right underside (the
    right assembly is the mirror within 0.10 mm). Held bonded under the eight M4 heads (counterbore floors): the
    clamp's preload is left out and the in-plane shear goes to the heads, not to the friction under the clamp
    (conservative for the plate's bending). Uniform traction per seat: the seat face's own moment (the +-143 N z
    couple it shares with the body seat) is not reproduced (assumed small: 143 N x ~60 mm span on a 9 mm plate)."""
    rl = res_cases[f"riser_RiserLeftAsm_{state}"]
    f1 = rl["reaction_audit"]["per_fix"]["FIX1"]["force_N"]
    fl = [-f1[0], -f1[1], -f1[2]]
    fr = _mv(fl)
    return dict(
        name=f"riser_RiserClamp1_{state}",
        geometry=str(INPUTS / "RiserClamp_1.step"),
        material="6061-T6",
        fix=[fe.fix({"plane": ["z", 32.0], "normal": [0, 0, 1], "tol": 0.03,
                     "box": [[-300.0, -20.0, 31.9], [-255.0, 20.0, 32.1]]})],
        loads=[fe.force(CLAMP_SEAT_L, fl), fe.force(CLAMP_SEAT_R, fr)],
        h=h,
        **({} if h == 1.0 else dict(refine=[{"at": CLAMP_GROOVE_END, "r": 4.0, "h": 0.4}])),
        not_converged=clamp_not_converged(),
        second_order_linear=1,
        allowable=ALLOW_6061,
        clamp_source=dict(riser_case=f"riser_RiserLeftAsm_{state}", riser_fe_key=rl["fe_key"], fix1_N=f1),
    )


def run_s3(states=RISER_RUNS, what=("clamp", "right")) -> dict:
    """Session 3: the clamp (needs the RiserLeft solve of the same state in results.json) and RiserRight."""
    lcs = load_cases()
    res = json.loads(OUT.read_text(encoding="utf-8"))["cases"]
    out = {}
    for st in states:
        jobs = []
        if "clamp" in what and f"riser_RiserLeftAsm_{st}" in res:
            # session 4: shot and dry fire at h 1.5 + a groove-end ball (h 1.0 peaked at 3.9 GB on the MSI)
            jobs.append(("RiserClamp#1", clamp_case(st, res, h=1.0 if st == "latched_E40" else 1.5)))
        if "right" in what:
            jobs.append(("RiserRight#1", riser_right_case(lcs[st])))
        for part, c in jobs:
            src = c.pop("clamp_source", None)
            slot = c["name"]
            print(f"--- {slot}", flush=True)
            r = solve_retry(slot, c)
            extra = dict(mirror_of="RiserLeft#1") if part == "RiserRight#1" else dict(clamp_source=src)
            out[slot] = dict(part=part, state=st, fe_key=r["key"], load=lcs[st], **extra, **post_spots(r),
                             reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
            del r
            gc.collect()
            # write after every solve (several sessions share this file's history)
            d = json.loads(OUT.read_text(encoding="utf-8"))
            d["cases"].update(out)
            OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="ret")
    a = ap.parse_args()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"format": "px2.fe_riser", "cases": {}}
    def save():
        OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")

    if a.stage == "all":  # most useful first: both latched retainers, the holders, then the rest, the right side
        for runs in (RET_RUNS[:2], None, RET_RUNS[2:], "right"):
            res["cases"].update(run_hold() if runs is None else run_right() if runs == "right" else run_ret(runs))
            save()
    if a.stage == "riser":
        res["cases"].update(run_riser())
    if a.stage == "right":
        res["cases"].update(run_right())
    if a.stage == "s4dry":  # session 4: python docs/fe/riser/run_fe_riser.py --stage s4dry
        lc = load_cases()["dry_fire_EA300_E40"]
        c = riser_dry_case(lc)
        r = solve_retry(c["name"], c)
        # it replaces the session-3 solve of the same model without the slot balls (606b230d42945f75, not converged)
        old = res["cases"].pop(f"riser_RiserLeftAsm_{lc['name']}", None)
        res["cases"][f"riser_RiserLeftAsm_{lc['name']}"] = dict(
            part="RiserLeft#1", state=lc["name"], fe_key=r["key"], load=lc, case_name=c["name"],
            replaces=dict(fe_key=old["fe_key"], peak_vm=old["peak_vm"], change_pct=old["change_pct"]) if old else None,
            **post_spots(r), reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
    if a.stage.startswith("s4sub"):  # session 4: PX2_FE_WHERE=local python ... --stage s4sub (or s4sub:pocket)
        which = a.stage.split(":")[1:] or ["slot", "pocket"]
        for w in which:
            c, part, box = ((riser_sub_case(), "RiserLeft#1 slot ends (submodel)", SUB_BOX) if w == "slot" else
                            (riser_pocket_sub_case(), "RiserLeft#1 pocket (submodel)", POCKET_BOX))
            r = solve_retry(c["name"], c)
            d = json.loads(OUT.read_text(encoding="utf-8"))
            d["cases"][c["name"]] = dict(part=part, state="dry_fire_EA300_E40", fe_key=r["key"],
                                         global_fe_key=GLOBAL_DRY_KEY, sub_box=box,
                                         load=load_cases()["dry_fire_EA300_E40"], **post_spots(r),
                                         reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
            OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            del r
            gc.collect()
        res = d
    if a.stage.startswith("s4right"):  # session 4: cache only (no results.json write); record later with s3:right
        sts = a.stage.split(":")[1].split(",") if ":" in a.stage else list(RISER_RUNS)
        for st in sts:
            r = fe.solve(riser_right_case(load_cases()[st]), where=WHERE)
            print(r.summary() if hasattr(r, "summary") else r, flush=True)
            del r
            gc.collect()
    if a.stage.startswith("s3"):  # s3, s3:clamp, s3:right, s3:clamp:latched_E40
        parts = a.stage.split(":")
        what = tuple(parts[1].split(",")) if len(parts) > 1 else ("clamp", "right")
        sts = tuple(parts[2].split(",")) if len(parts) > 2 else RISER_RUNS
        run_s3(sts, what)
        res = json.loads(OUT.read_text(encoding="utf-8"))
    if a.stage == "mat7075":  # FE-RISER-MAT: python docs/fe/riser/run_fe_riser.py --stage mat7075 (no solve)
        print(f"re-quoted {requote_riser_bodies(res)} riser-body records at {ALLOW_7075:.0f} MPa")
    if a.stage == "ret":
        res["cases"].update(run_ret())
    if a.stage == "hold":
        res["cases"].update(run_hold())
    requote_riser_bodies(res)  # FE-RISER-MAT: riser bodies quoted at 7075-T6 whatever stage recorded them
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")



# ---------------------------------------------------------------------------------------------- session 4
# The fused assembly needs ~12 GB (Winder); the MSI allows ~3 GB per script. The dry-fire slot ends are read on a
# submodel: the assembly cut by SUB_BOX (>= 10 mm from every slot spot, clear of the M4 holes at y 13.45 r 2.25 and of
# the singular body-seat corner (-306.1, 17.65, 23.0)), its four cut faces driven node by node by the displacement of
# the cached global dry-fire solve (fe.fix_field, C3D10 shape functions), the seat faces inside it held as in the
# global. No limb load acts inside the box (the loads are on the retainers, y ~70, and the rear holder, x < -313).
GLOBAL_DRY_KEY = "606b230d42945f75"
# Gabriel 12-09 ~08:20 (coordinator chat): the unconverged global dry-fire record is held back like the clamp fields:
# never registered, never quoted; it stays in results.json (it drives the slot-end submodel and the clamp dry-fire
# load, both resultants), its proper solve waits for Winder (a later task)
HELD_BACK_KEYS = {GLOBAL_DRY_KEY: "global dry-fire assembly, not converged (+18.7 %), proper solve on Winder later "
                                  "(Gabriel 12-09)"}
# FE-RISER-MAT: no failing spot any more. The dry-fire slot end (39b2262dad764fcf, 344.7 MPa) was u 1.249 on 6061-T6
# (decision 17, exempted by Gabriel 12-09); on 7075-T6 it is u 0.685, margin 1.46, so the exemption is removed and
# every quoted solve keeps u < 1 (tests/test_fe_riser.py)
SUB_BOX = [[-298.0, 10.0, 10.0], [-266.0, 36.0, 40.0]]


def _cut_face(axis: str, v: float) -> dict:
    (x0, y0, z0), (x1, y1, z1) = SUB_BOX
    lo, hi = [x0 - 0.1, y0 - 0.1, z0 - 0.1], [x1 + 0.1, y1 + 0.1, z1 + 0.1]
    return {"plane": [axis, v], "tol": 0.02, "box": [lo, hi]}


def riser_sub_case(global_key: str = GLOBAL_DRY_KEY, state: str = "dry_fire_EA300_E40", h: float = 1.0) -> dict:
    (x0, y0, _), (x1, y1, _) = SUB_BOX
    seat_b = dict(RISER_SEAT_BODY)
    seat_c = dict(RISER_SEAT_CLAMP)
    return dict(
        name=f"riser_RiserLeftSub_{state}",
        geometry={"py": "docs.fe.riser.geom:assembly_cut", "args": {"step": str(ASSEMBLY_LEFT), "box": SUB_BOX}},
        material="6061-T6",
        fix=[fe.fix_field([_cut_face("x", x0), _cut_face("x", x1), _cut_face("y", y0), _cut_face("y", y1)],
                          global_key, label="submodel cut faces"), seat_b, seat_c],
        loads=[],
        h=h,
        refine=[{"at": [-284.0, 23.5, 24.0], "r": 8.0, "h": 0.6}] + [{"at": p_, "r": 2.5, "h": 0.3}
                                                                     for p_ in RISER_SLOT_SPOTS],
        peak_in=[{"ball": [*p_, 3.0]} for p_ in RISER_SLOT_SPOTS],
        h_peak=0.15,
        second_order_linear=1,
        high_order_optimize=0,
        allowable=ALLOW_6061,
    )


# The dry-fire pocket window (_web_ring_peak) on its own submodel: the assembly cut >= 10 mm around the pocket
# (r 12.5 about AX) and through both retainer posts just past their root blends (z 33.5 above 32.4, z 13.3 below 14.4);
# every limb load acts outside it (crown lines z 34.2-58.8 and -12.0-12.6, rear holder x < -313), so the cut faces
# carry the whole load path. The bonded flange edge masked every 10 deg (riser_flange_ring_dense).
POCKET_BOX = [[-292.5, 47.5, 13.3], [-247.0, 92.5, 33.5]]


def riser_pocket_sub_case(global_key: str = GLOBAL_DRY_KEY, state: str = "dry_fire_EA300_E40", h: float = 1.0) -> dict:
    (x0, y0, z0), (x1, y1, z1) = POCKET_BOX
    lo, hi = [x0 - 0.1, y0 - 0.1, z0 - 0.1], [x1 + 0.1, y1 + 0.1, z1 + 0.1]
    cut = [{"plane": [a, v], "tol": 0.02, "box": [lo, hi]} for a, v in (("x", x0), ("x", x1), ("y", y0), ("y", y1),
                                                                      ("z", z0), ("z", z1))]
    return dict(
        name=f"riser_RiserLeftPocketSub_{state}",
        geometry={"py": "docs.fe.riser.geom:assembly_cut", "args": {"step": str(ASSEMBLY_LEFT), "box": POCKET_BOX}},
        material="6061-T6",
        fix=[fe.fix_field(cut, global_key, label="submodel cut faces")],
        loads=[],
        h=h,
        refine=[{"at": [AX[0], AX[1], 23.4], "r": 17.0, "h": 0.6}],
        peak_in=_web_ring_peak(),
        not_converged=riser_flange_ring_dense(),
        second_order_linear=1,
        high_order_optimize=0,
        allowable=ALLOW_6061,
    )


if __name__ == "__main__":
    main()
