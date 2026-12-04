"""Tip axial force on the limb at the LimbClamp, through the shot and a dry fire (p2_pick build, BAL-03 model).

Question (coordinator, 2026-12-04): does the axial force of the clamp + axle + cam assembly on the limb tip ever
reverse (pull the clamp off the limb) during the shot (154 / 250 / 400 gr) or a dry fire?

Method: nothing new. The twin's own shot model (px2_twin/sims/shot_dynamics/model.py ``simulate``) records, per side
(one cam = both limbs of that cam), ``clamp_x_N`` / ``clamp_y_N``: the load of the tip assembly on the limb at the
clamp = strings + cable on the cam, less the cam's inertia (Newton-Euler), less the tip rest's inertia (clamps,
spacer, pin, screws). It is resolved here on the limb tangent at the tip, t = (cos tip, sin tip), tip from the
static family at the same beta (the model slaves the tip pose to beta):

    N = clamp . t      (STR-08 / clamp_edge.tip_axial convention: N < 0 = pushes the limb end into the end cap)

Checked against the statics: at bd = bdd = 0 the same expression gives draw_force's -f . t(tip) on the family.

Run:  C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -I tip_axial.py   (from any folder; writes next to itself)
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
MAIN = Path(r"C:\PX2work\main")
sys.path.insert(0, str(MAIN))
OUT = Path(__file__).resolve().parent

import numpy as np  # noqa: E402

from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.sims.shot_dynamics.model import simulate  # noqa: E402
from px2_twin.sims.shot_dynamics.sim import GRAIN_G, family_setup, simulate_kwargs  # noqa: E402
from px2_twin.twin.build import _v, build_design, cam_mass_overrides, cam_polylines, load_definition  # noqa: E402

BUILD = "p2_pick"
E_SHOT_J = 15.067705616551006  # the twin payload's E_shot_J for p2_pick (nut-held latched state), cache 1.2.0


def axial_series(f, r) -> dict:
    h = r.history
    ix = f.ix
    t = np.asarray(h["t_s"]) * 1e3
    beta = np.asarray(h["beta_mm"])
    tip = np.radians([f.bow(b)[ix["tip"]] for b in beta])
    c, s = np.cos(tip), np.sin(tip)
    cl = np.asarray(h["clamp_x_N"]) * c + np.asarray(h["clamp_y_N"]) * s
    q = -np.asarray(h["clamp_x_N"]) * s + np.asarray(h["clamp_y_N"]) * c  # normal (shear) component on the limb
    st = np.asarray(h["cam_x_N"]) * c + np.asarray(h["cam_y_N"]) * s  # strings + cable on the cam
    pin = np.asarray(h["pin_x_N"]) * c + np.asarray(h["pin_y_N"]) * s
    return dict(t_ms=t, beta=beta, s=np.asarray(h["s_mm"]), Tp=np.asarray(h["Tp_N"]), Ts=np.asarray(h["Ts_N"]),
                contact=np.asarray(h["contact"]), N=cl, Q=q, N_strings=st, N_cam_inertia=pin - st, N_rest_inertia=cl - pin)


def first_stop_end(a: dict) -> int:
    """Index where the bow, past brace (beta < 0), turns back (beta rising): end of the first stop. Past it the
    lumped model is outside its checked range (dry fire) or ends anyway (bolts)."""
    b = a["beta"]
    neg = np.where(b < 0.0)[0]
    if not len(neg):
        return len(b) - 1
    i = int(neg[0])
    while i + 1 < len(b) and b[i + 1] <= b[i]:
        i += 1
    return i


def phase(a: dict, i0: int, i1: int) -> dict:
    N = a["N"][i0:i1 + 1]
    if not len(N):
        return {}
    k = int(np.argmax(N))
    j = int(np.argmin(N))
    dt = np.diff(a["t_ms"][i0:i1 + 1], append=a["t_ms"][i1])
    return dict(N_max_N=float(N[k]), t_max_ms=float(a["t_ms"][i0 + k]), beta_at_max=float(a["beta"][i0 + k]),
                Q_at_max_N=float(a["Q"][i0 + k]), Tp_at_max=float(a["Tp"][i0 + k]),
                N_min_N=float(N[j]), t_min_ms=float(a["t_ms"][i0 + j]), reversed_ms=float(dt[N > 0].sum()),
                t_from_ms=float(a["t_ms"][i0]), t_to_ms=float(a["t_ms"][i1]))


def summarize(name: str, a: dict) -> dict:
    N = a["N"]
    i_max = int(np.argmax(N))  # least compressive / most pulling
    i_min = int(np.argmin(N))
    pos = N > 0.0
    dur = 0.0
    if pos.any():
        dt = np.diff(a["t_ms"], append=a["t_ms"][-1])
        dur = float(dt[pos].sum())
    return dict(case=name, N_max_N=float(N[i_max]), t_at_max_ms=float(a["t_ms"][i_max]), beta_at_max=float(a["beta"][i_max]),
                s_at_max=float(a["s"][i_max]), Tp_at_max=float(a["Tp"][i_max]), Ts_at_max=float(a["Ts"][i_max]),
                parts_at_max=dict(strings=float(a["N_strings"][i_max]), cam_inertia=float(a["N_cam_inertia"][i_max]),
                                  rest_inertia=float(a["N_rest_inertia"][i_max])),
                N_min_N=float(N[i_min]), t_at_min_ms=float(a["t_ms"][i_min]), beta_at_min=float(a["beta"][i_min]),
                N_release_N=float(N[0]), N_end_N=float(N[-1]), t_end_ms=float(a["t_ms"][-1]), beta_end=float(a["beta"][-1]),
                beta_min=float(a["beta"].min()), reverses=bool(pos.any()), time_reversed_ms=dur,
                Tp_min_N=float(a["Tp"].min()), Ts_min_N=float(a["Ts"].min()), Q_at_max_N=float(a["Q"][i_max]))


def main() -> None:
    t0 = time.time()
    defn = load_definition(BUILD)
    design = build_design(defn)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    polys = cam_polylines(defn, design)
    cal = cam_mass_overrides(defn, design, cad)
    setup = family_setup(design, cad, float(_v(defn, "nock_kink_y")), float(_v(defn, "length_kink_y")), cal, polys)
    fam = setup.family
    x_l = float(_v(defn, "latched_x_B"))
    print(f"family built {time.time() - t0:.1f} s; bodies {fam.bodies}")

    # ---- static check of the sign: draw_force's own points (the nock-path family), N = f . t(tip)
    static = []
    for p in setup.df_out.points + list(setup.df_out.overtravel_points or []):
        th = math.radians(p.tip_deg) if getattr(p, "tip_deg", None) is not None else None
        if th is None:
            continue
        n = p.Fx_N * math.cos(th) + p.Fy_N * math.sin(th)
        static.append(dict(draw_mm=p.draw_mm, N_tip_N=n, axial_clamp_root_N=p.axial_clamp_N))
    b = setup.df_out.brace
    thb = math.radians(b.tip_deg)
    static.insert(0, dict(draw_mm=0.0, N_tip_N=b.Fx_N * math.cos(thb) + b.Fy_N * math.sin(thb),
                          axial_clamp_root_N=b.axial_clamp_N, brace=True))
    print("static (draw_force, per cam = both limbs): N = f.t(tip), <0 into the cap")
    for row in static[:: max(1, len(static) // 12)] + static[-3:]:
        print(f"  draw {row['draw_mm']:7.2f}  N_tip {row['N_tip_N']:8.1f}  (root compression {row['axial_clamp_root_N']})")

    results, series = [], {}
    cases = [("154 gr", 154.0, 300.0, 0.5), ("250 gr", 250.0, 300.0, 0.5), ("400 gr", 400.0, 300.0, 0.5),
             ("dry fire", 0.0, 300.0, 0.25),
             ("154 gr, EA 75", 154.0, 75.0, 0.5), ("154 gr, EA 1200", 154.0, 1200.0, 0.5),
             ("dry fire, EA 75", 0.0, 75.0, 0.25), ("dry fire, EA 1200", 0.0, 1200.0, 0.25),
             ("dry fire, dt 0.125", 0.0, 300.0, 0.125)]
    fields = {}
    for name, gr, ea, dt in cases:
        if ea not in fields:
            fields[ea] = setup.fields(ea * 1e3)
        f = fields[ea]
        kw = simulate_kwargs(dt)
        t1 = time.time()
        r = simulate(f, gr * GRAIN_G, E_SHOT_J, x_l, record_every_us=1.0, dry_fire_past_brace=(gr == 0.0), **kw)
        a = axial_series(f, r)
        sm = summarize(name, a)
        sm.update(v_mps=(r.v_bolt_mps if gr else r.nock_speed_brace_mps), clamp_peak_N=r.clamp_peak_N,
                  energy_residual_max_J=r.energy_residual_max_J, ea_kN=ea, dt_us=dt, secs=time.time() - t1)
        ib = int(np.argmax(a["beta"] <= 0.0)) if (a["beta"] <= 0.0).any() else len(a["beta"]) - 1
        ie = first_stop_end(a)
        sm["stroke"] = phase(a, 0, max(ib - 1, 0))  # release to the first arrival at brace
        sm["stop"] = phase(a, ib, ie)  # first stop: past brace until the bow turns back
        sm["after_stop"] = phase(a, ie + 1, len(a["beta"]) - 1) if ie + 1 < len(a["beta"]) else {}
        sm["valid_window_max_N"] = max(sm["stroke"].get("N_max_N", -1e9), sm["stop"].get("N_max_N", -1e9),
                                      sm["after_stop"].get("N_max_N", -1e9) if gr else -1e9)
        for ph in ("stroke", "stop", "after_stop"):
            d = sm[ph]
            if d:
                print(f"    {ph:10s} {d['t_from_ms']:6.3f}-{d['t_to_ms']:6.3f} ms: N_max {d['N_max_N']:8.1f} at {d['t_max_ms']:.3f} "
                      f"(beta {d['beta_at_max']:.2f}, shear {d['Q_at_max_N']:.1f}, Tp {d['Tp_at_max']:.1f}) N_min {d['N_min_N']:8.1f} "
                      f"at {d['t_min_ms']:.3f}; reversed {d['reversed_ms']:.3f} ms")
        results.append(sm)
        series[name] = a
        print(f"{name:18s} N_max {sm['N_max_N']:8.1f} N at {sm['t_at_max_ms']:.3f} ms (beta {sm['beta_at_max']:.2f}, s "
              f"{sm['s_at_max']:.1f}) | N_min {sm['N_min_N']:8.1f} at {sm['t_at_min_ms']:.3f} | release {sm['N_release_N']:.1f}"
              f" end {sm['N_end_N']:.1f} at {sm['t_end_ms']:.2f} ms beta_end {sm['beta_end']:.2f} beta_min {sm['beta_min']:.2f}"
              f" | reverses {sm['reverses']} ({sm['time_reversed_ms']:.3f} ms) | parts@max {sm['parts_at_max']}"
              f" | v {sm['v_mps']:.2f} | resid {sm['energy_residual_max_J']:.4f} J | {sm['secs']:.1f} s")

    (OUT / "tip_axial_results.json").write_text(json.dumps(dict(build=BUILD, E_shot_J=E_SHOT_J, static=static,
                                                                runs=results), indent=1), encoding="utf-8")
    # decimated series for plots / re-reading (every 10 us)
    ser = {k: {kk: np.asarray(v)[::10].round(4).tolist() for kk, v in a.items()} for k, a in series.items()}
    (OUT / "tip_axial_series.json").write_text(json.dumps(ser), encoding="utf-8")
    print(f"done {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
