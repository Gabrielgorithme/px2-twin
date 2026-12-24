"""SHOT-SEAM: the one-step force spike where the bow passes brace, its cause, and every load old against new.

    python -m docs.ballistics.seam.seam_study        writes seam.json and seam.png beside this file (about 5 min)

"old": k(beta) straight from the static family (k_seam_mm=0) and the stretch table computed to 15 mm behind the bow's
static draw. "new": the model as it is. Bows: BAL-04's pick (limb E 35, cam D) and the design case of the current bow
(p2_sized, limb E 37), the latter through docs/dryfire/sign/sign_study.py's own case. Loads per side, N: Tp string half,
Ts cable, pin cam on its axle, clamp tip assembly on the limb. Simulated on assumed inputs (cord EA, masses, damping, E)."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import numpy as np

from px2_twin.sims.shot_dynamics import model as M

HERE = Path(__file__).resolve().parent
GRAIN_G = 0.06479891
KEYS = ("Tp", "Ts", "pin", "clamp")
OLD_BAND = (40.0, 15.0)


def peaks(r) -> dict:
    return dict(peak={k: max(r.stop_peaks[k], r.stroke_peaks[k]) for k in KEYS}, stroke=dict(r.stroke_peaks), stop=dict(r.stop_peaks),
                clamp_t_ms=r.clamp_peak_t_ms, v=r.v_bolt_mps, KE=r.KE_bolt_J, res_J=r.energy_residual_max_J)


def two_fields(s, ea: float, w_old: dict, w_new: dict) -> dict:
    mk = lambda w, seam: M.Fields(s.family, ea, s.cam_polyline, wrap_table=w, k_seam_mm=seam)  # noqa: E731
    return {"old": mk(w_old, 0.0), "new": mk(w_new, M.K_SEAM_MM)}


def tables(s) -> tuple[dict, dict]:
    b = M.family_beta(s.family)
    return (M.build_wrap_table(s.family, b, s.cam_polyline, band=OLD_BAND), M.build_wrap_table(s.family, b, s.cam_polyline))


def real_angle_k(s, f, ea: float):
    """k(beta, s) and its two slopes with the string's lever arm on the cam taken at the string's real direction, the nock
    where it is, instead of where the static family has it."""
    from scipy.interpolate import RectBivariateSpline

    from px2_twin.sims.draw_force.sim import _lever_arm, _primary_wrap

    fam, (p1, s1, t1) = s.family, s.cam_polyline
    bg = f.wrap["beta"][f.wrap["beta"] < 12.0]
    sg = np.arange(-24.0, 70.0, 2.0)
    rat = np.empty((len(bg), len(sg)))
    for i, b in enumerate(bg):
        q = f.tab.at(float(b))
        ax = np.array([q[f.ix["axx"]], q[f.ix["axy"]]])
        for j, sn in enumerate(sg):
            a = _primary_wrap(p1, s1, t1, fam.kink_y, fam.pin_r, ax, q[f.ix["phi"]], fam.x_brace - sn + fam.pin_r)
            rat[i, j] = -_lever_arm(ax, a["t"], a["u"]) / q[f.ix["ds"]]
    sp = RectBivariateSpline(bg, sg, rat)

    def k(b: float, sn: float) -> tuple[float, float, float]:
        b, sn = min(b, 11.5), min(max(sn, -23.0), 67.0)
        r = float(sp(b, sn)[0, 0])
        d = fam.Lp + r * r * fam.Ls
        g = -2.0 * ea * r * fam.Ls / d ** 2
        return ea / d, g * float(sp(b, sn, dx=1)[0, 0]), g * float(sp(b, sn, dy=1)[0, 0])
    return k


def simulate_real_angle():
    """model.simulate with k(beta, s) and its force on the nock: a check, not the twin's model."""
    src = inspect.getsource(M.simulate)
    for a, b in (("        mu = row[I_MU] * 1e-3\n        # delta,", "        ks_ = 0.0\n        if b < 11.4:\n            k, dk, ks_ = f.K2(b, s)\n        mu = row[I_MU] * 1e-3\n        # delta,"),
                 ("            f_s = -2.0 * ten * ex\n            f_b", "            f_s = -2.0 * ten * ex - ks_ * delta * delta\n            f_b")):
        assert src.count(a) == 1
        src = src.replace(a, b)
    ns = dict(vars(M))
    exec(compile("from __future__ import annotations\n" + src, "simulate_real_angle", "exec"), ns)
    return ns["simulate"]


def main() -> None:
    from docs.dryfire.sign import sign_study as S
    from px2_twin.sims.shot_dynamics import after_shot_pick as A
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace

    out: dict = {"note": __doc__, "cause": {}, "pick": {}, "design": {}}
    A._init()
    s, e, xl = A._CTX["s"], A._CTX["e"], A.X_LATCHED
    w_old, w_new = tables(s)
    g250 = 250.0 * GRAIN_G
    f = two_fields(s, 300e3, w_old, w_new)
    trace = {}
    for tag in ("old", "new"):
        for dt in (0.5, 0.25):
            r = M.simulate(f[tag], g250, e, xl, dt_us=dt, record_every_us=0.5)
            out["cause"][f"{tag}, step {dt} us"] = peaks(r)
        h = r.history
        trace[tag] = {k: np.array(h[k]) for k in ("t_s", "clamp_N", "beta_mm", "s_mm", "delta_mm")}
    for w in (0.5, 2.0):
        ff = M.Fields(s.family, 300e3, s.cam_polyline, wrap_table=w_new, k_seam_mm=w)
        out["cause"][f"new, joined over {w} mm"] = peaks(M.simulate(ff, g250, e, xl))
    h = trace["old"]
    i = int(np.argmax(np.where(h["beta_mm"] > 0.0, h["clamp_N"], 0.0)))
    b, dl = float(h["beta_mm"][i]), float(h["delta_mm"][i])
    out["cause"]["at the spike"] = dict(t_ms=1e3 * h["t_s"][i], beta_mm=b, nock_s_mm=float(h["s_mm"][i]), stretch_mm=dl, **{
        f"dk_force_{t}_N": -f[t].tab.at(b)[f[t].ix["dk"]] * dl * dl for t in f})
    ff = f["old"]
    ff.K2 = real_angle_k(s, ff, 300e3)
    out["cause"]["string's lever at its real angle, 250 gr"] = peaks(simulate_real_angle()(ff, g250, e, xl, dt_us=1.0))
    out["cause"]["k past brace, N/mm: static family / real angle"] = [
        [float(v), ff.tab.at(v)[ff.ix["k"]], ff.K2(v, float(np.interp(-v, -h["beta_mm"][: i + 200], h["s_mm"][: i + 200])))[0]]
        for v in (0.5, 0.2, 0.05, 0.0, -0.05)]
    for ea in (75.0, 222.5, 300.0, 313.0, 1200.0):
        ff = two_fields(s, ea * 1e3, w_old, w_new)
        for gr in (154.0, 190.0, 250.0, 400.0, 0.0):
            out["pick"][f"EA {ea:g} kN, {f'{gr:g} gr' if gr else 'dry fire to the crossing'}"] = {
                t: peaks(M.simulate(ff[t], gr * GRAIN_G, e, xl)) for t in ff}
    S.SCR.mkdir(parents=True, exist_ok=True)
    for lim in ("E37", "E35"):
        S.build_case(lim)
        c = S.load(float(lim[1:]))
        s2 = c["setup"]
        t2 = tables(s2)
        for ea in (222.5, 312.8):
            ff = two_fields(s2, ea * 1e3, *t2)
            for gr in (154.0, 190.0, 250.0, 400.0):
                out["design"][f"{lim}, EA {ea:g} kN, {gr:g} gr"] = {t: peaks(M.simulate(ff[t], gr * GRAIN_G, c["e_shot"], c["x_l"])) for t in ff}
            dry = {}
            for t, seam in (("old", 0.0), ("new", M.K_SEAM_MM)):
                keep = M.Fields.__init__.__defaults__
                M.Fields.__init__.__defaults__ = keep[:-1] + (seam,)  # fields_past_brace builds its own Fields
                try:
                    fd = fields_past_brace(s2, ea * 1e3, c["dry"]["new"], c["poses"], c["free"])
                finally:
                    M.Fields.__init__.__defaults__ = keep
                dry[t] = peaks(S.whole(M)(fd, 0.0, c["e_shot"], c["x_l"], dry_fire_past_brace=True, t_max_ms=S.T_END_MS))
            out["design"][f"{lim}, EA {ea:g} kN, dry fire"] = dry
    (HERE / "seam.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8", newline="\n")
    figure(trace)


def figure(trace: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=130)
    for t, col, lw in (("old", "#c0392b", 1.4), ("new", "#1f5fa8", 2.0)):
        h = trace[t]
        m = (h["t_s"] > 7.4e-3) & (h["t_s"] < 8.3e-3)
        ax.plot(h["t_s"][m] * 1e3, h["clamp_N"][m], color=col, lw=lw, label=t)
    ax.set(xlabel="time after release, ms", ylabel="limb tip on the limb, N per side", title="250 gr shot: the spike sits where the bow passes brace")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(HERE / "seam.png")


if __name__ == "__main__":
    main()
