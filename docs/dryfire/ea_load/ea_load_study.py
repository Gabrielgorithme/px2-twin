"""DRYFIRE-EA-LOAD: dry-fire loads on today's p2_sized at the real cord's stiffness, crossing and true peak.

    python -m docs.dryfire.ea_load.ea_load_study repro   DRY-LOADS' EA 222.5 row on the build it was made on (b6a9d064)
    python -m docs.dryfire.ea_load.ea_load_study today   today's p2_sized, limb E 37 (design case) and 35 GPa
    python -m docs.dryfire.ea_load.ea_load_study sens    today's, E 35, EA 222.5: seam width, held mu, pose step
    python -m docs.dryfire.ea_load.ea_load_study table   the markdown table from ea_load.json

The chain is DRY-LOADS' (docs/dryfire/dry_loads_study.py: family, nut-held energy, solved past-brace poses), with
the past-brace limb on the build's own root (px2_twin/sims/shot_dynamics/past_brace.py). Every row runs at a step of
0.5 us (the twin's) and 0.25 us. Simulated on assumed inputs (EA, masses, damping, limb E). Loads per side, N:
Tp one string half, Ts one cable, pin the cam on its axle, clamp the tip assembly on the limb."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "ea_load.json"
OLD_COMMIT = "b6a9d064"  # DRY-LOADS' study commit: the p2_sized its table was made on (rigid clamp, no tip mass record)
FACTOR, FACTOR_LO, FACTOR_HI = 1.15, 1.04, 1.25  # SOURCES.md, assumed (sourced)
EA_TOP = 272.0
EAS = {"222.5": 222.5, "272": EA_TOP, "272 x factor": EA_TOP * FACTOR, "1200": 1200.0,
       "222.5 x factor": 222.5 * FACTOR, "272 x factor low": EA_TOP * FACTOR_LO,
       "272 x factor high": EA_TOP * FACTOR_HI, "140": 140.0}
KEYS = ("Tp", "Ts", "pin", "clamp")
DTS = (0.5, 0.25)
T_END_MS = 8.5  # the first stop is over by 8.1 ms (the bow back at brace); the rebound after it is not modelled, and
#                 left to run it can carry the slack string's nock off the stretch table (DRY-LOADS A.2)


def definition(old: bool) -> dict:
    if not old:
        from px2_twin.twin.build import load_definition

        return load_definition("p2_sized")
    txt = subprocess.run(["git", "show", f"{OLD_COMMIT}:data/twin/builds/p2_sized.json"], cwd=REPO, check=True,
                         capture_output=True).stdout.decode("utf-8")
    return json.loads(txt)


def setup_case(defn: dict, e_gpa: float) -> dict:
    """Family, nut-held shot energy and past-brace poses of a build definition, as the twin builds them."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
    from px2_twin.sims.draw_force.sim import limb_frame_cad
    from px2_twin.sims.shot_dynamics.model import family_beta
    from px2_twin.sims.shot_dynamics.past_brace import past_wrap_table, solve_past_brace
    from px2_twin.sims.shot_dynamics.sim import family_setup
    from px2_twin.twin.build import _v, build_design, cam_mass_overrides, cam_polylines, nock_kink, string_seats

    design = build_design(defn)
    design.limbs_strings.E_GPa = float(e_gpa)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    polys = cam_polylines(defn, design)
    lky, x_l = float(_v(defn, "length_kink_y")), float(_v(defn, "latched_x_B"))
    nky, nkr = nock_kink(defn)
    nut = string_seats(defn)["nut"]
    setup = family_setup(design, cad, nky, lky, cam_mass_overrides(defn, design, cad), polys, nkr)
    dfn, pr = DRAW_SIM.solve_at_string_x(design, cad, [x_l], kink_y=nut.kink_y_B, length_kink_y=lky,
                                         cam_polylines=polys, kink_r=nut.kink_r_mm)
    e_shot = float(pr[0].U_J) - float(dfn.brace.U_J)
    fam = setup.family
    poses = solve_past_brace(setup, design, cad, polys, [0.5 * i for i in range(97)])
    tab = past_wrap_table(fam, family_beta(fam), setup.cam_polyline, poses, s_min=-80.0)
    return dict(setup=setup, e_shot=e_shot, x_l=x_l, poses=poses, tab=tab,
                free=float(limb_frame_cad(design, cad).limb.free_length_mm))


def checks(c: dict) -> dict:
    """The poses against the family they continue: gap at brace, virtual work, room left at the far end."""
    b, ps = c["setup"].family.pts[0], c["poses"]
    vw = [((p.U_J - q.U_J) * 1e3) / ((p.Tp_N + q.Tp_N) * (p.beta_mm - q.beta_mm)) - 1.0 for p, q in zip(ps, ps[1:])]
    return {"n_poses": len(ps), "beta_last_mm": ps[-1].beta_mm,
            "axle_gap_at_brace_mm": float(np.hypot(ps[0].axle_xy[0] - b["axle_xy"][0],
                                                   ps[0].axle_xy[1] - b["axle_xy"][1])),
            "Tp_brace_family_N": b["Tp_N"], "Tp_brace_pose_N": ps[0].Tp_N,
            "limb_points_family": len(b["limb_xy"]), "limb_points_pose": len(ps[0].limb_xy),
            "virtual_work_error_max": float(np.abs(vw).max()),
            "virtual_work_error_max_to_beta_-10": float(max(abs(v) for v, q in zip(vw, ps[1:]) if q.beta_mm > -10.0))}


def run(c: dict, ea_kn: float, dt: float) -> dict:
    from px2_twin.sims.shot_dynamics.model import simulate
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace
    from px2_twin.sims.shot_dynamics.sim import simulate_kwargs

    kw = simulate_kwargs(dt)
    tw = simulate(c["setup"].fields(ea_kn * 1e3), 0.0, c["e_shot"], c["x_l"], **kw)
    f = fields_past_brace(c["setup"], ea_kn * 1e3, c["tab"], c["poses"], c["free"])
    r = simulate(f, 0.0, c["e_shot"], c["x_l"], dry_fire_past_brace=True, t_max_ms=T_END_MS, **kw)
    h = {k: np.asarray(v, float) for k, v in r.history.items()}
    # strain rate of the cord while it loads up to the peak (10 to 90 % of peak, records every 10 us)
    rate = {}
    for k in ("Tp", "Ts"):
        a = h[k + "_N"]
        i = int(np.argmax(np.where(h["t_s"] * 1e3 <= r.stop_peaks_t_ms[k] + 0.02, a, 0.0)))
        lo = int(np.where(a[:i + 1] <= 0.1 * a[i])[0][-1]) if (a[:i + 1] <= 0.1 * a[i]).any() else 0
        hi = int(np.where(a[:i + 1] <= 0.9 * a[i])[0][-1])
        dt_s = h["t_s"][hi] - h["t_s"][lo]
        rate[k] = float((a[hi] - a[lo]) / (ea_kn * 1e3) / dt_s) if dt_s > 0 else None
    return {"crossing": {k: float(tw.at_brace[k]) for k in KEYS}, "peak": {k: float(r.stop_peaks[k]) for k in KEYS},
            "crossing_t_ms": float(tw.at_brace["t_ms"]), "peak_t_ms": {k: float(r.stop_peaks_t_ms[k]) for k in KEYS},
            "beta_min_mm": float(h["beta_mm"].min()), "s_min_mm": float(h["s_mm"].min()),
            "strain_rate_per_s": rate, "energy_residual_mJ": 1e3 * float(r.energy_residual_max_J)}


def whole_window(c: dict, ea_kn: float) -> dict:
    """Check that the peak is not cut short: ``simulate`` ends a dry fire at the first instant nock and bow both move
    back, which at some EA comes between the first stop's two cable maxima. The same function with that end taken
    out, to T_END_MS: its peaks and every cable maximum above 800 N (t ms, Ts N, beta mm)."""
    import inspect

    from px2_twin.sims.shot_dynamics import model
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace
    from px2_twin.sims.shot_dynamics.sim import simulate_kwargs

    src, end = inspect.getsource(model.simulate), "(s < 0.0 and sd > 0.0 and bd > 0.0) or "
    assert src.count(end) == 1
    ns = dict(vars(model))
    exec(compile("from __future__ import annotations\n" + src.replace(end, ""), "simulate_whole", "exec"), ns)
    f = fields_past_brace(c["setup"], ea_kn * 1e3, c["tab"], c["poses"], c["free"])
    r = ns["simulate"](f, 0.0, c["e_shot"], c["x_l"], dry_fire_past_brace=True, t_max_ms=T_END_MS, **simulate_kwargs())
    t, ts, b = (r.history[k] for k in ("t_s", "Ts_N", "beta_mm"))
    return {"peak": {k: float(r.stop_peaks[k]) for k in KEYS},
            "Ts_maxima": [[round(t[j] * 1e3, 2), round(ts[j], 1), round(b[j], 2)] for j in range(1, len(ts) - 1)
                          if ts[j - 1] < ts[j] >= ts[j + 1] and ts[j] > 800.0]}


def case(name: str, defn: dict, e_gpa: float, eas: dict) -> dict:
    t0 = time.time()
    c = setup_case(defn, e_gpa)
    out = {"limb_E_GPa": e_gpa, "E_shot_J": c["e_shot"], "checks": checks(c), "rows": {}}
    print(name, f"E_shot {c['e_shot']:.3f} J", out["checks"], f"{time.time() - t0:.0f}s", flush=True)
    for lab, ea in eas.items():
        rows = {f"dt {dt:g} us": run(c, ea, dt) for dt in DTS}
        a, b = (rows[f"dt {dt:g} us"] for dt in DTS)
        step = max(abs(a[w][k] / b[w][k] - 1.0) for w in ("crossing", "peak") for k in KEYS)
        w = whole_window(c, ea)
        out["rows"][lab] = {"EA_kN": ea, **rows, "step_vs_half_step_max": step, "whole_first_stop": w,
                            "whole_vs_run_max": max(abs(w["peak"][k] / a["peak"][k] - 1.0) for k in KEYS)}
        print(name, lab, f"EA {ea:.1f}", {w: {k: round(b[w][k]) for k in KEYS} for w in ("crossing", "peak")},
              f"beta {b['beta_min_mm']:.2f} step {step:.1e} whole {out['rows'][lab]['whole_vs_run_max']:.1e} rate {b['strain_rate_per_s']}", f"{time.time() - t0:.0f}s",
              flush=True)
    return out


def save(d: dict) -> None:
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


def table(d: dict) -> str:
    lines = ["| limb E | case | EA kN | crossing Tp / Ts | axle | tip | true peak Tp / Ts | axle | tip | step vs half |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for c in d["today"].values():
        for lab, r in c["rows"].items():
            x, p = r["dt 0.25 us"]["crossing"], r["dt 0.25 us"]["peak"]
            lines.append(f"| {c['limb_E_GPa']:g} | {lab} | {r['EA_kN']:.4g} | {x['Tp']:.0f} / {x['Ts']:.0f} | {x['pin']:.0f} | "
                         f"{x['clamp']:.0f} | {p['Tp']:.0f} / {p['Ts']:.0f} | {p['pin']:.0f} | {p['clamp']:.0f} | "
                         f"{100 * r['step_vs_half_step_max']:.2f} % |")
    return "\n".join(lines)


def main(what: str) -> None:
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    d["note"] = ("DRYFIRE-EA-LOAD: simulated on assumed inputs; loads per side in N; Tp string half, Ts cable, pin axle, "
                 "clamp tip assembly on the limb; stiffening factor assumed (sourced, SOURCES.md)")
    d["factor"] = {"nominal": FACTOR, "band": [FACTOR_LO, FACTOR_HI], "label": "assumed (sourced)"}
    if what == "repro":
        ref = json.loads((REPO / "docs/dryfire/dry_loads.json").read_text(encoding="utf-8"))["cases"]["b E35"]["runs"]["222.5"]
        c = case("old build", definition(True), 35.0, {"222.5": 222.5})
        got = c["rows"]["222.5"]["dt 0.5 us"]
        c["dry_loads_row"] = {"crossing": {k: ref["dry twin"]["at_crossing"][k] for k in KEYS},
                              "peak": {k: ref["dry solved"]["stop"][k] for k in KEYS}}
        c["max_rel_diff"] = max(abs(got[w][k] / c["dry_loads_row"][w][k] - 1.0) for w in ("crossing", "peak") for k in KEYS)
        c["commit"] = OLD_COMMIT
        print("against DRY-LOADS:", c["dry_loads_row"], "max diff", c["max_rel_diff"])
        d["repro_dry_loads"] = c
    elif what == "today":
        d.setdefault("today", {})
        for e in (37.0, 35.0):
            d["today"][f"E{e:g}"] = case(f"today E{e:g}", definition(False), e, EAS)
            save(d)
    elif what == "sens":
        from px2_twin.sims.shot_dynamics.model import family_beta, simulate
        from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table
        from px2_twin.sims.shot_dynamics.sim import simulate_kwargs

        c = setup_case(definition(False), 35.0)
        s, ps = c["setup"], c["poses"]
        tab2 = past_wrap_table(s.family, family_beta(s.family), s.cam_polyline, ps[::2], s_min=-80.0)
        d["sensitivity_E35_EA222.5"] = {}
        for lab, (tab, pp, kw) in {"base": (c["tab"], ps, {}), "seam 0.5 mm": (c["tab"], ps, {"seam_mm": 0.5}),
                                   "seam 2 mm": (c["tab"], ps, {"seam_mm": 2.0}),
                                   "mu held at brace": (c["tab"], ps, {"hold_mu": True}),
                                   "poses every 1 mm": (tab2, ps[::2], {})}.items():
            r = simulate(fields_past_brace(s, 222.5e3, tab, pp, c["free"], **kw), 0.0, c["e_shot"], c["x_l"],
                         dry_fire_past_brace=True, t_max_ms=T_END_MS, **simulate_kwargs())
            d["sensitivity_E35_EA222.5"][lab] = {k: float(r.stop_peaks[k]) for k in KEYS}
            print(lab, d["sensitivity_E35_EA222.5"][lab], flush=True)
    else:
        print(table(d))
        return
    save(d)


if __name__ == "__main__":
    main(sys.argv[1])
