"""SHOT-FLEX batch: BAL-11's four losses and the tip-free flex modes on p2_sized, 3 bolts x 3 EA, with convergence.

    SHOT_FLEX_SD=scratch/twin_cache/<p2_sized run_build json> PYTHONPATH=. python docs/ballistics/shot_flex/study.py <out.json> --workers 4 [--only tags] [--merge earlier.json]

One line per finished run on stdout. Everything simulated on assumed inputs (flex.py module doc).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from px2_twin.sims.shot_dynamics.losses import AXLE_MU_NOMINAL, ETA_CAP_HZ, eta_loss, limb_loss_from_eta  # noqa: E402

BOLTS = (154.0, 250.0, 400.0)
EAS = (158.9, 222.5, 270.2)  # p2_sized band (STR-MODEL, data/string_spec.json)
HYST = limb_loss_from_eta(30.0)  # BAL-11 nominal, (pi/4) eta(30 Hz)
HYST_HIGH = 0.5 * math.pi * eta_loss(ETA_CAP_HZ)  # BAL-11 'all, high': BAL-06's full loop at 320 Hz
CONFIGS = {
    "off": dict(),
    "modes": dict(n_modes=4),
    "string": dict(string_segments=8),
    "axle": dict(axle_mu=AXLE_MU_NOMINAL),
    "hyst": dict(limb_loss=HYST),
    "all": dict(n_modes=4, string_segments=8, axle_mu=AXLE_MU_NOMINAL, limb_loss=HYST),
}
STR_AXLE_HYST = dict(string_segments=8, axle_mu=AXLE_MU_NOMINAL, limb_loss=HYST)


def jobs() -> list[dict]:
    out = []
    for ea in EAS:
        for gr in BOLTS:
            out.append(dict(tag="bal03", gr=gr, ea=ea))
            for name, o in CONFIGS.items():
                out.append(dict(tag="cfg", name=name, gr=gr, ea=ea, opts=o))
            # flex: tip-free modes in place of BAL-11's clamped ones, with the other three losses
            out.append(dict(tag="flex", name="flex+3", gr=gr, ea=ea, opts=dict(STR_AXLE_HYST, n_modes=4),
                            flex=dict(n=4)))
            out.append(dict(tag="flex", name="flex only", gr=gr, ea=ea, opts=dict(n_modes=4), flex=dict(n=4)))
    # convergence and cross-checks at 154 gr, EA 222.5, flex only
    for k in (2, 4, 8):
        out.append(dict(tag="conv_modes", gr=154.0, ea=222.5, opts=dict(n_modes=k), flex=dict(n=k), k=k))
    for dt in (0.5, 0.25, 0.125):
        out.append(dict(tag="conv_dt", gr=154.0, ea=222.5, opts=dict(n_modes=4), flex=dict(n=4), dt=dt, k=dt))
    for nel in (20, 80):
        out.append(dict(tag="conv_elem", gr=154.0, ea=222.5, opts=dict(n_modes=4, n_elem=nel), flex=dict(n=4, n_el=nel),
                        k=nel))
    for f in (0.3, 0.8, 1.0):  # reference beta for n_F and the cam angle, fraction of the stroke (0.5 nominal)
        out.append(dict(tag="beta_ref", gr=154.0, ea=222.5, opts=dict(n_modes=4), flex=dict(n=4, ref=f), k=f))
    for s in (10.0, 100.0, 1000.0):  # rigid limit: EI x s -> BAL-03
        out.append(dict(tag="rigid", gr=154.0, ea=222.5, opts=dict(n_modes=4), flex=dict(n=4, ei=s), k=s))
    out.append(dict(tag="clampcheck", gr=154.0, ea=222.5, opts=dict(n_modes=4), flex=dict(n=4, cons="clamp")))
    for gr in BOLTS:  # high-damping flex: modal eta x 3 (full loop, upper)
        out.append(dict(tag="flex_eta3", gr=gr, ea=222.5, opts=dict(n_modes=4, modal_eta_scale=3.0),
                        flex=dict(n=4, eta3=True), k=3))
    # sensitivity (rule 2): axle mu over its band and BAL-06's full-loop hysteresis, 154 gr, every other loss nominal
    for mu in (0.05, 0.30):
        out.append(dict(tag="sens_axle", gr=154.0, ea=222.5, opts=dict(CONFIGS["all"], axle_mu=mu), k=mu))
    out.append(dict(tag="sens_hyst", gr=154.0, ea=222.5, opts=dict(CONFIGS["all"], limb_loss=HYST_HIGH), k=HYST_HIGH))
    return out


def _run(job: dict) -> dict:
    import flex
    from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
    from px2_twin.sims.shot_dynamics.model import family_beta, simulate

    c = flex.context()
    t0 = time.time()
    f = flex.fields(job["ea"])
    gr, e, x_l = job["gr"], c["e_shot"], c["x_l"]
    dt = job.get("dt", c["dt_us"])
    if job["tag"] == "bal03":
        from px2_twin.sims.shot_dynamics.sim import simulate_kwargs
        r = simulate(f, gr * flex.GRAIN_G, e, x_l, **simulate_kwargs(dt))
        return dict(job, v=r.v_bolt_mps, eff=r.efficiency, ke=r.KE_bolt_J, part=r.exit_partition_J,
                    res=r.energy_residual_max_J, secs=time.time() - t0)
    opts = dict(job["opts"])
    o = LossOptions(limb_t_mm=c["t_mm"], **opts)
    modes = None
    info = {}
    if "flex" in job:
        fj = job["flex"]
        bmax = float(family_beta(c["setup"].family)[-1])
        modes = flex.tip_free_modes(c["setup"], fj["n"], fj.get("n_el", 40), beta_ref=fj.get("ref", 0.5) * bmax,
                                    t_mm=c["t_mm"], ei_scale=fj.get("ei", 1.0), constrain=fj.get("cons", "nF"))
        if fj.get("eta3"):
            modes.eta = modes.eta * 3.0
        info = dict(freq=modes.freq_hz.tolist(), frac_max=float(modes.mass_frac_captured.max()),
                    nF=list(modes.tip["nF_tip"]), tip_m_g=modes.tip["m"] * 1e3, beta_ref=modes.tip["beta_ref"])
    r = simulate_losses(f, c["setup"], o, gr * flex.GRAIN_G, e, x_l, dt_us=dt, modes=modes)
    return dict(job, v=r.v_bolt_mps, eff=r.efficiency, ke=0.5 * gr * flex.GRAIN_G * 1e-3 * r.v_bolt_mps ** 2,
                part=r.exit_partition_J, res=r.energy_residual_max_J, modes_hz=r.modes_hz, t_exit=r.t_exit_ms,
                info=info, secs=time.time() - t0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, required=True)
    ap.add_argument("--only", default=None, help="comma list of tags")
    ap.add_argument("--merge", default=None, help="append the results to this earlier JSON at the end")
    a = ap.parse_args()
    js = jobs()
    if a.only:
        keep = set(a.only.split(","))
        js = [j for j in js if j["tag"] in keep]
    t0 = time.time()
    res = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(_run, j) for j in js]
        for fu in as_completed(futs):
            r = fu.result()
            res.append(r)
            print(f"{len(res)}/{len(js)} {r['tag']} {r.get('name', r.get('k', ''))} {r['gr']:.0f} gr EA {r['ea']} "
                  f"v {r['v']:.3f} eff {r['eff']:.4f} res {r['res'] * 1e3:.2f} mJ {r['secs']:.0f} s "
                  f"[{time.time() - t0:.0f} s]", flush=True)
            with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(res, fh, indent=1, default=float)
    if a.merge:  # the sensitivity runs were added to the batch JSON this way (shot_flex_runs.json)
        old = json.load(open(a.merge, encoding="utf-8"))
        with open(a.merge, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(old + res, fh, indent=1, default=float)


if __name__ == "__main__":
    main()
