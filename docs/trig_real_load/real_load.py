"""TRIG-REAL-LOAD: trigger pull, self-hold (R6), creep (R7) and jar-off at the bow's real latched force, both latch models.

Grid: F = 331 / 369 / 408 / 517 N x mu (nut-sear) = 0.05 / 0.15 / 0.30, nominal rest; plus a rest sweep (step 3).

Model "twin" = latch_contact as the p2_sized build runs it (TRIG-INSERT's CAD contact outlines in
data/twin/builds/p2_pick_latch_spec.json, nothing edited): _LatchSim.auto_test at the build's steps (0.025 mm,
0.0625 deg) AND at half steps (ledger #13). Rows read the way latch_contact.run reads them: pull = peak_trigger_pull
(governing pull model, at the finger radius 38 mm), break = sear_break_deg, hold = latched neutral angle, R6 = least
self-closing held neutral angle within 50 % of break (_hold_angle_check's window).
Springs per friction column (the shopping list's accepted ends, the convention of docs/trig_hold/hold_twin.py LOADS):
  mu 0.05: S1 soft end 134.4 N mm, P02 stiff end 43.1 N mm, mu_st 0.001  (lightest pull: the floor case)
  mu 0.15: S1 middle 139.05, P02 middle 41.8 (the build's), mu_st 0.005
  mu 0.30: S1 stiff end at 3 deg 143.7, P02 soft end 40.5, mu_st 0.005  (least hold, longest creep: the R6 / R7 case)
Rest offset d (deg, twin angle; negative = more engagement): trigger outline and its exact contact chain turned about
the trigger pivot by -d in B (docs/trigger_hw/hw_twin.py _rest_spec). Twin 0 = the CAD pose = bench rest -0.80 deg
(TRIG-INSERT section 4), so bench rest = -0.80 + d.

Model "searcad" = SEAR-CAD's latch (docs/sear_cad/latch_cad.py, its design point l2cad_v-0.52_c2.8_s-14.0, nominal rest
-0.95 in its own outline frame), run unchanged through bush_twin._job with these loads added to hold_twin.LOADS (same
springs per friction column as its own d517 / r331 loads). Rows: R8 lower (statics on the groove arms), R7 break,
held = least self-closing held angle (hold_twin._held), R6 = latched hold.

Jar-off (reported, ledger #18): the acceleration that turns the trigger past its break against the pull torque,
g = F_pull x r_arm / (m r g) with SEAR-CAD A7's trigger mass and centre (docs/sear_cad/hand_a7.json: 151 g at 524.1 N mm
trigger alone, 105 g with the hook), so g per N mm = 0.2881 (trigger) / 0.2003 (with hook). Hand estimate.

    python docs/trig_real_load/real_load.py run [twin|searcad|rest] [workers]  -> audit_out/trig_real_load/*.jsonl
    python docs/trig_real_load/real_load.py table                            -> docs/trig_real_load/real_load.json
    python docs/trig_real_load/real_load.py chart                            -> docs/cards/TRIG-REAL-LOAD_pull.png
Labels: latch rows simulated (2D twin); springs, friction, rest and jar-off masses assumed; nothing measured.
"""
import copy
import json
import math
import os
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
RAW = ROOT / "audit_out" / "trig_real_load"
OUT = HERE / "real_load.json"
CARD = ROOT / "docs" / "cards" / "TRIG-REAL-LOAD_pull.png"
SPEC = ROOT / "data" / "twin" / "builds" / "p2_pick_latch_spec.json"

FORCES = (331.0, 368.9, 408.0, 517.0)
MUS = (0.05, 0.15, 0.30)
# mu -> (mu_st, S1 trigger spring N mm, P02 sear spring N mm closing at the latch)
SPRINGS = {0.05: (0.001, 134.4, 43.1), 0.15: (0.005, 139.05, 41.8), 0.30: (0.005, 143.7, 40.5)}
REST_SWEEP = (-0.2, -0.4, -0.6, -0.785)     # twin offsets (bench rest -1.0 / -1.2 / -1.4 / -1.585 = bush end)
REST_LOADS = ((331.0, 0.05), (331.0, 0.30), (408.0, 0.30), (517.0, 0.30))
BENCH_REST_AT_TWIN0 = -0.80
G_PER_NMM = {"trigger": 151.0 / 524.1, "with_hook": 105.0 / 524.1}
# finger groove arms (docs/trigger_fix/trigfix.py finger_arms(): GROOVE_S -0.35, half 4.5 mm on the 12-01 CAD blade
# edge; the 12-21 CAD outline's front edge lies 0.2-0.6 mm from that edge, about 2 % on the arm)
GROOVE = {"arm_min_mm": 25.0841, "arm_centre_mm": 29.7656, "arm_max_mm": 34.2375}


def _ftag(F):
    return f"{F:g}".replace(".", "p")


# ------------------------------------------------------------------------------------------------ twin (latch_contact)
def _base_pickle():
    p = RAW / "p2_sized_inputs.pkl"
    if not p.exists():
        from px2_twin.core.cad_import import load_snapshot
        from px2_twin.twin.build import _v, load_definition, run_build
        defn = load_definition("p2_sized")
        res = run_build("p2_sized")
        RAW.mkdir(parents=True, exist_ok=True)
        p.write_bytes(pickle.dumps({"design": res.design, "cad": load_snapshot(_v(defn, "cad_snapshot")),
                                    "lc": {k: getattr(res.sims["latch_contact"], k, None) for k in
                                           ("F_string_N", "peak_trigger_pull_N", "sear_break_deg",
                                            "trigger_neutral_angle_deg")}}))
    return p


def _rest_spec(d):
    """The build's spec with the trigger outline and its CAD contact chain turned by -d about the trigger pivot."""
    if not d:
        return str(SPEC)
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    a = math.radians(-float(d))
    c, s = math.cos(a), math.sin(a)
    rot = lambda q: [c * q[0] - s * q[1], s * q[0] + c * q[1]]
    spec["profiles_rel_B"]["trigger"] = [rot(q) for q in spec["profiles_rel_B"]["trigger"]]
    for prim in spec["cad_contact"]["sear_trigger"]["blade"]["chain_rel_trigger_B"]:
        for k in ("p0", "p1", "c"):
            if k in prim:
                prim[k] = rot(prim[k])
    out = RAW / "spec" / f"spec_rest{d:+.2f}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec) + "\n", encoding="utf-8", newline="\n")
    return str(out)


def _twin_once(design, cad, F, travel, tstep):
    from px2_twin.sims.latch_contact.sim import R4_HELD_FRACTION, _build_latch_cfg, _LatchSim
    sim = _LatchSim(_build_latch_cfg(design, cad))
    res, _frames, curve = sim.auto_test(travel_step=travel, f_string=F, lt_spec=design.latch, trigger_step_deg=tstep)
    brk = res["sear_break_deg"]
    lfi = res["latched_fi"]
    held_all = [s for s in curve if s.sear_held and s.neutral_deg is not None]
    held = [s.neutral_deg for s in held_all if (brk is None or s.trigger_deg <= R4_HELD_FRACTION * brk + 1e-9)]
    latch = float(lfi["neutral_deg"]) if res["captured"] else None
    # R6 at exactly R4_HELD_FRACTION x break, interpolated on the held curve (the sampled max depends on which sample
    # falls inside the window edge: the curve itself is the same at step and half step to 0.001 deg)
    r6i = None
    if brk is not None and len(held_all) > 1:
        xe = R4_HELD_FRACTION * brk
        pts = sorted({round(s.trigger_deg, 6): s.neutral_deg for s in held_all}.items())
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= xe <= x1 and x1 > x0:
                r6i = y0 + (y1 - y0) * (xe - x0) / (x1 - x0)
                break
    return {"R6_interp_deg": r6i, "captured": bool(res["captured"]), "released": res["released"], "pull_N": float(res["peak_trigger_pull"]),
            "break_deg": brk, "hold_latch_deg": latch, "R6_worst_held_deg": max(held) if held else latch,
            "n_held": len(held), "peak_models_r38_N": {k: float(v) for k, v in res["peak_models"].items()},
            "st_fallback_poses": int(res["st_fallback_poses"]),
            "st_exact_poses": int(res["st_exact_poses"])}


# one-at-a-time sensitivity of the judged R6 cell (331 N mu 0.30): tag -> overrides of (mu_st, S1, P02)
SENS = {"P02_43.1": {"P02": 43.1}, "mu_st_0.001": {"mu_st": 0.001}, "S1_134.4": {"S1": 134.4}}


def twin_job(case):
    F, mu, d = case[:3]
    tag = case[3] if len(case) > 3 else None
    t0 = time.time()
    base = pickle.loads(_base_pickle().read_bytes())
    mu_st, tsp, ssp = SPRINGS[mu]
    o = SENS.get(tag, {})
    mu_st, tsp, ssp = o.get("mu_st", mu_st), o.get("S1", tsp), o.get("P02", ssp)
    design = base["design"].model_copy(deep=True)
    design.latch.mu = mu
    design.latch.mu_st = mu_st
    design.latch.trigger_spring_torque_Nmm = tsp
    design.latch.sear_spring_torque_Nmm = ssp
    design.latch.profile_spec_file = _rest_spec(d)
    tr, ts = float(design.solver.latch_travel_step_mm), float(design.solver.latch_trigger_step_deg)
    a = _twin_once(design, base["cad"], F, tr, ts)
    b = _twin_once(design, base["cad"], F, tr / 2.0, ts / 2.0)
    conv = {"pull_rel": (abs(a["pull_N"] - b["pull_N"]) / b["pull_N"]) if b["pull_N"] else None,
            "break_deg": (abs(a["break_deg"] - b["break_deg"]) if None not in (a["break_deg"], b["break_deg"]) else None),
            "R6_deg": (abs(a["R6_interp_deg"] - b["R6_interp_deg"])
                       if None not in (a["R6_interp_deg"], b["R6_interp_deg"]) else None),
            "R6_sampled_deg": (abs(a["R6_worst_held_deg"] - b["R6_worst_held_deg"])
                               if None not in (a["R6_worst_held_deg"], b["R6_worst_held_deg"]) else None),
            "break_tick_deg": ts}
    # ledger #13: forces 1 %, angles 0.02 deg, one bisection tick allowed on the break
    conv["ok"] = bool(conv["pull_rel"] is not None and conv["pull_rel"] <= 0.01 and conv["R6_deg"] is not None
                      and conv["R6_deg"] <= 0.02 and conv["break_deg"] is not None
                      and conv["break_deg"] <= max(0.02, ts) + 1e-9)
    return {"model": "twin" if tag is None else f"twin_{tag}", "F_N": F, "mu": mu, "mu_st": mu_st, "S1_Nmm": tsp, "P02_Nmm": ssp, "rest_twin_deg": d,
            "rest_bench_deg": round(BENCH_REST_AT_TWIN0 + d, 3), "step": a, "half": b, "conv": conv,
            "finger_r_mm": float(design.latch.trigger_finger_radius_mm), "s": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------------------ SEAR-CAD latch
def _sc_load(F, mu):
    return f"trl{_ftag(F)}_mu{int(round(mu * 100)):03d}"


def searcad_job(case):
    F, mu, d = case
    t0 = time.time()
    sys.path.insert(0, str(ROOT / "docs" / "sear_cad"))
    import latch_cad as LC
    B = LC.patch("nom")
    import hold_twin as H
    mu_st = 0.001 if mu <= 0.05 else 0.005
    # same springs per friction column as SEAR-CAD's own loads (d517_mu005 / r331_mu030); mu 0.15 the middle
    tsp, ssp = {0.05: (134.4, 44.7), 0.15: (139.05, 40.6), 0.30: (143.7, 36.5)}[mu]
    name = _sc_load(F, mu)
    H.LOADS[name] = (F, mu, mu_st, tsp, ssp)
    B.RAW = RAW / "searcad"
    rest = LC.DP.TH_REST + d
    r = B._job((LC.DESIGN, name, rest, None, False))
    s = B.summary(r)
    return {"model": "searcad", "F_N": F, "mu": mu, "mu_st": mu_st, "S1_Nmm": tsp, "S2_sc_Nmm": ssp,
            "rest_twin_deg": d, "rest_own_deg": rest, "summary": s, "s": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------------------ driver
def _cases(which):
    if which == "twin":
        return [("twin", (F, mu, 0.0)) for F in FORCES for mu in MUS]
    if which == "searcad":
        return [("searcad", (F, mu, 0.0)) for F in FORCES for mu in MUS]
    if which == "sens":
        return ([("twin", (331.0, 0.30, 0.0, t)) for t in SENS] + [("twin", (331.0, 0.30, x)) for x in (0.1, -0.1)]
                + [("twin", (331.0, 0.05, x)) for x in (0.1, -0.1)])
    if which == "rest20":
        return [("twin", (F, mu, -0.2)) for (F, mu) in REST_LOADS]
    if which == "rest":
        return [(m, (F, mu, d)) for d in REST_SWEEP for (F, mu) in REST_LOADS for m in ("twin", "searcad")]
    raise SystemExit(which)


def _dispatch(t):
    m, c = t
    try:
        return (twin_job if m == "twin" else searcad_job)(c)
    except Exception as e:  # noqa: BLE001  reported as a row, never hidden
        import traceback
        return {"model": m if len(c) < 4 else f"{m}_{c[3]}", "F_N": c[0], "mu": c[1], "rest_twin_deg": c[2],
                "error": repr(e),
                "tb": traceback.format_exc()[-1500:]}


def _key(r):
    return f"{r['model']}|{r['F_N']:g}|{r['mu']:g}|{r['rest_twin_deg']:+.2f}"


def run(which="twin", workers="4"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    RAW.mkdir(parents=True, exist_ok=True)
    if any(m == "twin" for w in which.split("+") for m, _ in _cases(w)):
        _base_pickle()
    path = RAW / "rows.jsonl"
    done = set()
    if path.exists() and not os.environ.get("TRL_FORCE"):
        done = {_key(json.loads(l)) for l in path.read_text(encoding="utf-8").splitlines()
                if l.strip() and "error" not in json.loads(l)}
    todo = [t for w in which.split("+") for t in _cases(w)
            if (t[0] if len(t[1]) < 4 else f"{t[0]}_{t[1][3]}") + f"|{t[1][0]:g}|{t[1][1]:g}|{t[1][2]:+.2f}" not in done]
    print(f"{len(todo)} to run", flush=True)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for r in ex.map(_dispatch, todo):
            with path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r, default=str) + "\n")
            print(_key(r), r.get("s"), r.get("error") or "", flush=True)


def _rows():
    rows = {}
    for l in (RAW / "rows.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            rows[_key(r)] = r          # last run of a case wins
    return rows


def _sig(x, n=3):
    if x is None:
        return None
    if x == 0:
        return 0.0
    return float(f"{x:.{n}g}")


def _flat(r):
    if "error" in r:
        return {"error": r["error"]}
    if r["model"].startswith("twin"):
        a = r["step"]
        pull = a["pull_N"]
        out = {"pull_N": pull, "break_deg": a["break_deg"], "R6_held_deg": a["R6_interp_deg"],
               "R6_sampled_max_deg": a["R6_worst_held_deg"],
               "hold_latch_deg": a["hold_latch_deg"], "captured": a["captured"], "released": a["released"],
               "conv_ok": r["conv"]["ok"], "conv": r["conv"], "st_fallback_poses": a["st_fallback_poses"]}
    else:
        s = r["summary"]
        if "error" in s:
            return {"error": s["error"]}
        pull = s["R8_lower_N"]
        out = {"pull_N": pull, "pull_upper_N": s["R8_upper_N"], "break_deg": s["R7_break_deg"],
               "R6_held_deg": s["held_deg"], "hold_latch_deg": s["R6_hold_deg"], "captured": s["captured"],
               "released": s["released"], "fails_trigfix_rules": s["fails"]}
    # the floor as every R8 verdict since TRIG-CHK1 reads it (trigfix.rules): the smallest statics model's finger
    # torque, over the finger groove's longest arm (GROOVE far end); also at the groove centre
    if r["model"].startswith("twin"):
        stat = [v for k, v in r["step"].get("peak_models_r38_N", {}).items()
                if k in ("statics", "statics_cad_seat", "statics_flat")]
        tau_lo = min(stat) * 38.0 if stat else None
        out["pull_r38_governing_N"] = pull
    else:
        tau_lo = pull * GROOVE["arm_max_mm"] if pull is not None else None
    if tau_lo is not None:
        out["tau_floor_Nmm"] = tau_lo
        out["floor_N"] = tau_lo / GROOVE["arm_max_mm"]
        out["floor_groove_centre_N"] = tau_lo / GROOVE["arm_centre_mm"]
        out["jar_off_g_trigger"] = tau_lo * G_PER_NMM["trigger"]
        out["jar_off_g_with_hook"] = tau_lo * G_PER_NMM["with_hook"]
    return out


def table():
    rows = _rows()
    grid, rest = [], []
    for F in FORCES:
        for mu in MUS:
            t = _flat(rows[f"twin|{F:g}|{mu:g}|+0.00"]) if f"twin|{F:g}|{mu:g}|+0.00" in rows else None
            s = _flat(rows[f"searcad|{F:g}|{mu:g}|+0.00"]) if f"searcad|{F:g}|{mu:g}|+0.00" in rows else None
            g = {"F_N": F, "mu": mu, "twin": t, "searcad": s}
            if t and s and "error" not in t and "error" not in s:
                g["gap_pct"] = {k: 100.0 * (s[k] - t[k]) / abs(t[k]) for k in ("floor_N", "break_deg")
                                if t.get(k) not in (None, 0) and s.get(k) is not None}
                g["gap_R6_deg"] = (s["R6_held_deg"] - t["R6_held_deg"]
                                   if None not in (s.get("R6_held_deg"), t.get("R6_held_deg")) else None)
            grid.append(g)
    for d in (0.1, 0.0, -0.1) + REST_SWEEP:
        for F, mu in REST_LOADS:
            for m in ("twin", "searcad"):
                k = f"{m}|{F:g}|{mu:g}|{d:+.2f}"
                if k in rows:
                    rest.append({"model": m, "rest_twin_deg": d, "rest_bench_deg": round(BENCH_REST_AT_TWIN0 + d, 2),
                                 "F_N": F, "mu": mu, **_flat(rows[k])})
    # one-at-a-time sensitivity of the judged R6 cell (331 N mu 0.30, nominal rest): run "sens"
    sens = {}
    for tag in SENS:
        k = f"twin_{tag}|331|0.3|+0.00"
        if k in rows:
            r = rows[k]
            sens[tag] = {"F_N": 331.0, "mu": 0.30, "mu_st": r.get("mu_st"), "S1_Nmm": r.get("S1_Nmm"),
                         "P02_Nmm": r.get("P02_Nmm"), "rest_twin_deg": 0.0, **_flat(r)}
    OUT.write_text(json.dumps({
        "provenance": "simulated (2D latch twins: latch_contact on the CAD contact outlines = 'twin'; SEAR-CAD's latch "
                      "= 'searcad'); springs, friction, rest offsets assumed; jar-off hand estimate on SEAR-CAD A7's "
                      "trigger mass (assumed). Raw rows: audit_out/trig_real_load/rows.jsonl (not committed)",
        "springs_by_mu": {str(k): {"mu_st": v[0], "S1_Nmm": v[1], "P02_Nmm": v[2]} for k, v in SPRINGS.items()},
        "bench_rest_at_twin0_deg": BENCH_REST_AT_TWIN0, "grid": grid, "rest_sweep": rest,
        "sensitivity_R6_331N_mu030": sens}, indent=1, default=str)
        + "\n", encoding="utf-8", newline="\n")
    f = lambda x: "-" if x is None else f"{_sig(x):g}"
    print("| F N | mu | twin floor | SC floor | gap % | twin r38 | twin R6 held | SC R6 held | twin break | SC break | "
          "gap % | twin jar g (trig/hook) | conv |")
    for g in grid:
        t, s = g["twin"] or {}, g["searcad"] or {}
        gp = g.get("gap_pct", {})
        print(f"| {g['F_N']:g} | {g['mu']} | {f(t.get('floor_N'))} | {f(s.get('floor_N'))} | {f(gp.get('floor_N'))} | "
              f"{f(t.get('pull_r38_governing_N'))} | "
              f"{f(t.get('R6_held_deg'))} | {f(s.get('R6_held_deg'))} | {f(t.get('break_deg'))} | "
              f"{f(s.get('break_deg'))} | {f(gp.get('break_deg'))} | {f(t.get('jar_off_g_trigger'))}/"
              f"{f(t.get('jar_off_g_with_hook'))} | {t.get('conv_ok')} | {t.get('error') or s.get('error') or ''}")
    for r in rest:
        print(f"rest {r['model']:8s} twin {r['rest_twin_deg']:+.2f} bench {r['rest_bench_deg']:+.2f} F {r['F_N']:g} "
              f"mu {r['mu']} floor {f(r.get('floor_N'))} R6 {f(r.get('R6_held_deg'))} break {f(r.get('break_deg'))} "
              f"conv {r.get('conv_ok')} {r.get('error') or ''}")
    for tag, r in sens.items():
        print(f"sens {tag:12s} R6 {f(r.get('R6_held_deg'))} floor {f(r.get('floor_N'))} break {f(r.get('break_deg'))} "
              f"conv {r.get('conv_ok')} {r.get('error') or ''}")


def chart():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = json.loads(OUT.read_text(encoding="utf-8"))
    g = {(x["F_N"], x["mu"]): x for x in d["grid"]}
    xs = list(FORCES)
    tw = [(g[(F, 0.05)]["twin"] or {}).get("floor_N") for F in xs]
    sc = [(g[(F, 0.05)]["searcad"] or {}).get("floor_N") for F in xs]
    fig = plt.figure(figsize=(12, 9.6), dpi=100)
    ax = fig.add_axes([0.07, 0.42, 0.9, 0.52])
    w = 0.36
    pos = list(range(len(xs)))
    b1 = ax.bar([p - w / 2 for p in pos], tw, w, color="#3b6ea8", label="Twin on the CAD trigger and sear (judged)")
    b2 = ax.bar([p + w / 2 for p in pos], sc, w, color="#a9b8c9", label="SEAR-CAD latch model (comparison)")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.25, f"{b.get_height():.1f}", ha="center",
                    fontsize=11)
    ax.axhline(15.0, color="#c0392b", lw=2, ls="--")
    ax.text(3.55, 15.25, "15 N target", color="#c0392b", ha="right", fontsize=11)
    ax.axhline(10.0, color="#7f1d1d", lw=2, ls=":")
    ax.text(3.55, 10.25, "10 N minimum (ledger #1 proposal)", color="#7f1d1d", ha="right", fontsize=11)
    ax.axvspan(-0.5, 2.5, color="#f3efe0", zorder=0)
    ax.text(1.0, 19.3, "the bow as built latches here (331-408 N)", ha="center", fontsize=11, color="#6b5d2e")
    ax.set_xlim(-0.5, 3.6)
    ax.set_xticks(pos)
    ax.set_xticklabels(["331 N\n(lightest real latch)", "369 N\n(twin build)", "408 N\n(heaviest real latch)",
                        "517 N\n(old target bow)"], fontsize=11)
    ax.set_ylabel("Lightest trigger pull (N)", fontsize=12)
    ax.set_title("Lightest trigger pull: oiled latch (mu 0.05), soft trigger spring, finger at the groove's low end, "
                 "rest as set (-0.80 deg). Simulated", fontsize=11.5)
    ax.set_ylim(0, 25)
    ax.legend(loc="upper left", fontsize=10.5, ncol=2)
    ax.grid(axis="y", alpha=0.3)
    # the table: twin rows (judged), SEAR-CAD in brackets
    def cell(F, mu, k, fmt):
        t, c = (g[(F, mu)]["twin"] or {}).get(k), (g[(F, mu)]["searcad"] or {}).get(k)
        return f"{fmt(t)} ({fmt(c)})"
    n1 = lambda v: "-" if v is None else f"{v:.1f}"
    a2 = lambda v: "-" if v is None else f"{v:+.2f}"
    a1 = lambda v: "-" if v is None else f"{v:.2f}"
    j0 = lambda v: "-" if v is None else f"{v:.0f}"
    cols = ["331 N", "369 N", "408 N", "517 N"]
    rows = [("Pull, mu 0.05 (N)", [cell(F, 0.05, "floor_N", n1) for F in xs]),
            ("Pull, mu 0.30 (N)", [cell(F, 0.30, "floor_N", n1) for F in xs]),
            ("R6 hold, mu 0.30 (deg)", [cell(F, 0.30, "R6_held_deg", a2) for F in xs]),
            ("Creep, mu 0.30 (deg)", [cell(F, 0.30, "break_deg", a1) for F in xs]),
            ("Creep, mu 0.05 (deg)", [cell(F, 0.05, "break_deg", a1) for F in xs]),
            ("Jar-off, mu 0.05 (g)", [cell(F, 0.05, "jar_off_g_trigger", j0) for F in xs])]
    tax = fig.add_axes([0.02, 0.02, 0.96, 0.30])
    tax.axis("off")
    tb = tax.table(cellText=[[r[0]] + r[1] for r in rows], colLabels=[""] + cols,
                   cellLoc="center", bbox=[0.04, 0.0, 0.92, 1.0], colWidths=[0.24] + [0.19] * 4)
    tb.auto_set_font_size(False)
    tb.set_fontsize(10.5)
    fig.text(0.5, 0.33, "Twin (SEAR-CAD model). Limits: pull 15 N target / 10 N min; R6 <= 0 deg; creep >= 1.5 deg (4 deg = feel).\n"
             "R6 at 331 N passes by 0.03 deg at rest -0.80; +0.07 deg (self-opening) if the rest is set 0.1 deg light", ha="center", fontsize=10.5)
    CARD.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(CARD, facecolor="white")
    plt.close(fig)
    print(CARD)


if __name__ == "__main__":
    {"run": run, "table": table, "chart": chart}[sys.argv[1]](*sys.argv[2:])
