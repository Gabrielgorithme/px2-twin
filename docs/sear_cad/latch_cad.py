"""SEAR-CAD A6: latch twin at the design point (v -1.00, lobe trim c 5.49, spring s -31.2, trigger rest -1.55) with
>= 300 full Wide draws, TRIG-CHK1's one-at-a-time Wide corners, a common cutter offset on the sear and trigger outlines,
and the "p3d" compliance path repaired. A copy of SEAR-7075D's latch_wide.py (left untouched) with these changes:
  - the Wide sample generator returns N_MC = 500 seeded samples (SEAR-7075D's returned max(n, 40) with n = 40: only 40
    draws could exist); draws 0..39 are the same as SEAR-7075D's (same seed, same order);
  - band "corner:<i>": TRIG-CHK1 corner_cases(Wide)[i] alone (others zero); band "cut:<+/-o>": a common outline offset o
    on the sear and the trigger (one cutter, one CAM offset on both parts), others zero;
  - COMP "p3d": nose-dowel and axle displacements relative to the pivot pin from pivot3d's own 3D run (stored by
    docs/sear_cad/pivot3d.py as runs[<tag>]["u_rel_600_mm"]); SEAR-7075D's line 34 named a run that does not exist.
The nut terms of a sample (ns face, nut offset) do not enter the generator (frozen steel nut), as in SEAR-BUSH.

    python docs/sear_cad/latch_cad.py run <set> [workers]   sets: wmc:<d>:<rest>:<n0>-<n1>[:loads], corners:<d>:<rest>,
                                                            cut:<d>:<rest>, nom:<d>:<rest>  (+ to chain)
    python docs/sear_cad/latch_cad.py table                 -> docs/sear_cad/latch_rows.json
Labels: latch twin simulated (2D); compliance simulated (3D FE); tolerance bands, springs, finger band assumed.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "sear_bush"))
sys.path.insert(0, str(ROOT))
RAW = ROOT / "audit_out" / "sear_cad"
COMP = os.environ.get("SEARCAD_COMP", "d2_7075")
P3D_RUN = os.environ.get("SEARCAD_P3D_RUN", "")
N_MC = 500
sys.path.insert(0, str(HERE))
import design_point as DP  # noqa: E402
DESIGN = DP.LATCH_DESIGN
LOADS = "d517_mu005,d517_mu030"


def compliance():
    if COMP == "p3d":
        d = json.loads((HERE / "pivot3d.json").read_text())["runs"][P3D_RUN]["u_rel_600_mm"]
        return d["nose_dowel"], d["axle"]
    u = json.loads((ROOT / "docs" / "sear_7075" / "sear7075_fe.json").read_text())["cases"]["7075_600_mu030"]["u_mean_xz_mm"]
    pin = u["pivot_pin"]
    nose = [u["nose_dowel"][0] - pin[0], u["nose_dowel"][1] - pin[1]]
    ax = [u["roller_axle"][0] - pin[0] + (-0.02324) * 600 / 517, u["roller_axle"][1] - pin[1] + 0.00868 * 600 / 517]
    return nose, ax


def zero_sample():
    return {"tol_ns_face_mm": 0.0, "tol_st_face_mm": 0.0, "tol_nose_dowel_B": [0.0, 0.0], "tol_tail_dowel_B": [0.0, 0.0],
            "tol_offset_mm": {"nut": 0.0, "sear": 0.0, "trigger": 0.0}, "edge_break_mm": 0.125,
            "_piv": {"nut": [0.0, 0.0], "sear": [0.0, 0.0], "trigger": [0.0, 0.0]}}


def corner_list():
    import chk1
    return chk1.corner_cases(chk1.BANDS["wide"])


def patch(band="wide"):
    import bush_twin as B
    import hold_twin as H
    import chk1
    B.RAW = RAW / COMP / band.replace(":", "_")
    B.L2_EXTRA_517 = (0.0, 0.0)
    B.L2_EXTRA_517_CAD = (0.0, 0.0)
    nose, axle = compliance()

    def offsets(F, rigid=False):
        if rigid:
            return [0.0, 0.0], [0.0, 0.0]
        f = F / 600.0
        return [nose[0] * f, nose[1] * f], [axle[0] * f, axle[1] * f]
    B.offsets = offsets
    if band == "wide":
        def mc_devs(n=N_MC, seed=H.MC_SEED):
            rng = np.random.default_rng(seed)
            return [chk1.sample(rng, chk1.BANDS["wide"]) for _ in range(max(n, N_MC))]
        H.mc_devs = mc_devs
    elif band.startswith(("corner:", "cut:")):
        s = zero_sample()
        if band.startswith("corner:"):
            s.update(corner_list()[int(band.split(":")[1])][1])
        else:
            o = float(band.split(":")[1])
            s["tol_offset_mm"] = {"nut": 0.0, "sear": o, "trigger": o}
        H.mc_devs = lambda n=1, seed=0: [s]
    return B


def _job(task):
    band, t = task
    B = patch(band)
    r = B._job(t)
    r["band"] = band
    return r


def tasks(which):
    import bush_twin as B
    kind, d, rest = which.split(":")[:3]
    if kind == "wmc":
        rng = which.split(":")[3]
        loads = which.split(":")[4] if which.count(":") > 3 else LOADS
        return [("wide", t) for t in B.tasks_for(f"fmc:{d}:{rest}:{rng}:{loads}")]
    if kind == "corners":
        return [(f"corner:{i}", t) for i in range(len(corner_list()))
                for t in B.tasks_for(f"fmc:{d}:{rest}:0-1:{LOADS}")]
    if kind == "cut":
        return [(f"cut:{o:+.2f}", t) for o in (-0.05, 0.05) for t in B.tasks_for(f"fmc:{d}:{rest}:0-1:{LOADS}")]
    if kind == "nom":
        return [("nom", t) for t in B.tasks_for(f"sens:{d}:{rest}:{LOADS},d600_mu030")]
    raise SystemExit(which)


def cname(band, t):
    import bush_twin as B
    return B.case_name(*t) + ("" if band == "nom" else f"_{band}")


def run(which, workers="4"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    B = patch("nom")
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / f"rows_{COMP}{P3D_RUN and '_' + P3D_RUN}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(l)["case_band"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}
    todo = [t for w in which.split("+") for t in tasks(w) if cname(*t) not in done]
    print(f"{len(todo)} to run", flush=True)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for task, r in zip(todo, ex.map(_job, todo)):
            r["case_band"] = cname(*task)
            with path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r, default=str) + "\n")
            s = B.summary(r)
            print(f"{r['case_band']:64s} {r.get('s')} s | break {s.get('R7_break_deg')} pull {s.get('R8_lower_N')}-"
                  f"{s.get('R8_upper_N')} R3 {s.get('R3_mm')} fails {s.get('fails')}", flush=True)


def table():
    """latch_rows.json: per file and group (nom / wide MC / corners / cut): creep (largest break at mu 0.30), floor
    (smallest lower pull at 517 N mu 0.05), R3 range, draws, failures per row and the one-sided 95 % upper bound on the
    failure rate (exact binomial; 0 of n -> 1 - 0.05^(1/n))."""
    import re
    import bush_twin as B
    from scipy.stats import beta
    out = {"_labels": "simulated (latch twin of SEAR-BUSH); Wide = TRIG-CHK1 Wide bands; bound = exact binomial 95 % "
                      "one-sided on the per-draw failure rate", "files": {}}
    for path in sorted(RAW.glob("rows_*.jsonl")):
        groups = {}
        for l in path.read_text(encoding="utf-8").splitlines():
            if not l.strip():
                continue
            r = json.loads(l)
            s = B.summary(r)
            m = re.match(r"(l2cad_v[-0-9.]+_c[-0-9.]+_s[-0-9.]+)_(d\d+_mu\d+)_rest([-+0-9.]+)(?:_mc(f\d+))?(?:_(.*))?",
                         r["case_band"])
            if not m:
                continue
            d, load, rest, mc, band = m.groups()
            band = band or "nom"
            gk = "wide_mc" if band == "wide" else ("corners" if band.startswith("corner") else
                                                    ("cut" if band.startswith("cut") else "nom"))
            g = groups.setdefault(f"{d}|rest{rest}|{gk}", {})
            key = mc if gk == "wide_mc" else band
            dr = g.setdefault(key, {"creep": None, "floor": None, "R3": [], "fails": set()})
            if not r.get("captured", True) or r.get("rules_error"):
                # no latch found (the twin's capture fails): counted as a failure of every row, never dropped
                dr["fails"].add("no_latch_" + load)
                if "mu030" in load:
                    dr["creep"] = 99.0
                else:
                    dr["floor"] = -1.0
                dr["R3"].append(0.0)
            if "mu030" in load and s.get("R7_break_deg") is not None:
                dr["creep"] = max(dr["creep"] or -9, s["R7_break_deg"])
            if load == "d517_mu005" and s.get("R8_lower_N") is not None:
                dr["floor"] = s["R8_lower_N"]
            if s.get("R3_mm") is not None:
                dr["R3"].append(s["R3_mm"])
            dr["fails"].update(s.get("fails") or [])
        fo = {}
        for k, g in sorted(groups.items()):
            full = {i: v for i, v in g.items() if v["creep"] is not None and v["floor"] is not None and v["R3"]}
            if not full:
                continue
            n = len(full)
            fc = sum(v["creep"] > 4.0 for v in full.values())
            ff = sum(v["floor"] < 15.0 for v in full.values())
            fr = sum(min(v["R3"]) < 0.8 or max(v["R3"]) > 1.0 for v in full.values())
            # session 3: R3 > 2 mm is the twin's vertex fallback (its exact sear-trigger contact never engaged within
            # the 3 um guard on any held frame, scratch r3diag): counted in "R3" as read, and listed here apart
            r3fb = sorted(i for i, v in full.items() if max(v["R3"]) > 2.0)
            fo_ = sum(bool(v["fails"]) for v in full.values())
            fany = sum((v["creep"] > 4.0) or (v["floor"] < 15.0) or min(v["R3"]) < 0.8 or max(v["R3"]) > 1.0 or bool(v["fails"])
                       for v in full.values())
            ub = lambda x: round(float(beta.ppf(0.95, x + 1, n - x)) if x < n else 1.0, 4)
            cr = [v["creep"] for v in full.values()]
            fl = [v["floor"] for v in full.values()]
            r3 = [x for v in full.values() for x in v["R3"]]
            fo[k] = {"draws": n, "creep_max_deg": max(cr), "creep_margin_deg": round(4.0 - max(cr), 3),
                     "creep_p99_deg": round(float(np.percentile(cr, 99)), 3),
                     "floor_min_N": min(fl), "floor_margin_N": round(min(fl) - 15.0, 2),
                     "floor_p01_N": round(float(np.percentile(fl, 1)), 2),
                     "R3_range_mm": [min(r3), max(r3)], "R3_margin_mm": round(min(min(r3) - 0.8, 1.0 - max(r3)), 4),
                     "fails": {"creep": fc, "floor": ff, "R3": fr, "twin_other": fo_, "any": fany},
                     "R3_vertex_fallback_draws": r3fb,
                     "no_latch_draws": sorted(i for i, v in full.items() if any(f.startswith("no_latch") for f in v["fails"])),
                     "bound95_any": ub(fany), "bound95_creep": ub(fc), "bound95_floor": ub(ff), "bound95_R3": ub(fr),
                     "worst": {"creep": max(full, key=lambda i: full[i]["creep"]),
                               "floor": min(full, key=lambda i: full[i]["floor"])}}
        out["files"][path.stem] = fo
    (HERE / "latch_rows.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    for f, fo in out["files"].items():
        for k, v in fo.items():
            print(f, k, v)


def surrogate(n=200000, seed=7):
    """Interim (estimate): a piecewise-linear response built from the twin's one-at-a-time Wide corners (slope per
    deviation and sign from each corner pair), checked against the full Wide draws already run, then sampled n times
    with chk1.sample at the Wide bands (the edge break and the nut terms are not in the corners: their effect shows
    in the check's residual). -> latch_surrogate.json"""
    import bush_twin as B
    import chk1
    import hold_twin as H  # noqa: F401
    rows = {}
    for l in (RAW / f"rows_{COMP}.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            rows[r["case_band"]] = B.summary(r)
    base = f"{DESIGN}_%s_rest-1.55"

    def resp(suffix):
        a, b = rows.get(base % "d517_mu030" + suffix), rows.get(base % "d517_mu005" + suffix)
        if not a or not b:
            return None
        return {"creep": a["R7_break_deg"], "floor": b["R8_lower_N"], "R3lo": min(a["R3_mm"], b["R3_mm"]),
                "R3hi": max(a["R3_mm"], b["R3_mm"])}
    y0 = resp("")
    corners = corner_list()
    terms = []
    for i, (name, dev) in enumerate(corners):
        y = resp(f"_mcf0_corner:{i}")
        if y is None:
            continue
        terms.append((name, dev, y))

    def flat(d):
        s_ = zero_sample()
        s_.update(d)
        v = {"tol_st_face_mm": s_["tol_st_face_mm"], "tol_ns_face_mm": s_["tol_ns_face_mm"]}
        for k in ("tol_nose_dowel_B", "tol_tail_dowel_B"):
            v[k + "x"], v[k + "z"] = s_[k]
        for part in ("nut", "sear", "trigger"):
            v[f"piv_{part}x"], v[f"piv_{part}z"] = s_["_piv"][part]
            v[f"off_{part}"] = s_["tol_offset_mm"][part]
        return v
    slopes = {}
    for name, dev, y in terms:
        f = flat(dev)
        (k, val), = [(k, v) for k, v in f.items() if abs(v) > 1e-12]
        for q in y0:
            slopes.setdefault((k, q), {})["+" if val > 0 else "-"] = (y[q] - y0[q]) / val

    def predict(smp):
        f = flat(smp)
        out = dict(y0)
        for (k, q), sl in slopes.items():
            v = f[k]
            if v:
                out[q] += v * sl.get("+" if v > 0 else "-", 0.0)
        return out
    rng = np.random.default_rng(H.MC_SEED)
    draws = [chk1.sample(rng, chk1.BANDS["wide"]) for _ in range(N_MC)]
    check = []
    for i in range(N_MC):
        y = resp(f"_mcf{i}_wide")
        if y:
            p_ = predict(draws[i])
            check.append({q: round(p_[q] - y[q], 4) for q in y})
    rng2 = np.random.default_rng(seed)
    P = [predict(chk1.sample(rng2, chk1.BANDS["wide"])) for _ in range(n)]
    res = {}
    err = {q: max(abs(c[q]) for c in check) for q in y0} if check else {}
    for q, lim, side in (("creep", 4.0, "hi"), ("floor", 15.0, "lo"), ("R3lo", 0.8, "lo"), ("R3hi", 1.0, "hi")):
        v = np.array([p_[q] for p_ in P])
        e = err.get(q, 0.0)
        fails = int((v > lim - e).sum()) if side == "hi" else int((v < lim + e).sum())
        res[q] = {"min": round(float(v.min()), 4), "max": round(float(v.max()), 4), "p0.1": round(float(np.percentile(v, 0.1)), 4),
                  "p99.9": round(float(np.percentile(v, 99.9)), 4), "max_check_error": e,
                  "fails_with_check_error_margin": fails, "of": n}
    cr = np.array([p_["creep"] for p_ in P])
    fl = np.array([p_["floor"] for p_ in P])
    anyf = (cr > 4.0) | (fl < 15.0)
    # variant 2, the rest re-set per build on the eccentric bushes: along the rest, floor moves 7.2 N per deg of creep
    # (SEAR-7075D nominal grid, rest -1.40 -> -1.55: +0.149 deg, +1.07 N); a rest exists iff floor - 7.2 creep >= 15 - 28.8
    k = 1.07 / 0.149
    infeasible = (fl - k * cr) < (15.0 - k * 4.0)
    res["joint"] = {"creep_or_floor_fails": int(anyf.sum()), "of": n, "rate_pct": round(100 * float(anyf.mean()), 3),
                    "rest_adjust_N_per_deg": round(k, 2), "no_rest_fixes_it": int(infeasible.sum()),
                    "rest_shift_needed_deg_p99.9": round(float(np.percentile(np.maximum(cr - 4.0, 0) / 1.0, 99.9)), 3),
                    "creep_fails_raw": int((cr > 4.0).sum()), "floor_fails_raw": int((fl < 15.0).sum())}
    out = {"_labels": "estimate: linear surrogate of the latch twin (simulated corners), checked against full draws",
           "corners_used": len(terms), "of_corners": len(corners), "full_draws_checked": len(check), "nominal": y0,
           "check_errors": check, "rows": res}
    (HERE / "latch_surrogate.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    print(json.dumps({k: v for k, v in out.items() if k != "check_errors"}, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], *(sys.argv[3:4] or ["4"]))
    elif sys.argv[1] == "table":
        table()
    elif sys.argv[1] == "surrogate":
        surrogate()
