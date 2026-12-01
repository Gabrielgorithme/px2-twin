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
}
NOMINAL = CONFIGS["all, nominal"]

_SETUP = None


def _init() -> None:
    global _SETUP
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.shot_dynamics.build import solve_family

    d = load_preset(PRESET)
    s = solve_family(d, load_snapshot(), NOCK_KY, BUILD_LKY)
    _SETUP = (s, s.fields(300e3), float(d.limbs_strings.limb_thickness_mm))


def _run(job: dict) -> dict:
    from px2_twin.sims.shot_dynamics.losses import simulate_losses
    from px2_twin.sims.shot_dynamics.model import simulate

    s, f, t_mm = _SETUP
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
                res=r.energy_residual_max_J, strain=r.strain, modes=r.modes_hz, secs=time.time() - t0)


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
    for gr in (154.0, 250.0, 400.0):
        out.append({"tag": "strain", "gr": gr, "opts": dict(NOMINAL, t_after_ms=20.0)})
        out.append({"tag": "strain_static", "gr": gr, "opts": dict(t_after_ms=20.0)})
    out.append({"tag": "strain", "gr": 0.0, "opts": dict(NOMINAL, t_after_ms=20.0), "past": True})
    out.append({"tag": "strain_static", "gr": 0.0, "opts": dict(t_after_ms=20.0), "past": True})
    for nmd in (2, 8):
        out.append({"tag": "strain_conv", "gr": 154.0, "opts": dict(NOMINAL, n_modes=nmd, t_after_ms=20.0), "k": nmd})
        out.append({"tag": "strain_conv", "gr": 0.0, "opts": dict(NOMINAL, n_modes=nmd, t_after_ms=20.0), "k": nmd,
                    "past": True})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, required=True)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    t0 = time.time()
    js = jobs()
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init) as ex:
        res = list(ex.map(_run, js))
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
    p("\n## 5. Limb surface strain after departure (bolt) / after the brace crossing (dry fire, past brace: indication), "
      "20 ms beyond BAL-03's end; + = tension surface of the drawn bending; reversed = the opposite sign")
    for tag in ("strain", "strain_static", "strain_conv"):
        for r in by.get(tag, []):
            st = r["strain"]
            p(f"  {tag:13s} {r['gr']:4.0f} gr{(' modes ' + str(r['k'])) if 'k' in r else ''}: peak reversed "
              f"{st.get('peak_reversed_pct', 0):.4f} % at x {st.get('peak_reversed_x_mm')} mm, reversals above half "
              f"{st.get('reversals_above_half')}, max after {st.get('max_after_pct', 0):.4f} % at x {st.get('max_after_x_mm')} mm, "
              f"root min {st.get('min_root_pct', 0):.4f} %, range at that node {st.get('range_at_peak_node_pct', 0):.4f} %, "
              f"window {st.get('window_ms', 0):.1f} ms, res {r['res'] * 1e3:.2f} mJ")
    p(f"\n# {secs:.0f} s")
    with open(out_txt, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
