"""TRIG-CHK1: final check of the latch on TRIG-03's final layout (route (b) v3b16, nut bore B(-185.9867, 16.0),
1.25/0.45/0.80 insert, s_in 3.90). Verification only: no rule, window, threshold, preset or sim file is changed.

Every case is a true run of the 2D latch twin (TwinEngine, latch_contact) at the stated string force (517 or 600 N
handed to latch_contact in place of draw_force's value, never a scaled result), with the converged solver step of
the preset (travel 0.05 mm, trigger 0.125 deg). One friction value acts at both contacts (the twin's model); the
nut-sear contact is judged dry, so mu 0.30 is never waived.

Rules (docs/trigger_v2/00_constraints.md D5-D12, 02_profiles.md):
  capture / release      true
  R1  nut-sear contact to the catch edge-break tangent >= 1.0 mm (latched frame and held window)
  R3  sear-trigger engagement 0.8 .. 1.0 mm (latched frame)
  R4  sear-trigger contact to the edge-break tangent >= 0.3 mm at latch and up to 50 % of the break (D10)
  R6  hold angle <= -2 deg at latch (the -5 end dropped by Gabriel 12-14, TRIG-HOLD), never > 0 while held inside the D10 window (D11)
  R7  creep (sear break angle) 2 .. 4 deg, >= 1.5 always
  R8  D5: 15-30 N at mu 0.15, >= 10 N at mu 0.05, <= 45 N at mu 0.30 (517 and 600 N), on the finger band of the
      CAD R 26 blade edge (docs/trigger_v3/pull_model_r8.py: upper limits at the smallest arm in the band, lower
      limits at the largest arm on the edge); springs x1. The TRIG-CHK1 acceptance reading (15-30 N over the whole
      mu 0.05..0.30 band, never above 45 N) is reported beside it.
  R9a Hertz on the loaded path (every frame that carries N_ns / N_st, latch taking the load to the sear break),
      flat land and edge break (spine) alike, axis tilt 2 and 5.6 mrad, <= 3000 MPa
  R12 closer: interference 0, push >= 12 deg and > atan(mu)
  R14 twin convergence check (half travel and trigger step), nominal runs

Modes (4 worker processes, spawn):
  python docs/trigger_chk1/chk1.py nominal                     6 nominal runs + R14 + 12 edge-break runs
  python docs/trigger_chk1/chk1.py split                       the same with nut-sear 0.30, sear-trigger 0.05 / 0.15
  python docs/trigger_chk1/chk1.py lever                       decision-card lever: sear-trigger mu 0.005 (rolling)
  python docs/trigger_chk1/chk1.py corners <band> <F>          one-at-a-time band ends, mu 0.05 / 0.30
  python docs/trigger_chk1/chk1.py mc <band> <n> <seed> <F>    Monte Carlo, uniform in every band, mu 0.05/0.15/0.30
                                                               and the two split cases
  python docs/trigger_chk1/chk1.py tables                      docs/trigger_chk1/chk1_tables.json + markdown rows
band = d12 | wide. Raw rows go to audit_out/chk1/*.jsonl (gitignored).
"""
from __future__ import annotations

import copy
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))
SPEC_PATH = ROOT / "docs" / "trigger_v3" / "trigger_v3_trig03_final_spec.json"
OUT = ROOT / "audit_out" / "chk1"
TABLES = HERE / "chk1_tables.json"

MUS = (0.05, 0.15, 0.30)
# split friction (nut-sear dry 0.30, sear-trigger oiled; DESIGN_LOCK 3): (mu at the nut-sear contact, mu_st)
SPLITS = ((0.30, 0.05), (0.30, 0.15))
LOADS = (517.0, 600.0)
# D12 (docs/trigger_v2/00_constraints.md) and the wide bands of the acceptance (= docs/trigger_v2/viz/review/gate3_wide.py)
BANDS = {
    "d12": {"FACE": 0.08, "DOWEL": 0.02, "OFFSET": 0.02, "PIV_PART": 0.02, "PIV_PLATE": 0.02},
    "wide": {"FACE": 0.08, "DOWEL": 0.03, "OFFSET": 0.05, "PIV_PART": 0.04, "PIV_PLATE": 0.04},
}
EB, CLR = (0.05, 0.20), 0.008

# R9a (assumed): steel on steel, contact lengths of Run 1 (gate3_handcalc.py: nut insert 6.6 - 2 x 0.1, tail dowel
# 6.0 - 2 x 0.3); tilt range of the review (handcalc_review.py RSS 5.6 / 4.9 mrad), judged at 5.6 mrad on both.
E_STAR = 1.0 / (2 * (1 - 0.30 ** 2) / 210000.0)
L_NS, L_ST = 6.4, 5.4
TILTS = (0.0, 0.002, 0.0056)
R9A_ALLOW = 3000.0


def p0_line(F, L, R):
    return math.sqrt(F / L * E_STAR / (math.pi * R))


def misaligned(F, L, R, theta):
    """Peak Hertz pressure of a cylinder (radius R) pressed with F on length L, axes tilted by theta (rad).
    Same model as docs/trigger_v2/viz/review/handcalc_review.py (linear load-approach stiffness)."""
    if F <= 0:
        return 0.0
    q_u = F / L
    if theta <= 0:
        return p0_line(F, L, R)
    b = math.sqrt(4 * q_u * R / (math.pi * E_STAR))
    k_l = math.pi * E_STAR / (2 * math.log(4 * R / b) - 1)
    if theta * L <= 2 * q_u / k_l:
        q_max = q_u + k_l * theta * L / 2
    else:
        Lc = min(math.sqrt(2 * F / (k_l * theta)), L)
        q_max = 2 * F / Lc
    return math.sqrt(q_max * E_STAR / (math.pi * R))


# ---------------------------------------------------------------- geometry helpers
def _to_rel(piv, deg, w):
    """World point -> body-relative (inverse of sim._place_b: world = piv + rot(-deg) rel)."""
    a = math.radians(deg)
    x, z = w[0] - piv[0], w[1] - piv[1]
    return (x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a))


def _dist_prim(prim, q):
    if prim["type"] == "line":
        p0, p1 = np.asarray(prim["p0"]), np.asarray(prim["p1"])
        d = p1 - p0
        t = float(np.clip(np.dot(np.asarray(q) - p0, d) / np.dot(d, d), 0, 1))
        return float(np.linalg.norm(np.asarray(q) - (p0 + t * d)))
    c = np.asarray(prim["c"])
    # arc: distance to the circle, restricted to the arc's angular span (end points otherwise)
    v = np.asarray(q) - c
    ang = math.atan2(v[1], v[0])
    a0 = math.atan2(prim["p0"][1] - c[1], prim["p0"][0] - c[0])
    a1 = math.atan2(prim["p1"][1] - c[1], prim["p1"][0] - c[0])
    span = (a1 - a0) % (2 * math.pi)
    if span > math.pi:
        a0, a1, span = a1, a0, 2 * math.pi - span
    if (ang - a0) % (2 * math.pi) <= span:
        return abs(float(np.linalg.norm(v)) - prim["r"])
    return min(float(np.linalg.norm(np.asarray(q) - np.asarray(prim["p0"]))),
               float(np.linalg.norm(np.asarray(q) - np.asarray(prim["p1"]))))


def classify(chain, q):
    """(primitive name, edge radius or None, residual distance) of the chain primitive nearest to q."""
    best = min(chain, key=lambda p: _dist_prim(p, q))
    return best["name"], (best["r"] if best["type"] == "arc" else None), _dist_prim(best, q)


# ---------------------------------------------------------------- one case
_ENG = None
_TMP = None


def _spec_for(dev):
    from px2_twin.sims.latch_contact import trigger_v3 as G
    base = json.loads(SPEC_PATH.read_text())
    params = copy.deepcopy(base["parameters"])
    params.update({k: v for k, v in dev.items() if not k.startswith("_")})
    if any(not k.startswith("_") for k in dev):
        spec = {"generator": base["generator"], "name": base["name"], **G.generate(params), "parameters": params}
    else:
        spec = base
    piv = dev.get("_piv", {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]})
    spec = copy.deepcopy(spec)
    for k in ("sear", "trigger"):
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + piv[k][0], spec["pivots_B"][k][1] + piv[k][1]]
    nut = (spec["pivots_B"]["nut"][0] + piv["nut"][0], spec["pivots_B"]["nut"][1] + piv["nut"][1])
    return spec, params, nut


def _governing_keys(models, seat_is_cad):
    if seat_is_cad:
        return [k for k in ("statics", "statics_cad_seat") if k in models]
    return list(models)


def r8_arms():
    import pull_model_r8 as R8
    P, c, R, f_lo, f_hi = R8.edge()
    band = [R8.point(P, c, R, s) for s in [-R8.PAD_HALF + 1.5 * i for i in range(int(2 * R8.PAD_HALF / 1.5) + 1)]]
    bottom = R8.point(P, c, R, R * f_lo)
    arm_up = min(min(p["arm_normal_mm"], p["arm_along_x_mm"]) for p in band)
    arm_low = max(bottom["arm_normal_mm"], bottom["arm_along_x_mm"])
    seat = R8.point(P, c, R, 0.0)
    return {"r_rule": R8.R_RULE, "arm_upper_mm": arm_up, "arm_lower_mm": arm_low, "arm_seat_mm": seat["arm_along_x_mm"]}


def run_case(name, dev, mu, F, conv=False):
    global _ENG, _TMP
    from px2_twin.core.engine import TwinEngine, load_preset
    from px2_twin.sims.latch_contact import trigger_v3 as G
    import nut_pivot_cases as C
    if _ENG is None:
        _ENG = TwinEngine()
        C._ENG = _ENG
        _TMP = Path(tempfile.mkdtemp(prefix="chk1_"))
    spec, params, nut = _spec_for(dev)
    p = _TMP / f"{abs(hash((name, mu, F)))}.json"
    p.write_text(json.dumps(spec))
    d = load_preset("trigger_v3_candidate").model_copy(deep=True)
    d.latch.profile_spec_file = str(p)
    d.latch.nut_pivot_B = tuple(nut)
    d.latch.mu = mu
    d.latch.mu_st = dev.get("_mu_st")      # None = mu at both contacts
    d.solver.latch_convergence_check = bool(conv)
    r, seen = C.run_design(d, F)
    row = C.row_of(r, d, name, {"F_draw_N": seen.get("F_draw")})
    lc = r.sims["latch_contact"]
    lc = lc if isinstance(lc, dict) else lc.model_dump(mode="json")
    p.unlink(missing_ok=True)
    allch = {c.id: {"status": c.status, "value": c.value, "note": c.note} for c in r.checks}
    row["checks"]["latch_hold_angle"] = allch.get("latch_hold_angle")
    row["R14"] = allch.get("latch_convergence")
    # ---- R9a along the loaded path
    cf = G.contact_features(params)
    ns_chain, st_chain = cf["nut_sear"]["blade"]["chain_rel_nut_B"], cf["sear_trigger"]["blade"]["chain_rel_trigger_B"]
    r_nose, r_tail = cf["nut_sear"]["dowel"]["r"], cf["sear_trigger"]["dowel"]["r"]
    piv_n, piv_s, piv_t = tuple(d.latch.nut_pivot_B), tuple(spec["pivots_B"]["sear"]), tuple(spec["pivots_B"]["trigger"])
    r9 = {"ns": {}, "st": {}}
    resid = {"ns": 0.0, "st": 0.0}
    brk = lc["sear_break_deg"]
    for f in lc["frames"]:
        for key, Nk, ck, chain, piv, degk, rd, L in (
                ("ns", "N_ns_N", "contact_ns_B", ns_chain, piv_n, "nut_deg", r_nose, L_NS),
                ("st", "N_st_N", "contact_st_B", st_chain, piv_t, "trigger_deg", r_tail, L_ST)):
            N = float(f.get(Nk) or 0.0)
            if N <= 0 or f.get(ck) is None or f.get(degk) is None:
                continue
            if f["phase"] == "trigger_pull" and brk is not None and f["trigger_deg"] is not None and f["trigger_deg"] > brk + 1e-9:
                continue
            q = _to_rel(piv, f[degk], f[ck])
            feat, re_, res = classify(chain, q)
            resid[key] = max(resid[key], res)
            Rp = rd if re_ is None else rd * re_ / (rd + re_)
            where = "flat" if re_ is None else "edge"
            for th in TILTS:
                p0 = misaligned(N, L, Rp, th)
                k = f"{where}_{th * 1e3:.1f}mrad"
                if p0 > r9[key].get(k, {}).get("p0_MPa", -1):
                    r9[key][k] = {"p0_MPa": round(p0, 1), "N": round(N, 1), "feature": feat, "R_eff_mm": round(Rp, 4),
                                  "phase": f["phase"], "trigger_deg": f["trigger_deg"]}
    row["R9a"] = r9
    row["R9a_contact_residual_mm"] = {k: round(v, 4) for k, v in resid.items()}
    row["edge_break_mm"] = params.get("edge_break_mm", 0.1)
    row["dev"] = dev
    row["mu_st"] = dev.get("_mu_st", mu)
    row["F_case"] = F
    return row


def _worker(task):
    t0 = time.time()
    name, dev, mu, F, conv = task
    try:
        row = run_case(name, dev, mu, F, conv)
    except Exception as e:  # report, never hide
        row = {"case": name, "mu": mu, "F_case": F, "dev": dev, "error": repr(e)}
    row["s"] = round(time.time() - t0, 1)
    return row


def run_parallel(tasks, out, procs=4):
    import multiprocessing as mp
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            j = json.loads(l)
            done.add((j["case"], j["mu"], j["F_case"]))
    todo = [t for t in tasks if (t[0], t[2], t[3]) not in done]
    print(f"{out.name}: {len(todo)} to run ({len(done)} done)", flush=True)
    with mp.get_context("spawn").Pool(procs) as pool, open(out, "a", newline="\n") as fh:
        for i, row in enumerate(pool.imap_unordered(_worker, todo)):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            if i % 10 == 0:
                print(f"  {i + 1}/{len(todo)} {row['case']} mu {row['mu']} F {row['F_case']} {row.get('s')} s", flush=True)


# ---------------------------------------------------------------- deviations
def _clr(rng):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0, CLR)
    return [r * math.cos(a), r * math.sin(a)]


def sample(rng, b):
    u = lambda a: float(rng.uniform(-a, a))
    piv = lambda: [u(b["PIV_PART"]) + u(b["PIV_PLATE"]) + c for c in _clr(rng)]
    return {"tol_ns_face_mm": u(b["FACE"]), "tol_st_face_mm": u(b["FACE"]),
            "tol_nose_dowel_B": [u(b["DOWEL"]), u(b["DOWEL"])], "tol_tail_dowel_B": [u(b["DOWEL"]), u(b["DOWEL"])],
            "tol_offset_mm": {"nut": u(b["OFFSET"]), "sear": u(b["OFFSET"]), "trigger": u(b["OFFSET"])},
            "edge_break_mm": float(rng.uniform(*EB)),
            "_piv": {"nut": piv(), "sear": piv(), "trigger": piv()}}


def corner_cases(b):
    z = {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]}
    cases = []
    for k in ("tol_ns_face_mm", "tol_st_face_mm"):
        cases += [(f"{k}{s:+.2f}", {k: s}) for s in (-b["FACE"], b["FACE"])]
    for k in ("tol_nose_dowel_B", "tol_tail_dowel_B"):
        for ax in (0, 1):
            for s in (-b["DOWEL"], b["DOWEL"]):
                v = [0.0, 0.0]
                v[ax] = s
                cases.append((f"{k}[{'xz'[ax]}]{s:+.2f}", {k: v}))
    for part in ("nut", "sear", "trigger"):
        for s in (-b["OFFSET"], b["OFFSET"]):
            cases.append((f"offset_{part}{s:+.2f}", {"tol_offset_mm": {"nut": 0, "sear": 0, "trigger": 0, part: s}}))
        a = b["PIV_PART"] + b["PIV_PLATE"] + CLR
        for ax in (0, 1):
            for s in (-a, a):
                v = copy.deepcopy(z)
                v[part][ax] = s
                cases.append((f"pivot_{part}[{'xz'[ax]}]{s:+.3f}", {"_piv": v}))
    return cases


# ---------------------------------------------------------------- rule evaluation
def rules_of(row, arms):
    """Per-rule (value, pass) for one run."""
    mu, c = row["mu"], row["checks"]
    out = {}
    out["capture"] = (row["captured"], bool(row["captured"]))
    out["release"] = (row["released"], bool(row["released"]))
    r1 = row.get("R1_latch_mm")
    r1w = row.get("R1_window_mm")
    r1m = min(x for x in (r1, r1w) if x is not None) if (r1 is not None or r1w is not None) else None
    out["R1"] = (r1m, r1m is not None and r1m >= 1.0)
    r3 = row.get("R3_mm")
    out["R3"] = (r3, r3 is not None and 0.8 - 1e-9 <= r3 <= 1.0 + 1e-9)
    r4 = row.get("R4_mm")
    out["R4"] = (r4, r4 is not None and r4 >= 0.3)
    h = row.get("hold_deg")
    hs = (c.get("latch_hold_angle") or {}).get("status")
    out["R6"] = (h, h is not None and h <= -2.0 and hs != "FAIL")      # one-sided since Gabriel 12-14 (TRIG-HOLD)
    b = row.get("break_deg")
    out["R7"] = (b, b is not None and 2.0 <= b <= 4.0)
    out["R7_min1.5"] = (b, b is not None and b >= 1.5)
    models = row.get("pull_models_N") or {}
    keys = _governing_keys(models, row.get("seat_is_cad"))
    vals = [models[k] for k in keys if models.get(k) is not None and math.isfinite(models[k])]
    up = max(vals) * arms["r_rule"] / arms["arm_upper_mm"] if vals else None
    low = min(vals) * arms["r_rule"] / arms["arm_lower_mm"] if vals else None
    split = row.get("mu_st", mu) != mu
    # D5 rows are written for one mu at both contacts; a split case (nut-sear dry, sear-trigger oiled) is judged on
    # the acceptance reading (15-30 N and never above 45 N)
    lo_lim, hi_lim = (15.0, 30.0) if split else {0.05: (10.0, None), 0.15: (15.0, 30.0), 0.30: (None, 45.0)}[round(mu, 2)]
    ok8 = (lo_lim is None or low >= lo_lim) and (hi_lim is None or up <= hi_lim) if vals else False
    out["R8"] = ({"upper_N": round(up, 2) if up else None, "lower_N": round(low, 2) if low else None,
                  "r38_N": row.get("pull_N")}, ok8)
    out["R8_accept"] = ({"upper_N": round(up, 2) if up else None, "lower_N": round(low, 2) if low else None},
                        bool(vals) and low >= 15.0 and up <= 30.0)
    out["R8_cap45"] = (round(up, 2) if up else None, bool(vals) and up <= 45.0)
    push_lim = max(12.0, math.degrees(math.atan(mu)))
    out["R12_push"] = (row["min_push_deg"], row["min_push_deg"] >= 12.0 and row["min_push_deg"] > math.degrees(math.atan(mu)))
    out["self_hold"] = ((c.get("latch_self_hold") or {}).get("value"), (c.get("latch_self_hold") or {}).get("status") != "FAIL")
    out["R12_interf"] = (row["max_interf_mm"], row["max_interf_mm"] <= 0.0)
    r9 = row.get("R9a") or {}
    worst = max((v["p0_MPa"] for k in ("ns", "st") for kk, v in r9.get(k, {}).items() if kk.endswith("5.6mrad")), default=None)
    out["R9a"] = (worst, worst is not None and worst <= R9A_ALLOW)
    return out


def load_rows(path):
    p = Path(path)
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def tables():
    arms = r8_arms()
    res = {"provenance": "simulated (2D latch twin, true runs at 517 / 600 N); R9a Hertz and tilt model assumed; "
                         "finger band assumed (pull_model_r8.py)", "r8_arms": arms}
    allnom = load_rows(OUT / "nominal.jsonl") + load_rows(OUT / "split.jsonl")
    nom = [r for r in allnom if r["case"] == "nominal"]
    eb = [r for r in allnom if r["case"].startswith("edge_break")]
    res["nominal_split"] = []
    for r in sorted([r for r in allnom if r["case"].startswith("nominal_st")], key=lambda r: (r["F_case"], r["mu_st"])):
        res["nominal_split"].append({"F": r["F_case"], "mu_ns": r["mu"], "mu_st": r["mu_st"], "rules": rules_of(r, arms),
                                     "R14": r.get("R14"), "N_ns": r["N_ns"], "N_st": r["N_st"], "R9a": r["R9a"]})
    res["nominal"] = []
    for r in sorted(nom, key=lambda r: (r["F_case"], r["mu"])):
        ru = rules_of(r, arms)
        res["nominal"].append({"F": r["F_case"], "mu": r["mu"], "rules": ru, "R14": r.get("R14"),
                               "N_ns": r["N_ns"], "N_st": r["N_st"], "R9a": r["R9a"],
                               "R9a_residual_mm": r.get("R9a_contact_residual_mm")})
    res["edge_break"] = []
    for r in sorted(eb, key=lambda r: (r["case"], r["F_case"], r["mu"])):
        res["edge_break"].append({"case": r["case"], "F": r["F_case"], "mu": r["mu"], "mu_st": r.get("mu_st"),
                                  "rules": rules_of(r, arms),
                                  "R9a": r["R9a"]})
    for band in ("d12", "wide"):
        for kind in ("corners", "mc"):
            for F in LOADS:
                rows = load_rows(OUT / f"{kind}_{band}_{int(F)}.jsonl")
                if not rows:
                    continue
                agg = {}
                errs = [r for r in rows if "error" in r]
                for r in rows:
                    if "error" in r:
                        continue
                    for k, (v, ok) in rules_of(r, arms).items():
                        mk = f"mu{r['mu']:.2f}" + (f"_st{r['mu_st']:.2f}" if r.get("mu_st", r["mu"]) != r["mu"] else "")
                        a = agg.setdefault(mk, {}).setdefault(k, {"n": 0, "pass": 0, "fails": []})
                        a["n"] += 1
                        a["pass"] += int(bool(ok))
                        if not ok and len(a["fails"]) < 6:
                            a["fails"].append(r["case"])
                        num = v if isinstance(v, (int, float)) and not isinstance(v, bool) else (
                            v.get("upper_N") if isinstance(v, dict) else None)
                        if num is not None:
                            a["min"] = min(a.get("min", num), num)
                            a["max"] = max(a.get("max", num), num)
                        if isinstance(v, dict) and v.get("lower_N") is not None:
                            a["lower_min"] = min(a.get("lower_min", v["lower_N"]), v["lower_N"])
                res[f"{kind}_{band}_{int(F)}"] = {"runs": len(rows), "errors": [e["error"] for e in errs][:3], "by_mu": agg}
                if kind == "corners":
                    # sensitivity: per deviation, the change of each continuous result from nominal
                    base = {(r["mu"]): r for r in nom if r["F_case"] == F}
                    sens = {}
                    for r in rows:
                        if "error" in r or r["mu"] not in base:
                            continue
                        b0 = base[r["mu"]]
                        d = {}
                        for k in ("break_deg", "hold_deg", "pull_N", "R1_latch_mm", "R3_mm", "R4_mm", "min_push_deg", "max_interf_mm"):
                            if r.get(k) is not None and b0.get(k) is not None:
                                d[k] = round(r[k] - b0[k], 4)
                        d["released"] = r["released"]
                        sens[f"{r['case']}@mu{r['mu']:.2f}"] = d
                    res[f"{kind}_{band}_{int(F)}"]["delta_from_nominal"] = sens
    # R9b-d restated on the largest force the true runs carry (every frame of the loaded path, nominal and edge-break
    # runs, every mu): linear in the force, on the bases the figures were computed on (TRIG-03 tables, Run 1 hand calcs)
    def nmax(F, key):
        vals = [v["N"] for r in allnom if r["F_case"] == F and "R9a" in r for v in r["R9a"][key].values()]
        return max(vals) if vals else None
    rs = {}
    for F in LOADS:
        rs[int(F)] = {"N_ns_run_max": nmax(F, "ns"), "N_st_run_max": nmax(F, "st")}
    n5, n6 = rs[517]["N_ns_run_max"], rs[600]["N_ns_run_max"]
    s6 = rs[600]["N_st_run_max"]
    k_ns_r1, k_st_r1 = n6 / (922.7 * 1.0686), s6 / 418.3   # Run 1 bases (pull_model.md 4.2)
    rest = [
        # rule, item, value, limit, basis
        ("R9c", "nut insert bond alone, 600 N mu 0.30, w 6.4, worst chamfer L 4.8686", 0.30 * n6 / (6.4 * 4.8686), 10.0,
         "TRIG-03 method (drag / bonded area), N_ns run max"),
        ("R9c", "nut insert bond alone, 517 N mu 0.30, w 6.4, worst chamfer", 0.30 * n5 / (6.4 * 4.8686), 10.0, "same"),
        ("R9b", "7075 shoulder flat, worst stack 0.21 mm, drag method, 600 N", 0.30 * n6 / (6.4 * 0.21), 250.0,
         "TRIG-03 / audited A7n method"),
        ("R9b", "7075 shoulder flat, worst stack 0.21 mm, FE shoulder reaction 349.2 N/kN (bond intact), 600 N",
         0.3492 * n6 / (6.4 * 0.21), 250.0, "TRIG-03 FE root_intact worst combo (audit TRIG-03.5 note)"),
        ("R9b", "same, nominal stack 0.27 mm, FE reaction, 600 N", 0.3492 * n6 / (6.4 * 0.27), 250.0, "same"),
        ("R9b", "same, worst stack, FE reaction, 517 N", 0.3492 * n5 / (6.4 * 0.21), 250.0, "same"),
        ("insert tip FE", "tip_away_intact, min tip 0.79, W 6.4, 517 N fatigue", 843.6 * n5 / 1000 * 6.6 / 6.4, 763.5,
         "TRIG-03 FE 843.6 MPa/kN at W 6.6"),
        ("insert tip FE", "same with the audit's face-mesh factor 836.9/843.2", 843.6 * 836.9 / 843.2 * n5 / 1000 * 6.6 / 6.4,
         763.5, "audit TRIG-03.5"),
        ("insert tip FE", "same at W 6.6 (full insert width)", 843.6 * n5 / 1000, 763.5, "TRIG-03 FE"),
        ("insert tip FE", "tip_away_intact, W 6.4, 600 N static", 843.6 * n6 / 1000 * 6.6 / 6.4, 1000.0, "TRIG-03 FE"),
        ("insert root FE", "root_lost (s <= 0.6), W 6.4, 517 N fatigue", 769.7 * n5 / 1000 * 6.6 / 6.4, 763.5, "TRIG-03 FE"),
        ("insert root FE", "root_lost, W 6.4, 600 N static", 769.7 * n6 / 1000 * 6.6 / 6.4, 1000.0, "TRIG-03 FE"),
        ("R9d", "sear cheeks root bending, 600 N", 164.6 * k_ns_r1, 251.5, "Run 1 hand calc x N_ns run max / 986.0"),
        ("R9d", "sear centre-plate tail root, 600 N", 111.0 * k_st_r1, 251.5, "Run 1 x N_st run max / 418.3"),
        ("R9d", "trigger hook root, 600 N", 67.81 * k_st_r1, 251.5, "same"),
        ("R9d", "nut catch root, 600 N", 89.76 * k_ns_r1, 251.5, "Run 1 x N_ns ratio"),
        ("R9b", "sear cheek holes (nose dowel), 600 N", 94.04 * k_ns_r1, 250.0, "Run 1 x N_ns ratio"),
        ("R9b", "7075 under the trigger blade, 600 N", 57.02 * k_st_r1, 250.0, "Run 1 x N_st ratio"),
        ("R9b", "tail dowel seat, 600 N", 23.12 * k_st_r1, 250.0, "Run 1 x N_st ratio"),
        ("R9c", "trigger blade bond, 600 N", 6.935 * k_st_r1, 10.0, "Run 1 x N_st ratio"),
    ]
    res["run_max_forces"] = rs
    res["restated_R9bcd"] = [{"rule": a, "item": b, "value": round(c, 2), "limit": d, "pass": c <= d, "basis": e}
                             for a, b, c, d, e in rest]
    TABLES.write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("edge_break",)}, indent=1, default=str)[:20000])


if __name__ == "__main__":
    import multiprocessing as mp
    mp.freeze_support()
    mode = sys.argv[1]
    if mode == "nominal":
        tasks = [("nominal", {}, mu, F, True) for F in LOADS for mu in MUS]
        tasks += [(f"edge_break{e:.2f}", {"edge_break_mm": e}, mu, F, False) for e in EB for F in LOADS for mu in MUS]
        run_parallel(tasks, OUT / "nominal.jsonl")
    elif mode == "split":
        tasks = [(f"nominal_st{ms:.2f}", {"_mu_st": ms}, mn, F, True) for F in LOADS for mn, ms in SPLITS]
        tasks += [(f"edge_break{e:.2f}_st{ms:.2f}", {"edge_break_mm": e, "_mu_st": ms}, mn, F, False)
                  for e in EB for F in LOADS for mn, ms in SPLITS]
        run_parallel(tasks, OUT / "split.jsonl")
    elif mode == "lever":
        # decision-card lever (not a verdict): sear-trigger friction ~0 (a rolling tail contact), nut-sear 0.05 / 0.30
        tasks = [(f"lever_st{ms:.3f}", {"_mu_st": ms}, mn, F, False) for F in LOADS for mn in (0.05, 0.30) for ms in (0.005,)]
        run_parallel(tasks, OUT / "lever.jsonl")
    elif mode == "corners":
        band, F = sys.argv[2], float(sys.argv[3])
        mus = tuple(float(m) for m in sys.argv[4].split(",")) if len(sys.argv) > 4 else (0.05, 0.30)
        tasks = [(n, dev, mu, F, False) for n, dev in corner_cases(BANDS[band]) for mu in mus]
        run_parallel(tasks, OUT / f"corners_{band}_{int(F)}.jsonl")
    elif mode == "mc":
        band, n, seed, F = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
        rng = np.random.default_rng(seed)
        devs = [sample(rng, BANDS[band]) for _ in range(n)]
        tasks = [(f"mc{band}{seed}_{i}", dev, mu, F, False) for i, dev in enumerate(devs) for mu in MUS]
        tasks += [(f"mc{band}{seed}_{i}_st{ms:.2f}", {**dev, "_mu_st": ms}, mn, F, False)
                  for i, dev in enumerate(devs) for mn, ms in SPLITS]
        run_parallel(tasks, OUT / f"mc_{band}_{int(F)}.jsonl")
    elif mode == "tables":
        tables()
    elif mode == "mdtable":
        # yield per rule (pass / runs) for the handoff, from chk1_tables.json
        t = json.loads(TABLES.read_text())
        rules = ("capture", "release", "R1", "R3", "R4", "R6", "R7", "R8", "R8_cap45", "R9a", "R12_push", "R12_interf")
        for band in ("d12", "wide"):
            for F in LOADS:
                k = f"mc_{band}_{int(F)}"
                if k not in t:
                    continue
                cols = sorted(t[k]["by_mu"])
                print(f"\n**{band.upper()} bands, {int(F)} N** ({t[k]['runs']} runs, errors {len(t[k]['errors'])})\n")
                print("| Rule | " + " | ".join(c.replace("_", " ") for c in cols) + " |")
                print("|---|" + "---|" * len(cols))
                for r in rules:
                    cells = []
                    for c in cols:
                        a = t[k]["by_mu"][c].get(r)
                        if not a:
                            cells.append("-")
                            continue
                        rng = f" ({a['min']:.3g}–{a['max']:.3g})" if "min" in a and r not in ("capture", "release") else ""
                        cells.append(f"{a['pass']}/{a['n']}{rng}")
                    print(f"| {r} | " + " | ".join(cells) + " |")
