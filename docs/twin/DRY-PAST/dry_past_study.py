"""DRY-PAST study: the dry fire past the brace crossing on the bow's solved past-brace geometry, and its margins.

    python docs/twin/DRY-PAST/dry_past_study.py [out.json]   (default docs/twin/DRY-PAST/dry_past.json; about 6 min)

Cases (twin build p2_pick: cam D drawn mass, 30 x 5 limbs, E 35 GPa, CAD Load string, nock kink 1.25):
- (a) the twin's knob B(-188.187, 27.677), the setting TWIN-RING ran;
- (b) Gabriel's knob setting (TENS-OPT section 3, in the CAD since CAD-A3) B(-190.50, 38.50), cable re-set to 0.770 %
  at full draw (TENS-OPT slot_dial.json delta_Ls);
- C, the (c) end of the slot B(-196.9545, 39.9895) (slot_leg.json), the worst setting for the cable path.
For each: the past-brace poses (``shot_dynamics.past_brace``), a stretch table on them, BAL-03's model run past
brace to the bow's first stop (``model.simulate(dry_fire_past_brace=True)``), and the same on the linear table
TWIN-RING used. (a) also: BAL-11's module with every term off (``losses.simulate_losses``, as TWIN-RING), the seam
width, mu held, the time step. EA band 75 / 150 / 300 / 600 / 1200 kN (assumed) for the capability.
Everything is simulated on assumed inputs (masses, EA, damping, rail friction, limb E 35 GPa).
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

X_LATCHED = -183.135
NOCK_KY, LEN_KY = 1.25, 3.5236
CASES = {
    "a": dict(knob=None, dLs=None, label="(a) twin build p2_pick, knob B(-188.187, 27.677)"),
    "b": dict(knob=(-190.5, 38.5), dLs=-3.2906240825523194,
              label="(b) Gabriel's knob setting B(-190.50, 38.50), in the CAD (CAD-A3)"),
    "C": dict(knob=(-196.9545, 39.9895), dLs=1.8361129366123004, label="C, the (c) end of the slot B(-196.95, 39.99)"),
}
DL_MM = [0.5 * i for i in range(0, 49)]  # braces of the string lengthened 0..24 mm: beta 0 to about -24.7 mm
DL_PHYS_MM = [0.5 * i for i in range(0, 97)]  # to 48 mm, for the physical-end table only
EA_BAND_KN = (75.0, 150.0, 300.0, 600.0, 1200.0)

# Stress per newton of the load each row follows, from the latest audited sizing of each part (MPa/N, allowable MPa).
# Cam rows: CAD-A's R0.2 roots, finest mesh (docs/as_size/cam_post_fe_r02.json h 0.15, cam_h1_fe_r02.json h 0.2).
ROWS = [
    # part, load key, MPa per N (or N per N for cords), allowable, source
    ("Cam primary post R4.0: post root R0.2 (FE)", "Tp", 0.60311, 503.0, "cam_post_fe_r02.json (CAD-A R0.2, h 0.15)"),
    ("Cam primary post: lug and pillar (FE)", "Tp", 0.44777, 503.0, "cam_post_fe_r02.json h 0.15"),
    ("Cam primary post: groove (FE)", "Tp", 0.27558, 503.0, "cam_post_fe_r02.json h 0.15"),
    ("Cam H1 boss R8: boss root R0.2 (FE)", "Ts", 0.29596, 503.0, "cam_h1_fe_r02.json (CAD-A R0.2, h 0.2)"),
    ("Cam primary lobe next to the H1 boss (FE)", "Ts", 0.22076, 503.0, "cam_h1_fe_r02.json h 0.2"),
    ("Cam H1: cable groove (FE)", "Ts", 0.09536, 503.0, "cam_h1_fe_r02.json h 0.2"),
    ("Cam H1: hole wall (FE)", "Ts", 0.08549, 503.0, "cam_h1_fe_r02.json h 0.2"),
    ("Primary string half, served eye (N vs 6000 N break, assumed)", "Tp", 1.0, 6000.0, "AS-SIZE section 2"),
    ("Cable, eyes on R8 / knob (N vs 7200 N break, assumed)", "Ts", 1.0, 7200.0, "AS-SIZE section 2"),
    ("Tensioner 7075 at (b): wing (FE)", "Ts", 322.0 / 1708.0, 503.0, "TENS-ROOT2 section 3, 322 MPa at 1708 N"),
    ("Tensioner 7075 at (b): root (FE)", "Ts", 233.0 / 1708.0, 503.0, "TENS-ROOT2 section 3, 233 MPa at 1708 N"),
    ("Tensioner 7075 at C: wing (FE)", "Ts", 440.0 / 1830.0, 503.0, "TENS-ROOT2 section 3, 440 MPa at 1830 N"),
    ("Tensioner 7075 at C: root (FE)", "Ts", 386.0 / 1830.0, 503.0, "TENS-ROOT2 section 3, 386 MPa at 1830 N"),
    ("Tensioner 7075, knob 2 mm down the leg: wing (FE)", "Ts", 445.0 / 1830.0, 503.0, "TENS-ROOT2 section 3"),
    ("Tensioner: slot-end bearing of the M6 shank (hand)", "Ts", 90.0 / 1830.0, 503.0, "TENS-ROOT2 section 7"),
    ("CableKnob 6061 lip, no preload (FE, cable part only)", "Ts", 0.115, 276.0, "AS-SIZE-FE 115 MPa per kN of cable"),
    ("CableKnob 7075 lip + 5 kN M6 preload (FE)", "Ts+5kN", 0.115, 503.0, "AS-SIZE-FE 115/kN cable + 33/kN preload"),
    ("6x25 axle pin, hardened dowel ISO 8734", "pin", 329.0 / 2146.0, 1300.0, "AS-SIZE section 2"),
    ("Cam bore 10: sleeve bearing", "pin", 32.0 / 2146.0, 503.0, "AS-SIZE section 2"),
    ("Cam bore 10: shear-out", "pin", 28.0 / 2146.0, 290.0, "AS-SIZE section 2"),
    ("Cam bore: 1.0 wall behind the hub groove", "pin", 102.0 / 2146.0, 503.0, "AS-SIZE section 2"),
    ("Bore sleeve CuSn8: pin bearing", "pin", 54.0 / 2146.0, 200.0, "AS-SIZE section 2"),
    ("LimbClamp axle half-bore: bearing (6061 allowable kept)", "pin", 89.0 / 2146.0, 276.0, "AS-SIZE section 2"),
    ("LimbClamp 7075 wall 3.0: half-bore blind-end corner (FE)", "clamp", 347.0 / 1985.0, 503.0,
     "AS-SIZE-FE 347 MPa at 1985 N"),
    ("LimbClamp 7075 wall 3.0: same, load on half the width (FE)", "clamp", 503.0 / 1.11 / 1985.0, 503.0,
     "AS-SIZE-FE margin 1.11 at 1985 N"),
    ("LimbClamp 7075: R1.5 exit edge (line contact)", "clamp", 228.0 / 1775.0, 840.0, "AS-SIZE section 2"),
]
KNOB_PRELOAD_MPA = 33.0 * 5.0  # AS-SIZE-FE: 33 MPa per kN of M6 preload, at 5 kN (its 3-5 kN recommendation)


def setup_case(name: str):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
    from px2_twin.sims.shot_dynamics.sim import family_setup
    from px2_twin.twin.build import _v, build_design, cam_mass_overrides, cam_polylines, load_definition

    c = CASES[name]
    defn = load_definition("p2_pick")
    design = build_design(defn)
    if c["knob"] is not None:
        design.limbs_strings.secondary_post_B = tuple(c["knob"])
        design.limbs_strings.delta_Ls_mm = float(c["dLs"])
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    polys = cam_polylines(defn, design)
    setup = family_setup(design, cad, NOCK_KY, LEN_KY, cam_mass_overrides(defn, design, cad), polys)
    dfn, pr = DRAW_SIM.solve_at_string_x(design, cad, [X_LATCHED], kink_y=LEN_KY, length_kink_y=LEN_KY,
                                         cam_polylines=polys)
    e_shot = float(pr[0].U_J) - float(dfn.brace.U_J)
    return design, cad, polys, setup, e_shot


def run_one(f, e_shot: float, dt_us: float = 0.5) -> dict:
    from px2_twin.sims.shot_dynamics.model import simulate

    r = simulate(f, 0.0, e_shot, X_LATCHED, dt_us=dt_us, dry_fire_past_brace=True)
    h = {k: np.asarray(v, float) for k, v in r.history.items()}
    out = {"at_crossing": {k: float(v) for k, v in r.at_brace.items()},
           "peaks": {}, "beta_min_mm": float(h["beta_mm"].min()), "s_min_mm": float(h["s_mm"].min()),
           "t_end_ms": float(r.t_end_ms), "energy_residual_max_mJ": 1e3 * float(r.energy_residual_max_J),
           "table_beta_min_mm": float(f.wrap["beta"][0]), "table_s_min_mm": float(f.wrap["s"][0])}
    for k in ("Tp", "Ts", "pin", "clamp", "cam", "limb_end"):
        out["peaks"][k] = {"N": float(r.stop_peaks[k]), "t_ms": float(r.stop_peaks_t_ms[k]),
                           "beta_mm": float(r.stop_peaks_beta_mm[k]), "s_mm": float(r.stop_peaks_s_mm[k])}
    # the clamp load along the limb end (TIP-PIN's N: < 0 pushes the limb into the end cap) past the crossing
    i_tip = f.ix["tip"]
    tips = np.radians([f.bow(b)[i_tip] for b in h["beta_mm"]])
    n_ax = h["clamp_x_N"] * np.cos(tips) + h["clamp_y_N"] * np.sin(tips)
    m = h["s_mm"] <= 0.0
    out["clamp_along_limb_after_crossing_N"] = {"max": float(n_ax[m].max()), "min": float(n_ax[m].min())} if m.any() else None
    out["history_every_10us"] = {k: h[k][::1].round(4).tolist() for k in ("t_s", "s_mm", "beta_mm", "Tp_N", "Ts_N",
                                                                          "pin_N", "clamp_N")}
    return out


def place(f, fam, pk: dict) -> dict:
    """Where a peak happens: the nock's x and the bow's pose at that beta."""
    row = f.bow(pk["beta_mm"])
    ix = f.ix
    return {"nock_x_B": float(fam.x_brace - pk["s_mm"]), "nock_forward_of_brace_mm": float(-pk["s_mm"]),
            "beta_mm": pk["beta_mm"], "axle_B": [round(row[ix["axx"]], 3), round(row[ix["axy"]], 3)],
            "cam_phi_deg": round(row[ix["phi"]], 3),
            "cam_turned_past_brace_deg": round(row[ix["phi"]] - float(fam.pts[0]["phi_deg"]), 3),
            "limb_tip_deg": round(row[ix["tip"]], 3)}


def margins(peaks: dict) -> list[dict]:
    out = []
    for part, key, c, allow, src in ROWS:
        if key == "Ts+5kN":
            load = peaks["Ts"]["N"]
            s = c * load + KNOB_PRELOAD_MPA
        else:
            load = peaks[key]["N"]
            s = c * load
        out.append({"part": part, "load": key, "load_N": round(load, 1), "stress": round(s, 1), "allowable": allow,
                    "margin": round(allow / s, 3), "source": src})
    return out


def capability(ea: list[float], loads: list[float], coef: float, allow: float) -> float | None:
    """AS-SIZE's rule: the EA at which coef x load reaches allow, log-linear in EA between band runs."""
    s = [coef * v for v in loads]
    for i in range(len(ea) - 1):
        if s[i] <= allow <= s[i + 1]:
            w = (math.log(allow) - math.log(s[i])) / (math.log(s[i + 1]) - math.log(s[i]))
            return float(math.exp(math.log(ea[i]) + w * (math.log(ea[i + 1]) - math.log(ea[i]))))
    return None if s[0] > allow else float("inf")


def main(out_path: str) -> None:
    from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
    from px2_twin.sims.shot_dynamics.model import Fields, build_wrap_table, family_beta
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table, solve_past_brace

    t0 = time.time()
    res: dict = {"note": ("simulated on assumed inputs (masses BAL-01 with the drawn cam D, EA, zeta, rail mu, limb E 35 "
                          "GPa); past-brace poses solved with draw_force's equations (shot_dynamics.past_brace)"),
                 "rows": [list(r) for r in ROWS], "cases": {}}
    for name in ("a", "b", "C"):
        design, cad, polys, setup, e_shot = setup_case(name)
        fam = setup.family
        beta = family_beta(fam)
        free_len = float(cad.limb.free_length_mm)
        poses = solve_past_brace(setup, design, cad, polys, DL_PHYS_MM if name == "a" else DL_MM)
        p_tab = [p for p in poses if p.dL_mm <= DL_MM[-1] + 1e-9]
        tab = past_wrap_table(fam, beta, setup.cam_polyline, p_tab, s_min=-40.0)
        lin = build_wrap_table(fam, beta, setup.cam_polyline, beta_neg=6.0, s_min=-40.0, band=None, keep_mask=True)
        case: dict = {"label": CASES[name]["label"], "E_shot_J": e_shot, "x_brace_B": float(fam.x_brace),
                      "brace": {k: fam.pts[0][k] for k in ("Tp_N", "Ts_N", "axle_xy", "phi_deg", "tip_deg", "U_J")},
                      "poses": [{k: (round(v, 5) if isinstance(v, float) else v) for k, v in p.__dict__.items()
                                 if k not in ("limb_xy",)} for p in poses],
                      "runs": {}}
        # the linear extrapolation it replaces, at the same beta (first 6 mm)
        f_lin = Fields(fam, 300e3, setup.cam_polyline, wrap_table=lin)
        cmp = []
        for p in p_tab:
            if -6.0 - 1e-9 <= p.beta_mm < 0.0:
                r = f_lin.bow(p.beta_mm)
                ix = f_lin.ix
                cmp.append({"beta_mm": round(p.beta_mm, 4),
                            "axle_diff_mm": round(math.hypot(r[ix["axx"]] - p.axle_xy[0], r[ix["axy"]] - p.axle_xy[1]), 4),
                            "phi_diff_deg": round(r[ix["phi"]] - p.phi_deg, 4), "tip_diff_deg": round(r[ix["tip"]] - p.tip_deg, 4),
                            "Tp_linear_N": round(r[ix["tp"]], 2), "Tp_solved_N": round(p.Tp_N, 2),
                            "ratio_linear": round(r[ix["ratio"]], 4), "ratio_solved": round(p.Ts_N / p.Tp_N, 4)})
        case["linear_vs_solved"] = cmp
        case["runs"]["linear EA 300"] = run_one(f_lin, e_shot)
        f300 = None
        for ea in EA_BAND_KN:
            f = fields_past_brace(setup, ea * 1e3, tab, p_tab, free_len)
            rr = run_one(f, e_shot)
            if ea == 300.0:
                f300 = f
                rr["peak_place"] = {k: place(f, fam, rr["peaks"][k]) for k in ("Tp", "Ts", "pin", "clamp")}
                rr["margins"] = margins(rr["peaks"])
            case["runs"][f"solved EA {ea:g}"] = rr
            print(name, ea, {k: round(v["N"], 1) for k, v in rr["peaks"].items()}, "bmin", round(rr["beta_min_mm"], 3),
                  "smin", round(rr["s_min_mm"], 2), f"{time.time() - t0:.0f}s", flush=True)
        ea_l = list(EA_BAND_KN)
        cap = {}
        for part, key, c, allow, _src in ROWS[:7]:
            cap[part] = capability(ea_l, [case["runs"][f"solved EA {e:g}"]["peaks"][key]["N"] for e in ea_l], c, allow)
        case["dry_fire_capability_EA_kN"] = cap
        if name == "a":
            sens = {}
            for lab, kw, dt in (("seam 0.5 mm", dict(seam_mm=0.5), 0.5), ("seam 2 mm", dict(seam_mm=2.0), 0.5),
                                ("mu held at brace", dict(hold_mu=True), 0.5), ("dt 0.25 us", {}, 0.25)):
                f = fields_past_brace(setup, 300e3, tab, p_tab, free_len, **kw)
                rr = run_one(f, e_shot, dt)
                sens[lab] = {k: round(v["N"], 2) for k, v in rr["peaks"].items()}
                sens[lab]["beta_min_mm"] = round(rr["beta_min_mm"], 4)
            # BAL-11's module, every term off (TWIN-RING's route), on the same solved fields
            lr = simulate_losses(f300, setup, LossOptions(), 0.0, e_shot, X_LATCHED, dt_us=0.5, dry_fire_past_brace=True)
            sens["losses module (BAL-11, terms off)"] = {k: round(float(v), 2) for k, v in lr.peaks.items()}
            sens["losses module (BAL-11, terms off)"].update(
                t_ms={k: round(float(v), 4) for k, v in lr.peaks_t_ms.items()}, beta_min_mm=round(lr.flags["beta_min_mm"], 4),
                left_tables_t_ms=lr.flags["left_tables_t_ms"], extrapolated_t_ms=lr.flags["extrapolated_t_ms"],
                residual_max_mJ=round(1e3 * lr.energy_residual_max_J, 3))
            case["sensitivity"] = sens
            print(json.dumps(sens), flush=True)
        for r in case["runs"].values():
            r.pop("history_every_10us", None) if r is not case["runs"]["solved EA 300"] else None
        res["cases"][name] = case
    res["secs"] = time.time() - t0
    Path(out_path).write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("done", res["secs"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / "dry_past.json"))
