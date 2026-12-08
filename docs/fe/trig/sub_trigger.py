"""FE-TRIG Sub-model (c): Trigger Halves (7075-T6) + Release Block (O1/D2) + Ø1 Block Dowel + Trigger Pivot Pin.

Two checks:
1. Service load case (linear elastic, two-density converged): F_st = N_st * n_st on the release block face arc
   (|y| <= 2.5), balanced by the finger pull at the R4.0 finger groove, halves joined at the M3 screw bosses,
   block seated on pocket floor + end wall, pivot pin fixed at plate zones |y| in [5.5, 12.0].
2. Dowel backstop bound (linear elastic, two-density converged): full N_st applied on the Ø1 dowel midspan
   (|y| <= 3.5) in the lift (+v) direction into the 7075 blind cheek holes (|y| in [3.5, 4.70]) vs TRIG-MFG rows.json.
"""

from __future__ import annotations

import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.trig import geom, loads  # noqa: E402

OUT = Path(__file__).resolve().parent / "trigger_results.json"

# Release block local frame (u along back, v into block from floor) -> Frame B
# From docs/trigger_mfg/block_geom.py & CAD-D3: K=(U_END, 0), +v = lift into cheek/dowel
_PHI = math.radians(geom.TRIG_ANGLE_DEG)
# In CAD-D3, block back p0=(-196.4698, 1.3964) -> (-197.4674, -2.2067); unit u=(p1-p0)/|p1-p0|
_B0 = np.array([-196.4698, 1.3964])
_B1 = np.array([-197.4674, -2.2067])
EU_XZ = (_B1 - _B0) / np.linalg.norm(_B1 - _B0)
EV_XZ = np.array([-EU_XZ[1], EU_XZ[0]])
if EV_XZ[0] > 0:  # +v points into the block (-x, +z toward face arc)
    EV_XZ = -EV_XZ


def geo_trigger_service(gmsh):
    geom.add_trigger_halves(gmsh)               # bodies 0 (TriggerLeft), 1 (TriggerRight)
    geom.add_release_block(gmsh)                # body 2 (TriggerReleaseBlock)
    geom.add_pivot_pin(gmsh, *geom.TRIG_PIVOT_B)  # body 3 (TriggerPivotPin#3)
    gmsh.model.occ.synchronize()


def geo_trigger_dowel(gmsh):
    geom.add_trigger_halves(gmsh)               # bodies 0 (TriggerLeft), 1 (TriggerRight)
    geom.add_block_dowel(gmsh)                  # body 2 (TriggerBlockDowel)
    geom.add_pivot_pin(gmsh, *geom.TRIG_PIVOT_B)  # body 3 (TriggerPivotPin#3)
    gmsh.model.occ.synchronize()


# FIX1 (rear-spine x-hold, z ~ -20) residual of the fg_arm = 29.16 moment balance, measured on af2a6570603eb246
# (600 N mu 0.30: Rx = -2.362 N): the same moment is moved onto the finger groove so the hold carries ~0 N.
FIX1_RX_REF_N = -2.362
FIX1_ARM_MM = 6.0 + 20.0
FG_ARM_MM = 29.16


# Block seat tie patches (floor, end wall, pocket floor) and the roller force patch, frame B (x, z ranges)
BLOCK_BC_BOXES = (
    ([-197.10, -3.5, -0.35], [-196.60, 3.5, 0.50]),
    ([-197.35, -3.5, -1.45], [-196.90, 3.5, -0.55]),
    ([-199.05, -3.5, -2.10], [-198.18, 3.5, -1.70]),
    ([-199.30, -3.5, -0.50], [-198.60, 3.5, 0.20]),
)


def build_service_case(name: str, N_st: float, h_pocket: float = 0.24, plate_y0: float = 5.5, refine: list | None = None,
                       h_bore: float = 0.70, g_pocket: float = 0.50) -> dict:
    tx, tz = geom.TRIG_PIVOT_B
    F_st = [float(N_st * loads.N_ST_XZ[0]), 0.0, float(N_st * loads.N_ST_XZ[1])]

    # Pin supports in plates |y| in [plate_y0, 12.0]
    pin_supports = [
        {"box": [[tx - 2.0, plate_y0, tz - 2.0], [tx + 2.0, 12.1, tz + 2.0]], "body": 3},
        {"box": [[tx - 2.0, -12.1, tz - 2.0], [tx + 2.0, -plate_y0, tz + 2.0]], "body": 3},
    ]
    # Narrow roller contact patch on release block face arc centered at CONTACT_ST_B (-198.973, y, -0.149)
    blk_patch = {
        "box": [[-199.3, -2.55, -0.50], [-198.6, 2.55, 0.20]],
        "normal": [-1.0, 0.0, 0.0],
        "body": 2,
        "centroid": True,
    }
    # Finger groove (bodies 0 and 1, front R4.0 scallop symmetric around z = -23.16)
    # Balances torque M_st about TRIG_PIVOT_B = (x_st - tx)*Fz - (z_st - tz)*Fx
    r_st = loads.CONTACT_ST_B - loads.TRIG_PIVOT_B
    M_st = float(r_st[0] * F_st[2] - r_st[1] * F_st[0])
    F_finger = M_st / FG_ARM_MM
    # linear correction: the finger groove takes the moment the spine hold carried (FIX1_RX_REF_N, scaled with N_st)
    F_finger += -FIX1_RX_REF_N * (N_st / 380.3) * FIX1_ARM_MM / FG_ARM_MM
    finger_groove = {
        "box": [[-218.5, -4.5, -25.16], [-216.3, 4.5, -21.16]],
        "normal": [1.0, 0.0, 0.0],
    }

    # Ties:
    # 1. TriggerLeft (0) and TriggerRight (1) tied at pivot bore to TriggerPivotPin#3 (3)
    # 2. Halves joined at y=0 mating faces around the M3 joining screws (away from block pocket)
    # 3. Release block (2) seated on flat pocket floor + end wall of both halves (0, 1), away from R0.60 K-fillet & |y|=3.50 edge
    ties = []
    for bi, bands in ((0, ((0.50, 2.50), (2.90, 4.90))), (1, ((-2.50, -0.50), (-4.90, -2.90)))):
        for ylo, yhi in bands:
            ties.append(fe.tie(
                {**fe.cyl([tx, 0.0, tz], [0.0, 1.0, 0.0], 1.500, tol=0.15),
                 "box": [[tx - 2.0, ylo, tz - 2.0], [tx + 2.0, yhi, tz + 2.0]], "body": 3, "centroid": True},
                {**fe.cyl([tx, 0.0, tz], [0.0, 1.0, 0.0], 1.500, tol=0.15),
                 "box": [[tx - 2.0, ylo, tz - 2.0], [tx + 2.0, yhi, tz + 2.0]], "body": bi, "centroid": True},
            ))
    # Mating screw ties on halves at y=0 (compact patches at the two M3 joining screws)
    for z_lo, z_hi in ((-14.5, -10.0), (-36.5, -32.0)):
        ties.append(fe.tie(
            {"plane": ["y", 0.0], "tol": 0.03, "box": [[-222.5, -0.1, z_lo], [-218.0, 0.1, z_hi]], "body": 0, "centroid": True},
            {"plane": ["y", 0.0], "tol": 0.03, "box": [[-222.5, -0.1, z_lo], [-218.0, 0.1, z_hi]], "body": 1, "centroid": True},
        ))
    # Block seated on flat pocket floor & end wall (strictly away from K-fillet R0.60 and |y|=3.50 edge)
    for bi, (ylo, yhi) in ((0, (0.35, 3.25)), (1, (-3.25, -0.35))):
        ties.append(fe.tie(
            {"box": [[-197.10, ylo, -0.35], [-196.60, yhi, 0.50]], "normal": [0.96, 0.0, -0.27], "tol": 0.03, "body": 2, "centroid": True},
            {"box": [[-197.10, ylo, -0.35], [-196.60, yhi, 0.50]], "normal": [-0.96, 0.0, 0.27], "tol": 0.03, "body": bi, "centroid": True},
        ))
        ties.append(fe.tie(
            {"box": [[-197.35, ylo, -1.45], [-196.90, yhi, -0.55]], "normal": [0.96, 0.0, -0.27], "tol": 0.03, "body": 2, "centroid": True},
            {"box": [[-197.35, ylo, -1.45], [-196.90, yhi, -0.55]], "normal": [-0.96, 0.0, 0.27], "tol": 0.03, "body": bi, "centroid": True},
        ))
        ties.append(fe.tie(
            {"box": [[-199.05, ylo, -2.10], [-198.18, yhi, -1.70]], "normal": [-0.27, 0.0, -0.96], "tol": 0.03, "body": 2, "centroid": True},
            {"box": [[-199.05, ylo, -2.10], [-198.18, yhi, -1.70]], "normal": [0.27, 0.0, 0.96], "tol": 0.03, "body": bi, "centroid": True},
        ))

    fg_left = {**finger_groove, "body": 0}
    fg_right = {**finger_groove, "body": 1}

    return dict(
        name=name,
        geometry={"py": "docs.fe.trig.sub_trigger:geo_trigger_service"},
        material=[
            {"name": "7075-T6", "E": loads.AL_E, "nu": loads.AL_NU, "Sy": 503.0},
            {"name": "7075-T6", "E": loads.AL_E, "nu": loads.AL_NU, "Sy": 503.0},
            {"name": "O1_D2_block", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1000.0},
            {"name": "ISO8734_pin", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1200.0},
        ],
        h=2.0,
        curvature=7,
        algo3d=10,
        refine=refine or [],
        fields=[
            # One box covering the neck bend (x -201.5..-198.5, z -4..-1.5), the pocket K-fillet R0.60 and the
            # release block, so every reported pocket peak sits at h_pocket and halves between the two densities
            f"Min(2.2, {h_pocket} + {g_pocket}*Sqrt(Max(0, Abs(x+199.0)-2.0)^2 + Max(0, Abs(z+2.3)-1.5)^2 + Max(0, Abs(y)-3.8)^2))",
            # Pivot bore / pin region (halved with the pocket between densities)
            f"Min(2.2, {h_bore} + 0.50*Max(0, Sqrt((x-({tx:.3f}))^2 + (z-({tz:.1f}))^2) - 1.5))",
        ],
        fix=[
            fe.fix(pin_supports, "xyz"),
            # Disjoint rear-spine x-hold on body 0 (flat face s=29, >14 mm behind front finger groove)
            fe.fix({"box": [[-233.2, -0.5, -21.0], [-232.5, 3.5, -19.0]], "normal": [-1.0, 0.0, 0.0], "body": 0, "centroid": True}, "x"),
        ],
        loads=[
            fe.force(blk_patch, F_st),
            fe.force(fg_right, [-F_finger / 2.0, 0.0, 0.0]),
            fe.force(fg_left, [-F_finger / 2.0, 0.0, 0.0]),
        ],
        ties=ties,
        peak_in={"box": [[-201.0, -5.3, -4.0], [-194.5, 5.3, 4.0]], "body": 0},
        clamp_skip=0.0,
        allowable=[503.0, 503.0, 1000.0, 1200.0],
        converge=False,
        tol_pct=5.0,
    )


def build_dowel_bound_case(name: str, N_st: float, h_dowel: float = 0.18, refine: list | None = None) -> dict:
    """Dowel backstop / cheek shear-out bound: full N_st on Ø1 dowel midspan in lift (+v) direction."""
    tx, tz = geom.TRIG_PIVOT_B
    ent = json.loads((REPO / "docs" / "cad" / "CAD-D3" / "trigger_d3_entities.json").read_text(encoding="utf-8"))
    dx, dz = ent["pin_centre_B"]
    dx += (geom.TRIG_PIVOT_B[0] - (-215.89))

    F_lift = [float(N_st * EV_XZ[0]), 0.0, float(N_st * EV_XZ[1])]
    pin_supports = [
        {"box": [[tx - 2.0, 5.5, tz - 2.0], [tx + 2.0, 12.1, tz + 2.0]], "body": 3},
        {"box": [[tx - 2.0, -12.1, tz - 2.0], [tx + 2.0, -5.5, tz + 2.0]], "body": 3},
    ]
    dowel_mid = {**fe.cyl([dx, 0.0, dz], [0.0, 1.0, 0.0], 0.500, tol=0.05),
                 "box": [[dx - 0.8, -3.5, dz - 0.8], [dx + 0.8, 3.5, dz + 0.8]], "body": 2}

    ties = []
    # Tie dowel ends (|y| in [3.55, 4.70]) to cheek blind Ø1 holes (bodies 0 and 1), split upper/lower in z with gap
    for bi, (ylo, yhi) in ((0, (3.55, 4.70)), (1, (-4.70, -3.55))):
        for zlo, zhi in ((dz - 0.8, dz - 0.12), (dz + 0.12, dz + 0.8)):
            ties.append(fe.tie(
                {**fe.cyl([dx, 0.0, dz], [0.0, 1.0, 0.0], 0.500, tol=0.03),
                 "box": [[dx - 0.8, ylo, zlo], [dx + 0.8, yhi, zhi]], "body": 2},
                {**fe.cyl([dx, 0.0, dz], [0.0, 1.0, 0.0], 0.500, tol=0.03),
                 "box": [[dx - 0.8, ylo, zlo], [dx + 0.8, yhi, zhi]], "body": bi},
            ))
    # Tie pivot bores to TriggerPivotPin#3 (body 3) and halves at y=0
    for bi, bands in ((0, ((0.50, 2.50), (2.90, 4.90))), (1, ((-2.50, -0.50), (-4.90, -2.90)))):
        for ylo, yhi in bands:
            ties.append(fe.tie(
                {**fe.cyl([tx, 0.0, tz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
                 "box": [[tx - 2.0, ylo, tz - 2.0], [tx + 2.0, yhi, tz + 2.0]], "body": 3, "centroid": True},
                {**fe.cyl([tx, 0.0, tz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
                 "box": [[tx - 2.0, ylo, tz - 2.0], [tx + 2.0, yhi, tz + 2.0]], "body": bi, "centroid": True},
            ))
    # Compact screw ties on halves at y=0 (at the two M3 joining screws)
    for z_lo, z_hi in ((-14.5, -10.0), (-36.5, -32.0)):
        ties.append(fe.tie(
            {"plane": ["y", 0.0], "tol": 0.03, "box": [[-222.5, -0.1, z_lo], [-218.0, 0.1, z_hi]], "body": 0, "centroid": True},
            {"plane": ["y", 0.0], "tol": 0.03, "box": [[-222.5, -0.1, z_lo], [-218.0, 0.1, z_hi]], "body": 1, "centroid": True},
        ))

    # Balance moment about pivot at finger groove
    r_d = np.array([dx - tx, dz - tz])
    M_d = float(r_d[0] * F_lift[2] - r_d[1] * F_lift[0])
    F_fg = M_d / 29.16
    fg_box = {"box": [[-218.5, -4.5, -25.16], [-216.3, 4.5, -21.16]], "normal": [1.0, 0.0, 0.0]}

    return dict(
        name=name,
        geometry={"py": "docs.fe.trig.sub_trigger:geo_trigger_dowel"},
        material=[
            {"name": "7075-T6", "E": loads.AL_E, "nu": loads.AL_NU, "Sy": 503.0},
            {"name": "7075-T6", "E": loads.AL_E, "nu": loads.AL_NU, "Sy": 503.0},
            {"name": "ISO8734_dowel", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1500.0},
            {"name": "ISO8734_pin", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1200.0},
        ],
        h=2.0,
        curvature=7,
        algo3d=10,
        refine=refine or [],
        fields=[
            f"Min(2.2, {h_dowel} + 0.50*Max(0, Sqrt((x-({dx:.3f}))^2 + (z-({dz:.3f}))^2 + Max(0, Abs(y)-4.8)^2) - 0.5))",
            f"Min(2.2, 0.70 + 0.50*Max(0, Sqrt((x-({tx:.3f}))^2 + (z-({tz:.1f}))^2) - 1.5))",
        ],
        fix=[
            fe.fix(pin_supports, "xyz"),
            fe.fix({"box": [[-233.2, -0.5, -21.0], [-232.5, 3.5, -19.0]], "normal": [-1.0, 0.0, 0.0], "body": 0, "centroid": True}, "x"),
        ],
        loads=[
            fe.bearing(dowel_mid, F_lift),
            fe.force({**fg_box, "body": 0}, [-F_fg / 2.0, 0.0, 0.0]),
            fe.force({**fg_box, "body": 1}, [-F_fg / 2.0, 0.0, 0.0]),
        ],
        ties=ties,
        # Evaluate cheek shear-out ligament outside the flat-bottom hole corner (|y| in [3.5, 4.45])
        peak_in={"box": [[-199.5, 3.5, -2.0], [-197.2, 4.45, 0.5]], "body": 0},
        clamp_skip=0.0,
        allowable=[503.0, 503.0, 1500.0, 1200.0],
        converge=False,
        tol_pct=5.0,
    )


def extract_service(r: dict, N_st: float) -> dict:
    f = r.fields()
    X, S, vm = f["nodes"], f["stress"], f["vm"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    tx, tz = geom.TRIG_PIVOT_B

    def max_in(mask):
        if not mask.any():
            return None
        i = int(np.argmax(np.where(mask, vm, -1.0)))
        return {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]]}

    # 7075 halves (0, 1): governing neck bend below pocket, pocket K-fillet R0.60 (away from tie step), pivot bore bearing
    al = (nb <= 1)
    neck_bend = max_in(al & (X[:, 0] > -201.5) & (X[:, 0] < -198.5) & (X[:, 2] > -4.0) & (X[:, 2] < -1.5))
    k_fillet = max_in(al & (X[:, 0] > -199.0) & (X[:, 0] < -197.1) & (X[:, 2] > -2.5) & (X[:, 2] < -1.2))
    r_piv = np.hypot(X[:, 0] - tx, X[:, 2] - tz)
    trig_bore = max_in(al & (np.abs(r_piv - 1.5) < 0.15))
    trig_pin = max_in((nb == 3) & (np.abs(X[:, 1]) <= 5.4))
    block_vm = max_in(nb == 2)
    # The block is seated by bonded tie patches (floor, end wall) and loaded by a force patch: the patch borders are
    # boundary-condition corners (listed not_converged). The block stress reported is the max >= 0.30 mm from them.
    d_bc = np.full(len(X), np.inf)
    for lo, hi in BLOCK_BC_BOXES:
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        dd = np.maximum(np.maximum(lo - X, X - hi), 0.0)
        dd[:, 1] = 0.0  # patches run over the block width
        d_bc = np.minimum(d_bc, np.linalg.norm(dd, axis=1))
    block_interior = max_in((nb == 2) & (d_bc >= 0.30))
    s1_blk = loads.principal_stresses(S[nb == 2])[:, 0].max() if (nb == 2).any() else 0.0

    return {
        "key": r["key"],
        "N_st_N": N_st,
        "n_nodes": r["n_nodes"],
        "n_elements": r["n_elements"],
        "mem_GB": round(r["mem_GB"], 3),
        "solve_s": round(r["solve_s"], 1),
        "max_disp_mm": round(r["max_disp"], 4),
        "equilibrium": loads.equilibrium_summary(r),
        "fix1_Rx_N": round(float(r["reactions"].get("FIX1", [0, 0, 0])[0]), 3),
        "convergence": r["convergence"],
        "converged": r["converged"],
        "change_pct": r["change_pct"],
        "peaks_by_pass": r.get("peaks_by_pass"),
        "spots": {
            "neck_bend_7075": neck_bend,
            "pocket_K_fillet_7075": k_fillet,
            "trigger_bore_bearing_7075": trig_bore,
            "trigger_pin_vm": trig_pin,
            "release_block_vm": block_interior,
            "release_block_bc_patch_edge_vm": block_vm,
            "release_block_s1_MPa": round(float(s1_blk), 1),
        },
    }


def extract_dowel_bound(r: dict, N_st: float) -> dict:
    f = r.fields()
    X, S, vm = f["nodes"], f["stress"], f["vm"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    # Max shear stress (tresca / 2 = (s1 - s3)/2)
    ps = loads.principal_stresses(S)
    tau_max = 0.5 * (ps[:, 0] - ps[:, 2])

    al_cheek = (nb <= 1) & (X[:, 0] > -199.6) & (X[:, 0] < -197.0) & (np.abs(X[:, 1]) >= 3.5) & (np.abs(X[:, 1]) <= 4.6)
    al_lig = al_cheek & (np.abs(X[:, 1]) <= 4.45)  # away from flat-bottom corner at |y|=4.70
    i_lig = int(np.argmax(np.where(al_lig, vm, -1.0))) if al_lig.any() else None
    i_sh = int(np.argmax(np.where(al_lig, tau_max, -1.0))) if al_lig.any() else None
    i_cor = int(np.argmax(np.where(al_cheek & (np.abs(X[:, 1]) > 4.5), vm, -1.0))) if (al_cheek & (np.abs(X[:, 1]) > 4.5)).any() else None
    dowel_m = (nb == 2)
    i_dw = int(np.argmax(np.where(dowel_m, vm, -1.0))) if dowel_m.any() else None
    pin_m = (nb == 3) & (np.abs(X[:, 1]) <= 5.4)
    i_pin = int(np.argmax(np.where(pin_m, vm, -1.0))) if pin_m.any() else None

    return {
        "key": r["key"],
        "N_st_N": N_st,
        "n_nodes": r["n_nodes"],
        "n_elements": r["n_elements"],
        "mem_GB": round(r["mem_GB"], 3),
        "solve_s": round(r["solve_s"], 1),
        "max_disp_mm": round(r["max_disp"], 4),
        "equilibrium": loads.equilibrium_summary(r),
        "fix1_Rx_N": round(float(r["reactions"].get("FIX1", [0, 0, 0])[0]), 3),
        "convergence": r["convergence"],
        "converged": r["converged"],
        "change_pct": r["change_pct"],
        "peaks_by_pass": r.get("peaks_by_pass"),
        "spots": {
            "cheek_ligament_vm": {"vm_MPa": round(float(vm[i_lig]), 1), "at_B": [round(float(v), 3) for v in X[i_lig]]} if i_lig is not None else None,
            "cheek_ligament_tau_max": {"tau_MPa": round(float(tau_max[i_sh]), 1), "at_B": [round(float(v), 3) for v in X[i_sh]]} if i_sh is not None else None,
            "cheek_flat_bottom_corner_vm": {"vm_MPa": round(float(vm[i_cor]), 1), "at_B": [round(float(v), 3) for v in X[i_cor]]} if i_cor is not None else None,
            "dowel_vm": {"vm_MPa": round(float(vm[i_dw]), 1), "tau_max_MPa": round(float(tau_max[i_dw]), 1), "at_B": [round(float(v), 3) for v in X[i_dw]]} if i_dw is not None else None,
            "trigger_pin_vm": {"vm_MPa": round(float(vm[i_pin]), 1), "at_B": [round(float(v), 3) for v in X[i_pin]]} if i_pin is not None else None,
        },
    }


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    cfg = loads.CASES["600_mu030"]
    if mode == "mesh":
        from tools.fe.case import normalise
        from tools.fe.mesh import build_mesh
        for tag, c_raw in (
            ("service_c", build_service_case("m_sc", cfg["N_st"], h_pocket=0.56, h_bore=1.2, g_pocket=0.8)),
            ("service_f", build_service_case("m_sf", cfg["N_st"], h_pocket=0.28, h_bore=0.6, g_pocket=0.8)),
            ("dowel_c", build_dowel_bound_case("m_dc", cfg["N_st"], h_dowel=0.30)),
            ("dowel_m", build_dowel_bound_case("m_dm", cfg["N_st"], h_dowel=0.18)),
            ("dowel_f", build_dowel_bound_case("m_df", cfg["N_st"], h_dowel=0.14,
                                               refine=[{"at": [-198.076, 4.55, -0.856], "r": 0.45, "h": 0.14},
                                                       {"at": [-198.076, -4.55, -0.856], "r": 0.45, "h": 0.14}])),
        ):
            c = normalise(c_raw)
            m, _ = build_mesh(c, c["h"], c["refine"])
            print(f"{tag}: nodes={len(m.nodes)}, tets={len(m.tets)}", flush=True)
        return

    res = {"cases": {}, "sensitivity": {}}

    def _save():
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")

    # 1. Service load case: explicit two-density check (h_pocket 0.56 -> 0.28 mm, h_bore 1.2 -> 0.6 mm)
    r1c = fe.solve(build_service_case("trig_600_service_c", cfg["N_st"], h_pocket=0.56, h_bore=1.2, g_pocket=0.8), where="winder", timeout_s=3600.0)
    s1c = extract_service(r1c, cfg["N_st"])
    gc.collect()
    r1f = fe.solve(build_service_case("trig_600_service", cfg["N_st"], h_pocket=0.28, h_bore=0.6, g_pocket=0.8), where="winder", timeout_s=3600.0)
    s1f = extract_service(r1f, cfg["N_st"])
    gc.collect()

    svc_conv = {}
    for skey in ("neck_bend_7075", "pocket_K_fillet_7075", "trigger_bore_bearing_7075", "trigger_pin_vm", "release_block_vm"):
        vc = s1c["spots"][skey]["vm_MPa"]
        vf = s1f["spots"][skey]["vm_MPa"]
        svc_conv[skey] = round(100.0 * (vf - vc) / vf, 2)

    v1c = s1c["spots"]["neck_bend_7075"]["vm_MPa"]
    v1f = s1f["spots"]["neck_bend_7075"]["vm_MPa"]
    chg1 = svc_conv["neck_bend_7075"]
    s1f["converged"] = all(abs(v) <= 5.0 for v in svc_conv.values())
    s1f["change_pct"] = chg1
    s1f["spot_convergence_pct"] = svc_conv
    s1f["convergence"] = (
        f"two-density smooth fields (h_pocket 0.56 -> 0.28 mm, h_bore 1.2 -> 0.6 mm): "
        f"neck {v1c} -> {v1f} MPa ({chg1:+.2f} %); "
        f"K-fillet {s1c['spots']['pocket_K_fillet_7075']['vm_MPa']} -> {s1f['spots']['pocket_K_fillet_7075']['vm_MPa']} MPa ({svc_conv['pocket_K_fillet_7075']:+.2f} %); "
        f"block {s1c['spots']['release_block_vm']['vm_MPa']} -> {s1f['spots']['release_block_vm']['vm_MPa']} MPa ({svc_conv['release_block_vm']:+.2f} %)"
    )
    s1f["peaks_by_pass"] = [{"pass": "coarse_h0.56", "vm": v1c, "nodes": s1c["n_nodes"]},
                            {"pass": "fine_h0.28", "vm": v1f, "nodes": s1f["n_nodes"]}]
    res["service_600_mu030_coarse"] = s1c
    res["service_600_mu030"] = s1f
    _save()

    # Additional service cases (verify linear scaling)
    for cname in ("600_mu015", "517_mu030", "517_mu015"):
        c_cfg = loads.CASES[cname]
        rs_c = fe.solve(build_service_case(f"trig_{cname}_service", c_cfg["N_st"], h_pocket=0.28, h_bore=0.6, g_pocket=0.8), where="winder", timeout_s=3600.0)
        res["cases"][f"service_{cname}"] = extract_service(rs_c, c_cfg["N_st"])
        _save()
        gc.collect()

    # Sensitivity: pin simply-supported span at |y| >= 6.0 (0.5 mm into plates, matching TRIG-HW)
    ry6 = fe.solve(build_service_case("trig_600_service_y60", cfg["N_st"], h_pocket=0.28, h_bore=0.6, g_pocket=0.8, plate_y0=6.0), where="winder", timeout_s=3600.0)
    res["sensitivity"]["service_pin_y60_600_mu030"] = extract_service(ry6, cfg["N_st"])
    _save()
    gc.collect()

    # 2. Dowel backstop bound: explicit two-density check (h_dowel 0.30 -> 0.18 mm) + 0.14 mm 3rd pass for flat-bottom hole corner
    r2c = fe.solve(build_dowel_bound_case("trig_600_dowel_c", cfg["N_st"], h_dowel=0.30), where="winder", timeout_s=3600.0)
    s2c = extract_dowel_bound(r2c, cfg["N_st"])
    gc.collect()
    r2f = fe.solve(build_dowel_bound_case("trig_600_dowel", cfg["N_st"], h_dowel=0.18), where="winder", timeout_s=3600.0)
    s2f = extract_dowel_bound(r2f, cfg["N_st"])
    gc.collect()
    r2ff = fe.solve(build_dowel_bound_case(
        "trig_600_dowel_ff", cfg["N_st"], h_dowel=0.14,
        refine=[{"at": [-198.076, 4.55, -0.856], "r": 0.45, "h": 0.14},
                {"at": [-198.076, -4.55, -0.856], "r": 0.45, "h": 0.14}],
    ), where="winder", timeout_s=3600.0)
    s2ff = extract_dowel_bound(r2ff, cfg["N_st"])
    gc.collect()
    v2c = s2c["spots"]["cheek_ligament_vm"]["vm_MPa"]
    v2f = s2f["spots"]["cheek_ligament_vm"]["vm_MPa"]
    chg2 = 100.0 * (v2f - v2c) / v2f
    s2f["converged"] = abs(chg2) <= 5.0
    s2f["change_pct"] = round(chg2, 2)
    s2f["convergence"] = f"two-density smooth fields (h_dowel 0.30 -> 0.18 mm): {v2c} -> {v2f} MPa ({chg2:+.1f} %)"
    s2f["peaks_by_pass"] = [{"pass": "coarse_h0.30", "vm": v2c, "nodes": s2c["n_nodes"]},
                            {"pass": "fine_h0.18", "vm": v2f, "nodes": s2f["n_nodes"]}]
    res["dowel_bound_600_mu030_coarse"] = s2c
    res["dowel_bound_600_mu030"] = s2f
    res["dowel_flat_corner_study"] = [
        {"density": "coarse", "h_dowel_mm": 0.30, "n_nodes": s2c["n_nodes"], "mem_GB": s2c["mem_GB"], "corner": s2c["spots"]["cheek_flat_bottom_corner_vm"]},
        {"density": "mid", "h_dowel_mm": 0.18, "n_nodes": s2f["n_nodes"], "mem_GB": s2f["mem_GB"], "corner": s2f["spots"]["cheek_flat_bottom_corner_vm"]},
        {"density": "fine", "h_dowel_mm": 0.14, "n_nodes": s2ff["n_nodes"], "mem_GB": s2ff["mem_GB"], "corner": s2ff["spots"]["cheek_flat_bottom_corner_vm"]},
    ]
    _save()
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
