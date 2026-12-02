"""BAL-11 study: the losses BAL-03 lacks, term by term, against BAL-06's efficiency band.

    python -m px2_twin.sims.shot_dynamics.losses_study <out.txt> [--workers 4]

Build case of BAL-03 (frozen preset, E 35 GPa assumed, STR-11 build string, nock kink 1.25, E 19.567 J, EA 300 kN,
latched x -183.135). Every number printed is simulated on assumed inputs (masses BAL-01, EA, zeta, mu, loss
factor). Explicit worker count (lane.md: at most 4 on Winder).
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

from px2_twin.sims.shot_dynamics.losses import (AXLE_MU_NOMINAL, ETA_CAP_HZ, LossOptions, eta_loss,
                                                limb_loss_from_eta)

PRESET = "frozen_2026_11_29"
X_LATCHED = -183.135
NOCK_KY, BUILD_LKY = 1.25, 3.5236
E_SHOT = 19.567
GRAIN_G = 0.06479891
BOLTS = (154.0, 250.0, 400.0, 0.0)
F_LAUNCH_HZ = 30.0  # a launch of about 8 ms taken as a quarter period (BAL-03 exit 8.2-9.2 ms)
E30, E40 = 16.771, 22.362  # E above brace at limb E 30 / 40 GPa (draw_force, simulated; BAL-03 study section 5)
BAL06 = {154.0: (0.35, 0.54, 0.86), 250.0: (0.55, 0.70, 0.86)}  # low / mid / ceiling (BAL-06, merged evidence)

HYST_NOM = limb_loss_from_eta(F_LAUNCH_HZ)
HYST_LOW = limb_loss_from_eta(0.0)
HYST_HIGH = 0.5 * math.pi * eta_loss(ETA_CAP_HZ)  # BAL-06's top: the full loop at 320 Hz

CONFIGS = {
    "off (BAL-03)": dict(),
    "limb modes 4": dict(n_modes=4),
    "string 8 segments": dict(string_segments=8),
    f"axle mu {AXLE_MU_NOMINAL}": dict(axle_mu=AXLE_MU_NOMINAL),
    f"hysteresis {HYST_NOM:.4f}": dict(limb_loss=HYST_NOM),
    "all, nominal": dict(n_modes=4, string_segments=8, axle_mu=AXLE_MU_NOMINAL, limb_loss=HYST_NOM),
    "all, low": dict(n_modes=4, string_segments=8, axle_mu=0.05, limb_loss=HYST_LOW),
    "all, high": dict(n_modes=4, string_segments=8, axle_mu=0.30, limb_loss=HYST_HIGH, modal_eta_cap_hz=None),
    # audit BAL-11.1 observation 1: BAL-06's own nominal launch share (1.2 % of E) instead of (pi/4) eta
    "all, hyst BAL-06 1.2 %": dict(n_modes=4, string_segments=8, axle_mu=AXLE_MU_NOMINAL, limb_loss=0.012),
}
NOMINAL = CONFIGS["all, nominal"]

_SETUP = None
EA_SWEEP_KN = (75.0, 150.0, 300.0, 600.0, 1200.0)  # BAL-03's EA band (assumed)
S_MIN_RING = -150.0  # wrap table forward of brace for the ring-down runs (the nock swings forward once free)
# audit BAL-11.2 F1: the ring-down table is computed at every grid point (no band around the static draw), and
# carries the mask of computed cells; a run that enters a cell the wrap routine did not compute stops, flagged
RING = dict(ringdown=True, t_after_ms=150.0, seg_hermite=True)  # per-shot strain: until rung down, cap 150 ms;
# energy-consistent string grid (audit BAL-11.2 F1)
_FIELDS: dict = {}


def _init() -> None:
    global _SETUP
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.shot_dynamics.build import solve_family

    d = load_preset(PRESET)
    s = solve_family(d, load_snapshot(), NOCK_KY, BUILD_LKY)
    _SETUP = (s, s.fields(300e3), float(d.limbs_strings.limb_thickness_mm))


def _fields(ea_kn: float, ext: bool):
    """Fields at one EA; ext: on the wrap table extended to S_MIN_RING (built once per worker)."""
    from px2_twin.sims.shot_dynamics.model import Fields, build_wrap_table, family_beta

    s, f, _ = _SETUP
    if not ext and ea_kn == 300.0:
        return f
    key = (ea_kn, ext)
    if key not in _FIELDS:
        if ext:
            if "wrap_ext" not in _FIELDS:
                _FIELDS["wrap_ext"] = build_wrap_table(s.family, family_beta(s.family), s.cam_polyline,
                                                       s_min=S_MIN_RING, band=None, keep_mask=True)
            _FIELDS[key] = Fields(s.family, ea_kn * 1e3, s.cam_polyline, wrap_table=_FIELDS["wrap_ext"])
        else:
            _FIELDS[key] = s.fields(ea_kn * 1e3)
    return _FIELDS[key]


def _run(job: dict) -> dict:
    from px2_twin.sims.shot_dynamics.losses import simulate_losses
    from px2_twin.sims.shot_dynamics.model import simulate

    s, _, t_mm = _SETUP
    f = _fields(job.get("ea", 300.0), job.get("ext", False))
    t0 = time.time()
    gr = job["gr"]
    if job.get("bal03"):
        r = simulate(f, gr * GRAIN_G, E_SHOT, X_LATCHED, dt_us=job.get("dt", 0.5))
        return dict(job, v=(r.v_bolt_mps if gr > 0 else r.nock_speed_brace_mps), eff=r.efficiency,
                    peaks={"Tp": r.Tp_peak_N, "Ts": r.Ts_peak_N, "pin": r.axle_peak_N, "clamp": r.clamp_peak_N},
                    res=r.energy_residual_max_J, secs=time.time() - t0)
    o = LossOptions(limb_t_mm=t_mm, **job["opts"])
    r = simulate_losses(f, s, o, gr * GRAIN_G, E_SHOT, X_LATCHED, dt_us=job.get("dt", 0.5),
                        dry_fire_past_brace=job.get("past", False))
    return dict(job, v=r.v_bolt_mps, eff=r.efficiency, t_exit=r.t_exit_ms, part=r.exit_partition_J,
                end=r.end_partition_J, peaks=r.peaks, stroke=r.stroke_peaks, stop=r.stop_peaks,
                res=r.energy_residual_max_J, strain=r.strain, modes=r.modes_hz, secs=time.time() - t0,
                clip=r.seg_clip_J, seg_min=r.seg_tension_min_N, seg_slack=r.seg_tension_abs_max_slack_N,
                res_after=r.residual_after_stop_max_J, flags=r.flags)


def jobs() -> list[dict]:
    out = []
    for gr in BOLTS:
        out.append({"tag": "bal03", "gr": gr, "bal03": True})
        for name, o in CONFIGS.items():
            out.append({"tag": "cfg", "name": name, "gr": gr, "opts": o})
    for gr in (154.0, 0.0):
        for nmd in (2, 4, 8):
            out.append({"tag": "conv_modes", "gr": gr, "opts": dict(NOMINAL, n_modes=nmd), "k": nmd})
        for nel in (20, 40, 80):
            out.append({"tag": "conv_elem", "gr": gr, "opts": dict(NOMINAL, n_elem=nel), "k": nel})
        for ns in (4, 8, 16):
            out.append({"tag": "conv_seg", "gr": gr, "opts": dict(NOMINAL, string_segments=ns), "k": ns})
        for dt in (0.5, 0.25, 0.125):
            out.append({"tag": "conv_dt", "gr": gr, "opts": NOMINAL, "dt": dt, "k": dt})
    # per-shot strain (audit BAL-11.1 F1): ring-down runs on the extended wrap table
    for gr in BOLTS:
        past = gr == 0.0
        out.append({"tag": "strain", "gr": gr, "opts": dict(NOMINAL, **RING), "past": past, "ext": True})
        out.append({"tag": "strain_static", "gr": gr, "opts": dict(RING), "past": past, "ext": True})
    for gr in (154.0, 0.0):
        past = gr == 0.0
        for k, o, dt in ((("modes", 2), dict(n_modes=2), 0.5), (("modes", 8), dict(n_modes=8), 0.5),
                         (("elem", 20), dict(n_elem=20), 0.5), (("elem", 80), dict(n_elem=80), 0.5),
                         (("seg", 4), dict(string_segments=4), 0.5), (("seg", 16), dict(string_segments=16), 0.5),
                         (("dt", 0.25), {}, 0.25), (("dt", 0.125), {}, 0.125)):
            out.append({"tag": "strain_conv", "gr": gr, "opts": dict(NOMINAL, **RING, **o), "k": list(k), "dt": dt,
                        "past": past, "ext": True})
    # 20 ms window on BAL-11 #1's table, for comparison with the first submission
    out.append({"tag": "strain_20ms", "gr": 154.0, "opts": dict(NOMINAL, t_after_ms=20.0)})
    # EA band with every loss at nominal (audit BAL-11.1 F2)
    for gr in (154.0, 250.0):
        for ea in EA_SWEEP_KN:
            out.append({"tag": "ea", "gr": gr, "opts": NOMINAL, "ea": ea, "k": ea})
    # segments that cannot push (audit BAL-11.1 F3): clipped at zero, the clip's work counted
    for gr in BOLTS:
        out.append({"tag": "nopush", "gr": gr, "opts": dict(NOMINAL, seg_no_push=True), "k": 8})
    for gr in (154.0, 0.0):
        for ns in (4, 16):
            out.append({"tag": "nopush", "gr": gr, "opts": dict(NOMINAL, string_segments=ns, seg_no_push=True), "k": ns})
    out.append({"tag": "nopush_strain", "gr": 154.0, "opts": dict(NOMINAL, seg_no_push=True, **RING), "ext": True})
    # audit BAL-11.2 F1: the second submission's string grid (linear values, centred slopes), same table, for comparison
    for gr in (154.0, 250.0):
        out.append({"tag": "strain_oldslopes", "gr": gr, "opts": dict(NOMINAL, **dict(RING, seg_hermite=False)),
                    "ext": True})
    # 400 gr run maxima with limb modes, string lumped (audit BAL-11.1 observation 4): modes and dt refined
    for nmd, dt in ((2, 0.5), (4, 0.5), (8, 0.5), (4, 0.25), (4, 0.125)):
        out.append({"tag": "pk400", "gr": 400.0, "opts": dict(n_modes=nmd), "dt": dt, "k": [nmd, dt]})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, required=True)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    t0 = time.time()
    js = jobs()
    # longest first (ring-down runs, small steps), results back in job order
    order = sorted(range(len(js)), key=lambda i: -(100.0 if js[i].get("opts", {}).get("ringdown") else 1.0)
                   * (1.0 + js[i].get("opts", {}).get("string_segments", 0) / 8.0) / js[i].get("dt", 0.5))
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init) as ex:
        out = list(ex.map(_run, [js[i] for i in order]))
    res = [None] * len(js)
    for i, r in zip(order, out):
        res[i] = r
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, default=float)
    write_report(res, a.out, time.time() - t0)


def _v(r: dict) -> float:
    return float(r["v"] or 0.0)


def write_report(res: list[dict], out_txt: str, secs: float) -> None:
    L: list[str] = []
    p = L.append
    p(f"# BAL-11 losses study, preset {PRESET}, build string (STR-11), nock {NOCK_KY}, E {E_SHOT} J, EA 300 kN, "
      f"zeta 0.05, rail mu 0.2, dt 0.5 us unless said. Simulated on assumed inputs.")
    p(f"# hysteresis limb_loss: nominal {HYST_NOM:.4f} ((pi/4) eta at {F_LAUNCH_HZ:.0f} Hz), low {HYST_LOW:.4f} (0 Hz), "
      f"high {HYST_HIGH:.4f} (BAL-06 top: (pi/2) eta at 320 Hz); modal eta(f) capped at 320 Hz except 'all, high'")
    by = {}
    for r in res:
        by.setdefault(r["tag"], []).append(r)
    modes = next((r["modes"] for r in res if r.get("modes")), [])
    p("limb modes (fixed interface, both ends clamped, zero axial load), Hz: " + ", ".join(f"{x:.1f}" for x in modes))
    p("\n## 1. Off against BAL-03 (model.simulate), dt 0.5 us")
    b03 = {r["gr"]: r for r in by["bal03"]}
    cfg = {(r["name"], r["gr"]): r for r in by["cfg"]}
    for gr in BOLTS:
        a, b = b03[gr], cfg[("off (BAL-03)", gr)]
        dv = _v(b) - _v(a)
        dp = {k: b["peaks"][k] - a["peaks"][k] for k in a["peaks"]}
        p(f"  {gr:5.0f} gr  BAL-03 v {_v(a):.4f}  off v {_v(b):.4f}  dv {dv:+.2e} m/s  peaks diff "
          + " ".join(f"{k} {v:+.2e}" for k, v in dp.items()) + f"  res {b['res'] * 1e3:.3f} mJ")
    p("\n## 2. Each term alone and together: speed, efficiency, energy at departure (J). Dry fire: at the nock's brace "
      "crossing; v there is the nock's speed")
    keys = ["bolt_J", "string_KE_J", "limb_vibration_J", "bow_KE_limb_free_J", "bow_KE_limb_tip_rigid_J",
            "bow_KE_tip_rest_J", "bow_KE_cam_J", "bow_KE_string_secondary_J", "bow_PE_above_brace_J",
            "string_stretch_J", "losses_J", "released_at_release_J", "recontact_loss_J", "rail_friction_free_J"]
    p("  config | bolt | v m/s | eff | " + " | ".join(k.replace("_J", "") for k in keys) + " | sum | res mJ | "
      "Tp / Ts / pin / clamp run max N")
    for gr in BOLTS:
        for name in CONFIGS:
            r = cfg[(name, gr)]
            pt = r["part"]
            tot = sum(pt.values())
            p(f"  {name:22s} | {gr:5.0f} | {_v(r):7.3f} | {r['eff']:.4f} | " + " | ".join(f"{pt.get(k, 0.0):7.4f}" for k in keys)
              + f" | {tot:7.4f} | {r['res'] * 1e3:6.2f} | " + " / ".join(f"{r['peaks'][k]:6.1f}" for k in ("Tp", "Ts", "pin", "clamp")))
    p("\n## 3. Against BAL-06's band (efficiency, simulated vs assumed evidence)")
    for gr in (154.0, 250.0):
        lo, mid, hi = BAL06[gr]
        r0, rn, rl, rh = (cfg[(n, gr)] for n in ("off (BAL-03)", "all, nominal", "all, low", "all, high"))
        p(f"  {gr:5.0f} gr: BAL-03 {r0['eff']:.4f}; with the losses {rn['eff']:.4f} (low-loss {rl['eff']:.4f}, high-loss "
          f"{rh['eff']:.4f}); BAL-06 low / mid / ceiling {lo} / {mid} / {hi}; gap to mid explained "
          f"{(r0['eff'] - rn['eff']) / (r0['eff'] - mid) * 100:.1f} % (high-loss {(r0['eff'] - rh['eff']) / (r0['eff'] - mid) * 100:.1f} %); "
          f"unexplained {(rn['eff'] - mid) * E_SHOT:.2f} J ({rn['eff'] - mid:.3f} of E)")
        for name in list(CONFIGS)[1:5]:
            r = cfg[(name, gr)]
            p(f"      {name:22s} d eff {r['eff'] - r0['eff']:+.4f}  dKE {(r['eff'] - r0['eff']) * E_SHOT:+.3f} J")
    p("\n## 4. Convergence, all nominal (modes 4, el 40, string 8, dt 0.5 unless varied)")
    for tag in ("conv_modes", "conv_elem", "conv_seg", "conv_dt"):
        for gr in (154.0, 0.0):
            rows = sorted([r for r in by[tag] if r["gr"] == gr], key=lambda r: -r["k"] if tag == "conv_dt" else r["k"])
            p(f"  {tag:10s} {gr:4.0f} gr: " + "; ".join(
                f"{r['k']}: v {_v(r):.4f} bolt {r['part']['bolt_J']:.4f} vib {r['part']['limb_vibration_J']:.4f} "
                f"strKE {r['part']['string_KE_J']:.4f} loss {r['part']['losses_J']:.4f} res {r['res'] * 1e3:.2f} mJ "
                f"Tp {r['peaks']['Tp']:.1f} pin {r['peaks']['pin']:.1f} clamp {r['peaks']['clamp']:.1f}" for r in rows))
    p("\n## 5. Limb surface strain per shot: from departure (bolt) / the brace crossing (dry fire, past brace: "
      "indication) until no node has reversed by more than 1/4 of the running peak for 15 ms (rung down), capped at "
      f"150 ms; wrap table extended to s = {S_MIN_RING:.0f} mm, computed everywhere (no band); + = tension surface of the drawn bending; reversed = "
      "the opposite sign. Stops (flagged) if the energy residual leaves 0.1 % of E, the state leaves the tables or enters a cell the wrap routine did not compute")
    for tag in ("strain", "strain_static", "strain_conv", "strain_20ms", "nopush_strain", "strain_oldslopes"):
        for r in by.get(tag, []):
            st = r["strain"]
            fl = r.get("flags") or {}
            kk = (" " + " ".join(str(x) for x in r["k"])) if "k" in r else ""
            p(f"  {tag:13s} {r['gr']:4.0f} gr{kk}: peak reversed "
              f"{st.get('peak_reversed_pct', 0):.4f} % at x {st.get('peak_reversed_x_mm', 0):.1f} mm, reversals above half "
              f"{st.get('reversals_above_half')}, max after {st.get('max_after_pct', 0):.4f} % at x {st.get('max_after_x_mm', 0):.1f} mm, "
              f"root min {st.get('min_root_pct', 0):.4f} %, range at that node {st.get('range_at_peak_node_pct', 0):.4f} %, "
              f"window {st.get('window_ms', 0):.1f} ms, rung down {st.get('rung_down')}, run end {st.get('run_end_ms', 0):.1f} ms, "
              f"residual exceeded at {fl.get('residual_exceeded_t_ms')}, left tables at {fl.get('left_tables_t_ms')}, "
              f"extrapolated cell at {fl.get('extrapolated_t_ms')} {fl.get('extrapolated_at')}, "
              f"last reversal above half {st.get('last_above_half_ms')} ms after departure, "
              f"largest reversal in the last 10 ms {st.get('tail10ms_reversed_pct', 0):.4f} %, "
              f"nock s min {fl.get('s_min_mm', 0):.1f} mm, beta min {fl.get('beta_min_mm', 0):.2f} mm, "
              f"res to end {r['res'] * 1e3:.2f} / after {r.get('res_after', 0) * 1e3:.2f} mJ")
    p("\n## 6. String EA band, every loss at nominal (EA assumed; BAL-03's band 75-1200 kN). E band applied as v scaled "
      "by sqrt(E_shot(E)/19.567) at constant efficiency: E 30 GPa 16.771 J, 40 GPa 22.363 J (draw_force, simulated)")
    for gr in (154.0, 250.0):
        rows = sorted([r for r in by.get("ea", []) if r["gr"] == gr], key=lambda r: r["k"])
        for r in rows:
            v = _v(r)
            p(f"  {gr:5.0f} gr EA {r['k']:6.0f} kN: v {v:.3f} m/s, eff {r['eff']:.4f}, bolt {r['part']['bolt_J']:.3f} J, "
              f"v at E 30 / 40 GPa {v * math.sqrt(E30 / E_SHOT):.2f} / {v * math.sqrt(E40 / E_SHOT):.2f} m/s, "
              f"res {r['res'] * 1e3:.2f} mJ")
        if gr in BAL06:
            for lab, e in zip(("low", "mid", "ceiling"), BAL06[gr]):
                vv = [math.sqrt(2 * e * EE / (gr * GRAIN_G * 1e-3)) for EE in (E30, E_SHOT, E40)]
                p(f"      BAL-06 {lab} {e}: v {vv[1]:.2f} m/s (E 30 / 40 GPa {vv[0]:.2f} / {vv[2]:.2f})")
    p("\n## 7. Segment tension: lowest segment tension to BAL-03's end (negative = the segment pushes), largest |lowest "
      "segment tension| while the mean tension is slack; and the same runs with segments that cannot push (clipped at "
      "zero; the clip's work counted in the residual)")
    for name in ("all, nominal",):
        for gr in BOLTS:
            r = cfg[(name, gr)]
            p(f"  pushing (as built) {gr:5.0f} gr seg 8: v {_v(r):.3f} eff {r['eff']:.4f} min seg T {r['seg_min']:.1f} N, "
              f"slack-phase |T| {r['seg_slack']:.1f} N, Tp / pin / clamp max {r['peaks']['Tp']:.0f} / "
              f"{r['peaks']['pin']:.0f} / {r['peaks']['clamp']:.0f} N")
    for r in sorted(by.get("conv_seg", []), key=lambda r: (r["gr"], r["k"])):
        p(f"  pushing (as built) {r['gr']:5.0f} gr seg {r['k']}: min seg T {r['seg_min']:.1f} N, slack-phase |T| "
          f"{r['seg_slack']:.1f} N")
    for r in sorted(by.get("nopush", []), key=lambda r: (r["gr"], r["k"])):
        p(f"  no-push {r['gr']:5.0f} gr seg {r['k']}: v {_v(r):.3f} eff {r['eff']:.4f} bolt {r['part']['bolt_J']:.4f} "
          f"strKE {r['part']['string_KE_J']:.4f} clip work {r['clip'] * 1e3:.2f} mJ res {r['res'] * 1e3:.2f} mJ, "
          f"Tp / pin / clamp max {r['peaks']['Tp']:.0f} / {r['peaks']['pin']:.0f} / {r['peaks']['clamp']:.0f} N")
    p("\n## 8. 400 gr run maxima, limb modes only (string lumped, no other loss): modes and dt refined; BAL-03 below")
    a = b03[400.0]
    p(f"  BAL-03: Tp {a['peaks']['Tp']:.1f} Ts {a['peaks']['Ts']:.1f} pin {a['peaks']['pin']:.1f} clamp "
      f"{a['peaks']['clamp']:.1f} N")
    for r in by.get("pk400", []):
        p(f"  modes {r['k'][0]} dt {r['k'][1]} us: Tp {r['peaks']['Tp']:.1f} Ts {r['peaks']['Ts']:.1f} pin "
          f"{r['peaks']['pin']:.1f} clamp {r['peaks']['clamp']:.1f} N, v {_v(r):.4f}, res {r['res'] * 1e3:.2f} mJ")
    p(f"\n# {secs:.0f} s")
    with open(out_txt, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
