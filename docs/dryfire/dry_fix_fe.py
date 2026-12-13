"""DRY-FIX: today's Tensioner (CAD-A3, TENS-ROOT2 design) and FE-1212's final cam (trial 7) at DRY-LOADS' true
dry-fire peak, elastic and elastic-plastic, two meshes on every deciding number. One Winder batch, one solve at a time,
each result checkpointed (tools/fe checkpoint_solve) so a re-run resumes from the cache.

Loads (simulated, docs/dryfire/dry_loads.json, 'dry solved' first stop, p2_sized EA 222.5 kN unless stated):
  b E35: Tp 1389.96 / Ts 2749.17 N; b E40: 1479.06 / 2970.57; C E40: 1480.97 / 3098.78.
Material 7075-T6: E 71.7 GPa, nu 0.33, Sy 503, bilinear to Su 572 MPa at 5 % plastic strain, then flat (FE-BOW's
audited curve; MMPDS-type minimum values, assumed).

  python docs/dryfire/dry_fix_fe.py [tens|cam|all]      -> docs/dryfire/dry_fix_fe.json (+ checkpoint)
"""
from __future__ import annotations

import gc
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
os.environ.setdefault("PX2_CAM_STEP", "docs/dryfire/LeftCam_2026-12-12_trial7.step")
os.environ.setdefault("PX2_CAM_TRIAL", "3.214034,15.996704,4.5,0.6,0.3")

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from docs.fe.crosscheck import fe_bow as FB  # noqa: E402

OUT = HERE / "dry_fix_fe.json"
CKPT = HERE / "dry_fix_fe_ckpt.json"
WHERE = os.environ.get("PX2_FE_WHERE", "winder")
EP = {"name": "7075-T6-ep", "E": 71700.0, "nu": 0.33, "Sy": 503.0, "plastic": [[503.0, 0.0], [572.0, 0.05]]}
LOADS = {
    "b_E35": dict(Tp_N=1389.96, Ts_N=2749.17, axle_sim_N=3588.54),
    "b_E40": dict(Tp_N=1479.06, Ts_N=2970.57, axle_sim_N=3888.44),
    "C_E40": dict(Tp_N=1480.97, Ts_N=3098.78, axle_sim_N=4003.18),
}

RESULTS: dict = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


def save():
    OUT.write_text(json.dumps(RESULTS, indent=1) + "\n", encoding="utf-8", newline="\n")


def reached_fraction(msg: str) -> float | None:
    """Last converged step time from the CalculiX log/sta named in a no-convergence error (load fraction reached)."""
    m = re.search(r"log: (\S+)", msg)
    if not m:
        return None
    lp = Path(m.group(1))
    best = None
    for p in (lp.with_suffix(".sta"), lp):
        if not p.exists():
            continue
        txt = p.read_text(errors="replace")
        if p.suffix == ".sta":
            for ln in txt.splitlines():
                parts = ln.split()
                if len(parts) >= 6 and parts[0].isdigit():
                    try:
                        best = float(parts[5]) if best is None else max(best, float(parts[5]))
                    except ValueError:
                        pass
        else:
            ts = re.findall(r"actual total time=\s*([0-9.Ee+-]+)", txt)
            if ts:
                best = max(float(t) for t in ts) if best is None else max(best, max(float(t) for t in ts))
        if best is not None:
            return best
    return best


def regions_tens(r, knob):
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    pq = f.get("peeq")
    rk = np.hypot(X[:, 0] - knob[0], X[:, 1] - knob[1])
    regs = {
        "root": (X[:, 0] > -220.5) & (X[:, 0] < -196.5) & (X[:, 1] > 10.65) & (X[:, 1] < 21.0) & (rk > 4.5),
        "wing": (X[:, 1] >= 21.0) & (rk > 4.5),
        "bearing_zone": rk <= 4.5,
    }
    out = {}
    for k, m in regs.items():
        if not m.any():
            continue
        i = int(np.argmax(np.where(m, vm, -1.0)))
        e = dict(vm_MPa=round(float(vm[i]), 2), at_B=[round(float(v), 2) for v in X[i]])
        if pq is not None:
            j = int(np.argmax(np.where(m, pq, -1.0)))
            e["peeq_max"] = round(float(pq[j]), 5)
            e["peeq_at_B"] = [round(float(v), 2) for v in X[j]]
        out[k] = e
    u = f.get("disp")
    if u is not None:
        out["max_disp_mm"] = round(float(np.max(np.linalg.norm(u, axis=1))), 4)
        # knob seat displacement along the cable (the permanent set proxy is read after unloading; here: loaded)
        mk = rk < 4.5
        out["knob_zone_disp_mm"] = round(float(np.mean(np.linalg.norm(u[mk], axis=1))), 4)
    del f
    gc.collect()
    return out


def tens_case(name, knob, d, load, mesh, plastic=True):
    peak_in = [{"box": [[-220.5, 10.65, 12.5], [-196.5, 21.0, 23.5]]},
               {"box": [[-222.0, 21.0, 12.5], [-176.0, 48.0, 18.5]]}]
    c = FB.tensioner_case(name, knob, d, load, peak_in, plastic=plastic, converge=False)
    if not plastic:
        c["material"] = "7075-T6"
    balls_wing = {"b": [[-186.97, 35.67, 18.0], [-187.85, 35.95, 17.18]],
                  "C": [[-197.2, 43.4, 15.3], [-201.53, 41.05, 12.9]]}["b" if knob == FB.KB else "C"]
    root = [-217.39, 12.75, 17.86]
    if mesh == "A":  # FE-BOW's lean EP mesh (h 2.2 / 0.75 root / 1.0 knob) + h 0.45 balls
        c["refine"] = [{"at": p, "r": 1.2, "h": 0.45} for p in [root] + balls_wing]
    else:  # B: FE-BOW's linear mesh (1.6 / 0.6 / 0.8) + h 0.25 balls (about half of A at the peaks)
        c["h"] = 1.6
        c["fields"] = [
            "Min(1.6, 0.6 + 0.3 * Sqrt(Max(0,-219.5-x,x+196.5)^2 + Max(0,9.0-y,y-22.0)^2))",
            f"Min(1.6, 0.8 + 0.3 * Max(0, Sqrt((x-({knob[0]}))^2+(y-({knob[1]}))^2)-8))",
        ]
        c["refine"] = [{"at": p, "r": 1.2, "h": 0.25} for p in [root] + balls_wing]
    c["first_inc"] = 0.1
    return c


def run_one(slot, case, post, timeout_s=1800.0):
    t0 = time.time()
    try:
        r = fe.checkpoint_solve(CKPT, slot, case, where=WHERE, timeout_s=timeout_s, quiet=True)
    except fe.FEError as exc:
        frac = reached_fraction(str(exc))
        RESULTS[slot] = dict(status="no convergence", error=str(exc)[:300], fraction_reached=frac,
                             secs=round(time.time() - t0, 1))
        print(f"[{slot}] NO CONVERGENCE at load fraction {frac} ({time.time() - t0:.0f} s)", flush=True)
        save()
        return None
    e = dict(status="ok", key=r["key"], n_nodes=r["n_nodes"], linear=r["linear"], peak_vm=round(float(r["peak_vm"]), 2),
             peak_at=[round(float(v), 3) for v in r["peak_at"]], h_at_peak=r.get("h_at_peak"),
             max_peeq=r.get("max_peeq"), mem_GB=r.get("mem_GB"), solve_s=r.get("solve_s"),
             eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"), post=post(r))
    RESULTS[slot] = e
    save()
    print(f"[{slot}] {r['key']} nodes {r['n_nodes']} peak {e['peak_vm']} peeq {e['max_peeq']} "
          f"({time.time() - t0:.0f} s) {json.dumps(e['post'])[:300]}", flush=True)
    del r
    gc.collect()
    return e


def run_tens():
    KB, KC = FB.KB, FB.KC
    DB, DC = FB.DB["brace"], FB.DC["brace"]
    jobs = [
        ("tens_b_E35_ep_A", KB, DB, LOADS["b_E35"]["Ts_N"], "A", True),
        ("tens_b_E35_ep_B", KB, DB, LOADS["b_E35"]["Ts_N"], "B", True),
        ("tens_C_E40_ep_A", KC, DC, LOADS["C_E40"]["Ts_N"], "A", True),
        ("tens_C_E40_ep_B", KC, DC, LOADS["C_E40"]["Ts_N"], "B", True),
        ("tens_b_x1p5_ep_A", KB, DB, 1.5 * LOADS["b_E35"]["Ts_N"], "A", True),   # fold probe
        ("tens_C_x1p5_ep_A", KC, DC, 1.5 * LOADS["C_E40"]["Ts_N"], "A", True),   # fold probe
    ]
    for slot, knob, d, load, mesh, pl in jobs:
        c = tens_case("dryfix_" + slot, knob, d, load, mesh, pl)
        e = run_one(slot, c, lambda r, k=knob: regions_tens(r, k))
        if slot in RESULTS:
            RESULTS[slot]["load_N"] = load
            save()


def run_cam():
    from docs.dryfire import run_cam1212_base as RC
    from docs.fe.cam import cam_loads
    import copy

    def lc_dry(tag):
        lcs = cam_loads.get_load_cases()
        lc = copy.deepcopy(lcs["dry_fire_EA300_b"])  # cord directions at the true peak pose (DRY-PAST b, beta -5.9)
        lc.update(LOADS[tag])
        lc["label"] = f"simulated (p2_sized dry fire {tag} EA 222.5 true peak, DRY-LOADS)"
        lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
        return lc

    lc = lc_dry("b_E35")
    c0, _ = RC.make("dryfix_cam_t7_b_E35_lin_p0", lc, [])
    e0 = run_one("cam_lin_p0", c0, RC.spots)
    balls = [dict(at=v["at_B"], r=RC.R_BALL, h=2 * RC.HP) for v in e0["post"].values()] if e0 else []
    cep0 = dict(c0, name="dryfix_cam_t7_b_E35_ep_p0", material=EP, nlgeom=True, first_inc=0.1)
    run_one("cam_ep_p0", cep0, RC.spots)
    c1, _ = RC.make("dryfix_cam_t7_b_E35_lin_p1", lc, balls)
    run_one("cam_lin_p1", c1, RC.spots)
    cep1 = dict(c1, name="dryfix_cam_t7_b_E35_ep_p1", material=EP, nlgeom=True, first_inc=0.1)
    run_one("cam_ep_p1", cep1, RC.spots)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    print(time.strftime("%H:%M:%S"), "start", what, WHERE, flush=True)
    if what in ("tens", "all"):
        run_tens()
    if what in ("cam", "all"):
        run_cam()
    print(time.strftime("%H:%M:%S"), "done", flush=True)
