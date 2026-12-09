"""FE-HANDLE: CalculiX on Winder for the loaded parts among the handle and remaining frame parts.

    python -m docs.fe.handle.fe_handle            # solve (checkpointed: a cached solve is never relaunched) + post
Writes docs/fe/handle/fe_handle_results.json. Geometry: the twin GLB parts (closed solids, frame B, export pose).

Loads (all from existing sims, never re-derived):
- ArmSpacer#1: hand force at the ArmSpacer grip, carriage_statics p2_pick hand peak E35 x 40/35 = 105.42 N
  (docs/fe/cocking/fe_cock_results.json -> loads.hand_peak_E40), direction from FE-COCK's stowed-lever transform.
- SliderBody_MidPlate2#1: (a) latched at the nut, TRIG-FIX latch values 517 N mu 0.30 (docs/fe/trig/loads.py CASES):
  nut pin, sear pin and trigger pivot pin forces by force balance of nut, sear and trigger block (sum = string F);
  (b) cocking, E40 rear stop: lever pivot reaction (fe_cock_results.json -> loads.rear_stop_E40.R_piv_vec_N).
  Share per plate: bound 0.5 of the total per side (as FE-COCK did for OutPlateV2); the thickness share of the side's
  three plates (MidPlateV2 4, MidPlate2 3, OutPlateV2 2 mm) is 1/3, i.e. 0.667 x the field values.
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
from docs.fe.trig import loads as TL  # noqa: E402

HERE = Path(__file__).resolve().parent
CKPT = HERE / "ckpt.json"
OUT = HERE / "fe_handle_results.json"
COCK = REPO / "docs" / "fe" / "cocking" / "fe_cock_results.json"
SIDE_SHARE = 0.5          # bound: MidPlate2 carries the whole per-side load (assumed)
THICK_SHARE = 1.0 / 3.0   # thickness share of a side's three plates (assumed, for the nominal line)
AL_6061 = 276.0


def _cr(r, f):
    return float(r[0] * f[1] - r[1] * f[0])


def latch_pin_forces(case: str = "517_mu030") -> dict:
    """Forces the nut, sear and trigger put on their pins (= on the plate stack), frame B x-z, N."""
    c = TL.CASES[case]
    F = np.array([c["F"], 0.0])
    N, Nst, mu = c["N_ns"], c["N_st"], c["mu"]
    on_nut = -N * TL.N_NS_XZ - mu * N * TL.T_NS_XZ          # sear on nut (normal + friction resisting release)
    r_nut = F + on_nut
    on_sear_blk = -Nst * TL.N_ST_XZ                          # trigger block (roller) on sear
    r_sear = -on_nut + on_sear_blk
    r_trig = -on_sear_blk                                    # trigger pivot pin takes the whole block force
    m_nut = _cr(TL.STRING_B - TL.NUT_PIVOT_B, F) + _cr(TL.CONTACT_NS_B - TL.NUT_PIVOT_B, on_nut)
    m_sear = _cr(TL.CONTACT_NS_B - TL.SEAR_PIVOT_B, -on_nut) + _cr(TL.CONTACT_ST_B - TL.SEAR_PIVOT_B, on_sear_blk)
    m_trig = _cr(TL.CONTACT_ST_B - TL.TRIG_PIVOT_B, r_trig)
    return dict(case=case, F_N=c["F"], N_ns_N=N, N_st_N=Nst, mu=mu,
                nut_pin=r_nut.tolist(), sear_pin=r_sear.tolist(), trig_pin=r_trig.tolist(),
                nut_pin_N=float(np.linalg.norm(r_nut)), sear_pin_N=float(np.linalg.norm(r_sear)),
                trig_pin_N=float(np.linalg.norm(r_trig)),
                sum_N=(r_nut + r_sear + r_trig).tolist(),
                moment_residual_Nmm=dict(nut=round(m_nut, 1), sear=round(m_sear, 1), trigger=round(m_trig, 1)),
                note=("force balance with TRIG-FIX N_ns/N_st; moment residuals (TRIG-FIX contact points vs the "
                      "frame-B vectors) are carried by nothing in this model: the nut pin magnitude is within "
                      "2.4 % of FE-TRIG's solved R_pin (953.4 N, 517 N mu 0.30)"))


def hand_force() -> dict:
    L = json.loads(COCK.read_text(encoding="utf-8"))["loads"]
    P, J, G, Rg = (np.array(L["pivot_B"]), np.array(L["J_stow_B"]), np.array(L["G_stow_B"]), L["Rg_mm"])
    out = {}
    for case in ("hand_peak_E40", "rear_stop_E40"):
        c = L[case]
        Jc = np.array(c.get("lever_joint_B", c.get("J")))
        u = np.array(c.get("u_coupler", c.get("u")))
        d = math.atan2(J[1] - P[1], J[0] - P[0]) - math.atan2(Jc[1] - P[1], Jc[0] - P[0])
        R = np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]])
        Cv = 0.5 * c["C_N"] * (R @ u)
        mC = (J[0] - P[0]) * Cv[1] - (J[1] - P[1]) * Cv[0]
        rg = (G - P) / Rg
        H = -math.copysign(c["hand_N"], mC) * np.array([-rg[1], rg[0]])   # whole hand force on the spacer
        out[case] = dict(hand_N=c["hand_N"], H_xz=H.tolist())
    out["rear_stop_E40"]["R_piv_vec_N"] = L["rear_stop_E40"]["R_piv_vec_N"]
    out["rear_stop_E40"]["R_piv_N"] = L["rear_stop_E40"]["R_piv_N"]
    out["source"] = "docs/fe/cocking/fe_cock_results.json loads (carriage_statics p2_pick, E35 x 40/35)"
    return out


def _check_eq(r) -> tuple[float, list[float]]:
    app = np.asarray(r["applied"], float)
    ra = r.get("reaction_audit") or {}
    reac = np.asarray(ra["total_reaction_N"], float) if ra.get("total_reaction_N") is not None else \
        np.sum(list(r["reactions"].values()), axis=0)
    res = app + reac
    return round(100.0 * float(np.linalg.norm(res)) / max(float(np.linalg.norm(app)), 1e-9), 4), res.round(4).tolist()


def _spot(X, vm, m):
    if not m.any():
        return None
    idx = np.where(m)[0]
    i = idx[int(np.argmax(vm[idx]))]
    return dict(vm_MPa=round(float(vm[i]), 2), at_B=[round(float(v), 3) for v in X[i]], n_nodes=int(len(idx)))


def _summary(r, spots: dict) -> dict:
    eq, res = _check_eq(r)
    return dict(name=r["name"], key=r["key"], where=r["where"], n_nodes=int(r["n_nodes"]),
                h=round(float(r["h"]), 4), h_at_peak=round(float(r["h_at_peak"]), 4),
                peak_vm_MPa=round(float(r["peak_vm"]), 2), peak_at_B=[round(float(v), 3) for v in r["peak_at"]],
                allowable_MPa=r["allowable"], u=round(float(r["u"]), 4),
                converged=bool(r["converged"]),
                change_pct=None if r["change_pct"] is None else round(float(r["change_pct"]), 2),
                convergence=r["convergence"], peaks_by_pass=r["peaks_by_pass"],
                applied_N=[round(float(v), 3) for v in r["applied"]], eq_err_pct=eq, eq_residual_N=res,
                linear=bool(r.get("linear", True)), warnings=list(r.get("warnings") or []), spots=spots)


# ------------------------------------------------------------------------------------------------ ArmSpacer
def armspacer_case(H_xz, mid: bool = False, body: bool = False) -> dict:
    top = {"box": [[-27.5, -4.4, -1.85], [-2.8, 4.4, -1.6]], "normal": [0, 0, 1], "tol": 0.05}
    ends = [{"plane": ["y", 4.5], "tol": 0.02}, {"plane": ["y", -4.5], "tol": 0.02}]
    case = dict(name="armspacer_hand_peak_e40", geometry={"part": "ArmSpacer#1"}, material="6061-T6",
                allowable=AL_6061, h=1.0, h_peak=0.12, converge=True,
                fix=[fe.fix(ends)],
                loads=[fe.force(top, [float(H_xz[0]), 0.0, float(H_xz[1])])])
    if mid:   # the clamped end faces are a support singularity: read the peak 1.5 mm or more inside them
        case.update(name="armspacer_hand_peak_e40_mid", peak_in={"box": [[-28.0, -3.0, -11.0], [-2.5, 3.0, -1.5]]})
    if body:  # ... and 1.1 mm or more below the loaded top face (the load-patch edge is singular too)
        case.update(name="armspacer_hand_peak_e40_body", peak_in={"box": [[-28.0, -3.0, -11.0], [-2.5, 3.0, -2.85]]})
    return case


def armspacer_post(r) -> dict:
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    mid = np.abs(X[:, 1]) <= 3.5
    out = dict(mid_span=_spot(X, vm, mid), holes=_spot(X, vm, mid & (
        (np.hypot(X[:, 0] + 8.71, X[:, 2] + 6.79) <= 2.6) | (np.hypot(X[:, 0] + 14.88, X[:, 2] + 6.81) <= 2.6))))
    del f, X, vm
    gc.collect()
    return out


# ------------------------------------------------------------------------------------------------ MidPlate2
NUT_C, SEAR_C, TRIG_C, LEVER_C = (-185.988, 16.0), (-195.434, 9.59), (-215.888, 6.0), (-229.888, 6.0)
BOLTS = [(-304.944, -0.163), (-299.296, 13.0), (-279.296, 13.0), (-272.627, 4.401)]   # M4, bore r 2.0 on the twin


def _bore(c, r=1.5, tol=0.12):
    return fe.cyl([c[0], 9.0, c[1]], [0, 1, 0], r, tol=tol)


def midplate2_case(kind: str, lp: dict, hf: dict, step: bool = False) -> dict:
    refine = [dict(at=[NUT_C[0], 9.0, NUT_C[1]], r=4.5, h=0.3), dict(at=[SEAR_C[0], 9.0, SEAR_C[1]], r=4.0, h=0.35),
              dict(at=[TRIG_C[0], 9.0, TRIG_C[1]], r=3.5, h=0.4), dict(at=[LEVER_C[0], 9.0, LEVER_C[1]], r=3.5, h=0.4)]
    refine += [dict(at=[b[0], 9.0, b[1]], r=3.5, h=0.5) for b in BOLTS]
    if kind == "latched":
        s = SIDE_SHARE
        loads = [fe.bearing(_bore(NUT_C), [s * lp["nut_pin"][0], 0.0, s * lp["nut_pin"][1]]),
                 fe.bearing(_bore(SEAR_C), [s * lp["sear_pin"][0], 0.0, s * lp["sear_pin"][1]]),
                 fe.bearing(_bore(TRIG_C), [s * lp["trig_pin"][0], 0.0, s * lp["trig_pin"][1]])]
        name = "midplate2_latched_517_mu030"
    else:
        rp = -np.asarray(hf["rear_stop_E40"]["R_piv_vec_N"], float) * SIDE_SHARE   # force ON the plate
        loads = [fe.bearing(_bore(LEVER_C), [float(rp[0]), 0.0, float(rp[1])])]
        name = "midplate2_rear_stop_e40"
    case = dict(name=name, geometry={"part": "SliderBody_MidPlate2#1"}, material="6061-T6", allowable=AL_6061,
                h=2.0, h_peak=0.08, converge=True, refine=refine,
                fix=[fe.fix([_bore(b, 2.0, 0.15) for b in BOLTS])], loads=loads)
    if step:  # the CAD's round bores (the twin's are 13-gons): the reference numbers
        tight = [dict(ld) for ld in loads]
        case = dict(case, name=name + "_step", geometry={"step": "docs/fe/inputs/SliderBody_MidPlate2_frameB.step"},
                    h=2.5, curvature=8)
        case["refine"] = [dict(r, h=max(r["h"], 0.35)) if r["h"] < 0.5 else dict(r, h=0.6) for r in refine]
        case["fix"] = [fe.fix([_bore(b, 2.0, 0.06) for b in BOLTS])]
        for ld in tight:
            for k in ("on",):
                if isinstance(ld.get(k), dict) and "tol" in ld[k]:
                    ld[k] = dict(ld[k], tol=0.06)
        case["loads"] = tight
    return case


def midplate2_post(r) -> dict:
    f = r.fields()
    X, vm = f["nodes"], f["vm"]

    def ring(c, rr):
        return np.hypot(X[:, 0] - c[0], X[:, 2] - c[1]) <= rr
    bolt = np.zeros(len(X), bool)
    for b in BOLTS:
        bolt |= ring(b, 2.8)
    out = dict(nut_pin_bore=_spot(X, vm, ring(NUT_C, 2.5)), sear_pin_bore=_spot(X, vm, ring(SEAR_C, 2.5)),
               trig_pin_bore=_spot(X, vm, ring(TRIG_C, 2.5)), lever_pivot_bore=_spot(X, vm, ring(LEVER_C, 2.5)))
    web = (X[:, 0] <= -235) & (X[:, 0] >= -268)
    out["web_x_-235_-268"] = _spot(X, vm, web)
    out["rear_bolts_held"] = _spot(X, vm, bolt)
    del f, X, vm
    gc.collect()
    return out


def main() -> dict:
    lp = latch_pin_forces("517_mu030")
    hf = hand_force()
    res = dict(task="FE-HANDLE", loads=dict(latch_517_mu030=lp, latch_600_mu030=latch_pin_forces("600_mu030"),
                                             cocking=hf, side_share=SIDE_SHARE, thickness_share=THICK_SHARE),
               solves={})
    for slot, case, post in (
            ("armspacer_hand_peak_e40", armspacer_case(hf["hand_peak_E40"]["H_xz"]), armspacer_post),
            ("armspacer_hand_peak_e40_mid", armspacer_case(hf["hand_peak_E40"]["H_xz"], mid=True), armspacer_post),
            ("armspacer_hand_peak_e40_body", armspacer_case(hf["hand_peak_E40"]["H_xz"], body=True), armspacer_post),
            ("midplate2_latched_517_mu030", midplate2_case("latched", lp, hf), midplate2_post),
            ("midplate2_rear_stop_e40", midplate2_case("cocking", lp, hf), midplate2_post),
            ("midplate2_latched_517_mu030_step", midplate2_case("latched", lp, hf, step=True), midplate2_post),
            ("midplate2_rear_stop_e40_step", midplate2_case("cocking", lp, hf, step=True), midplate2_post)):
        r = fe.checkpoint_solve(CKPT, slot, case, where="winder", post_fn=post)
        res["solves"][slot] = _summary(r, r.get("checkpoint_post") or {})
        print(f"{slot}: peak {r['peak_vm']:.2f} MPa at {np.round(r['peak_at'], 2).tolist()} u {r['u']:.4f} "
              f"change {r['change_pct']} eq {res['solves'][slot]['eq_err_pct']} %", flush=True)
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()
    return res


if __name__ == "__main__":
    main()
