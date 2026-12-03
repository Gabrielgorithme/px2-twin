"""BAL-04: after-shot loads on the STR-03 pick (cam D, 30 x 5 mm limbs), 154 / 250 / 400 gr and dry fire.

    python -m px2_twin.sims.shot_dynamics.after_shot_pick <out.json> [--workers 4]

BAL-03's model (peaks to the end of the stop) and BAL-11's option module (limb modes, 8 string segments, axle
friction, hysteresis; ring-down strain) on the pick's static family: draw_force with cam D passed as
``cam_polylines`` (``build_pick.cam_polylines_d``), string on the CAD Load path (length kink 3.5236), nock kink 1.25.
Static references are draw_force's own points on the same build. Masses are BAL-01's (frozen cam: cam D changes the
track, not the mass). Everything is simulated on assumed inputs (masses, EA 300 kN, zeta, mu, hysteresis, E 35 GPa).
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

PRESET = "str03_pick_camD_30x5"
X_LATCHED = -183.135
NOCK_KY, BUILD_LKY = 1.25, 3.5236
GRAIN_G = 0.06479891
BOLTS = (154.0, 250.0, 400.0, 0.0)
_CTX: dict = {}


def _init() -> None:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.sims.shot_dynamics.build import solve_family
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d

    d, cad = load_preset(PRESET), load_snapshot()
    polys = cam_polylines_d(d.solver.cam_polyline_step_mm)
    # nut-held energy (string bent at the nut kink = the sizing path), the shot's E
    dfn, pr = SIM.solve_at_string_x(d, cad, [X_LATCHED], kink_y=BUILD_LKY, length_kink_y=BUILD_LKY, cam_polylines=polys)
    e_shot = float(pr[0].U_J) - float(dfn.brace.U_J)
    # static references on the sizing path: full draw, rear stop (over-travel)
    pts = list(dfn.points) + list(dfn.overtravel_points or [])

    def ref(p) -> dict:
        return dict(draw_mm=p.draw_mm, Tp=p.Tp_N, Ts=p.Ts_N, axle=math.hypot(p.Fx_N, p.Fy_N), clamp=p.axial_clamp_N,
                    strain_pct=p.strain_total_pct, hook=p.hook_N)

    full, rear = ref(dfn.points[-1]), ref(max(pts, key=lambda p: p.draw_mm))
    # the shot's own family: nock kink 1.25 on the same string
    dff, _ = SIM.solve_at_string_x(d, cad, [], kink_y=NOCK_KY, length_kink_y=BUILD_LKY, cam_polylines=polys)
    s = solve_family(d, cad, NOCK_KY, BUILD_LKY, df_out=dff)
    s.cam_polyline = polys[0]
    _CTX.update(d=d, s=s, e=e_shot, ref=dict(full=full, rear=rear, latched_hook=float(pr[0].hook_N),
                                             latched_Tp=float(pr[0].Tp_N), latched_Ts=float(pr[0].Ts_N)), fields={})


def _fields(ea_kn: float, ext: bool):
    from px2_twin.sims.shot_dynamics.model import Fields, build_wrap_table, family_beta
    from px2_twin.sims.shot_dynamics.losses_study import S_MIN_RING

    s = _CTX["s"]
    key = (ea_kn, ext)
    if key not in _CTX["fields"]:
        if ext:
            if "wrap_ext" not in _CTX["fields"]:
                _CTX["fields"]["wrap_ext"] = build_wrap_table(s.family, family_beta(s.family), s.cam_polyline,
                                                              s_min=S_MIN_RING, band=None, keep_mask=True)
            _CTX["fields"][key] = Fields(s.family, ea_kn * 1e3, s.cam_polyline, wrap_table=_CTX["fields"]["wrap_ext"])
        else:
            _CTX["fields"][key] = s.fields(ea_kn * 1e3)
    return _CTX["fields"][key]


def _run(job: dict) -> dict:
    from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
    from px2_twin.sims.shot_dynamics.losses_study import NOMINAL, RING
    from px2_twin.sims.shot_dynamics.model import simulate

    t0 = time.time()
    s, gr, e = _CTX["s"], job["gr"], _CTX["e"] * job.get("escale", 1.0)
    f = _fields(job.get("ea", 300.0), job["kind"] == "ring")
    t_mm = float(_CTX["d"].limbs_strings.limb_thickness_mm)
    if job["kind"] == "bal03":
        r = simulate(f, gr * GRAIN_G, e, X_LATCHED)
        sp, kp = r.stop_peaks or {}, r.stroke_peaks or {}
        return dict(job, v=(r.v_bolt_mps if gr else r.nock_speed_brace_mps), eff=r.efficiency, t_exit=r.t_exit_ms,
                    peaks=dict(Tp=r.Tp_peak_N, Ts=r.Ts_peak_N, axle=r.axle_peak_N, clamp=r.clamp_peak_N),
                    stop=sp, stroke=kp, res=r.energy_residual_max_J, secs=time.time() - t0)
    o = LossOptions(limb_t_mm=t_mm, **dict(NOMINAL, **RING))
    r = simulate_losses(f, s, o, gr * GRAIN_G, e, X_LATCHED, dt_us=0.25, dry_fire_past_brace=(gr == 0.0))
    return dict(job, v=r.v_bolt_mps, eff=r.efficiency, t_exit=r.t_exit_ms,
                peaks=dict(r.peaks), peaks_t_ms=dict(r.peaks_t_ms), stroke=r.stroke_peaks, stop=r.stop_peaks,
                strain=r.strain, res=r.energy_residual_max_J, flags=r.flags, secs=time.time() - t0)


def jobs() -> list[dict]:
    # ring-down runs at dt 0.25 us: the dry fire trips the energy guard at 0.5 us (6.7 ms, 22 mJ) and holds at 0.25 and 0.125
    out = [dict(kind="ring", gr=g) for g in BOLTS] + [dict(kind="bal03", gr=g) for g in BOLTS]
    for ea in (75.0, 1200.0):  # EA band (assumed)
        out += [dict(kind="bal03", gr=g, ea=ea) for g in (154.0, 0.0)]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, required=True)
    a = ap.parse_args()
    t0 = time.time()
    js = jobs()
    order = sorted(range(len(js)), key=lambda i: 0 if js[i]["kind"] == "ring" else 1)
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init) as ex:
        res = list(ex.map(_run, [js[i] for i in order]))
    _init()
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dict(e_shot_J=_CTX["e"], ref=_CTX["ref"], runs=res, secs=time.time() - t0), fh, indent=1, default=float)


if __name__ == "__main__":
    main()
