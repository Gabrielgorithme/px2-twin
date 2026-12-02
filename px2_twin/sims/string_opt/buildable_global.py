"""STR-13 rework (audit STR-13.1 F1, F2): a coarse global pass per carrier and family before the local search.

Audit STR-13.1 F1: the first searches were local (one seed per region, from STR-02's best map row) and missed a
better 0.77 % build 18 mm inside the between-limbs region. This module:

1. `coarse`: solves a 15 mm grid over the body-plate and between-limbs regions (the symmetric, rear-stop regions of
   `buildable.regions()`), each grid anchor at five absolute cable lengths around the length that puts the cam at the
   CAD Load pose (ref - 4, + 2, + 8, + 14, + 20 mm), each on the strain line of both caps (1.00 % and 0.77 %). Every
   solve goes through `buildable.Store` (cached in audit_out/str13/roots.csv, resumable).
2. `search`: per carrier and family, the best two coarse roots that are at least 20 mm apart seed the compass
   search of `buildable.pattern_search` (steps 5 / 2.5 / 1.25 / 0.625 mm), and each search is refined at
   0.3125 / 0.156 / 0.078 mm until the last level moves the best by < 0.1 J (acceptance line 3). The knob slot and the
   new ear are small (a 5 mm line, 15 mm^2) and keep the local search of `buildable.py`, at the same brace floor.

Brace floor (audit STR-13.1 F2): a pick must hold `buildable.FLOOR_N` = 5 N of primary tension at brace at E 35 (the
lowest tension over the draw, at its own width). The reason: the floor-0 optima sit on the slack edge, where 0.25 mm of
cable takes the brace to zero; the auditor's sensitivity run showed 5-7 N keeps tension over -0.25 ... +1.0 mm of
cable. Each pick is then checked with `tolerance` (cable -0.5 ... +1.0 mm, primary +-0.25 mm) and its window is
reported. Floor 0 (only "> 0", the twin's rule) is kept for comparison in Table 4.

Usage (repo root, at most 4 workers on Winder):
    python -m px2_twin.sims.string_opt.buildable_global coarse --workers 4
    python -m px2_twin.sims.string_opt.buildable_global search --workers 4
    python -m px2_twin.sims.string_opt.buildable_global tolerance --workers 4
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from shapely.geometry import Point

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.string_opt.buildable import (
    CAP_P1, CAP_P2, FLOOR_N, OUT, Store, evaluate, objective, pattern_search, regions,
)
from px2_twin.sims.string_opt.sweep import ref_cable_length

STEP = 15.0
DLS = (-4.0, 2.0, 8.0, 14.0, 20.0)
CARRIERS = ("body", "between")
FAMILIES = ("P1_w30", "P1_w25", "P2", "P2_w25")  # P2_w25: its own search (the 30 mm pick at 25 mm misses the floor)
RES = OUT / "global_results.json"
TOL = OUT / "tolerance_results.json"


def cap_of(fam: str) -> float:
    return CAP_P1 if fam.startswith("P1") else CAP_P2


def dlp0_of(cap: float) -> float:
    return 35.0 if cap < 0.9 else 20.0


def grid(reg, step: float = STEP) -> list[tuple[float, float]]:
    x0, y0, x1, y1 = reg.bounds
    pts = []
    for x in np.arange(math.floor(x0 / step) * step, x1 + 1e-9, step):
        for y in np.arange(math.floor(y0 / step) * step, y1 + 1e-9, step):
            if reg.contains(Point(float(x), float(y))):
                pts.append((float(x), float(y)))
    return pts


def coarse_jobs(caps=(CAP_P2, CAP_P1)) -> list[tuple]:
    reg, cad = regions(), load_snapshot()
    jobs = []
    for car in CARRIERS:
        for x, y in grid(reg[car]):
            try:
                lr = ref_cable_length((x, y), cad)
            except Exception:  # no wrap solution at this anchor: nothing to solve
                continue
            for cap in caps:
                for d in DLS:
                    jobs.append((x, y, round(lr + d, 3), cap, dlp0_of(cap)))
    return jobs


def coarse_rows(store: Store, car: str, fam: str) -> list[dict]:
    """Every cached root inside the carrier's region on the family's strain line, with its objective."""
    reg, cap = regions()[car], cap_of(fam)
    out = []
    for k, r in store.cache.items():
        if abs(k[3] - cap) > 1e-9 or not reg.buffer(1e-6).contains(Point(k[0], k[1])):
            continue
        e = evaluate(r, fam)
        out.append(dict(x=k[0], y=k[1], ls=k[2], dLp=r.get("dLp_mm"), obj=objective(e, r), ev=e))
    return out


def seeds(store: Store, car: str, fam: str, n: int = 2, sep: float = 20.0) -> list[dict]:
    rows = sorted([r for r in coarse_rows(store, car, fam) if r["obj"] > 0], key=lambda r: -r["obj"])
    pick = []
    for r in rows:
        if all(math.hypot(r["x"] - p["x"], r["y"] - p["y"]) >= sep for p in pick):
            pick.append(r)
        if len(pick) == n:
            break
    return pick


def search(store: Store, workers: int, carriers=CARRIERS, families=FAMILIES):
    reg = regions()
    results = json.loads(RES.read_text()) if RES.exists() else {}
    for car in carriers:
        for fam in families:
            for i, s in enumerate(seeds(store, car, fam)):
                key = f"{car}|{fam}|seed{i}"
                if key in results and results[key].get("done"):
                    continue
                t0 = time.perf_counter()
                print(key, "seed", s["x"], s["y"], s["ls"], round(s["obj"], 3), flush=True)
                sr = pattern_search(store, reg[car], fam, (s["x"], s["y"], s["ls"], s["dLp"]), workers,
                                    log=lambda m: print(m, flush=True))
                b = sr["best"]
                hist = sr["history"]
                levels = []
                for da, dl in ((0.3125, 0.25), (0.15625, 0.125), (0.078125, 0.0625)):
                    e0 = b["E"]
                    sr = pattern_search(store, reg[car], fam, (b["x"], b["y"], b["ls"], b["row"].get("dLp_mm")),
                                        workers, steps=((da, dl),), log=lambda m: print(m, flush=True))
                    b = sr["best"]
                    hist += [dict(h, step=da) for h in sr["history"][1:]]
                    levels.append(dict(step=da, moved_J=b["E"] - e0))
                    if b["E"] - e0 < 0.1:
                        break
                results[key] = dict(carrier=car, fam=fam, x=b["x"], y=b["y"], ls=b["ls"], E=b["E"],
                                    dLp=b["row"].get("dLp_mm"), seed=dict(x=s["x"], y=s["y"], ls=s["ls"], E=s["obj"]),
                                    history=hist, refine_levels=levels, minutes=(time.perf_counter() - t0) / 60,
                                    done=True)
                RES.write_text(json.dumps(results, indent=1))
                print(key, "best", round(b["E"], 4), b["x"], b["y"], b["ls"], f"{results[key]['minutes']:.1f} min",
                      flush=True)


def best_per_family(results: dict | None = None) -> dict:
    """car|fam -> the best of its seeded searches."""
    results = results if results is not None else (json.loads(RES.read_text()) if RES.exists() else {})
    best = {}
    for key, v in results.items():
        k = f"{v['carrier']}|{v['fam']}"
        if v["E"] > 0 and (k not in best or v["E"] > best[k]["E"]):
            best[k] = dict(v, key=key)
    return best


# ----------------------------------------------------------------------------- string-length tolerance of a pick

DLS_TOL = (-0.5, -0.25, 0.25, 0.5, 1.0)
DLP_TOL = (-0.25, 0.25)


def _tol_job(a):
    from px2_twin.sims.string_opt.buildable import k_section, strain_total
    from px2_twin.sims.string_opt.sweep import solve_case

    name, width, dlp, x, y, ls, which, d = a
    r = solve_case(round(dlp, 3), None, (x, y), ls_abs=ls, track="mesh")
    out = dict(name=name, which=which, d=d, status=r.get("status"))
    if r.get("strain_pct") is not None:
        out.update(eps=strain_total(r), minTp_N=(r.get("min_Tp_N") or 0.0) * k_section(width),
                   E_J=r["stored_J"] * k_section(width), wrap_brace_deg=r.get("pri_leave_brace_deg"),
                   brace_x=r.get("brace_x"))
    return out


def tolerance_jobs(picks: list[dict]) -> list[tuple]:
    jobs = []
    for p in picks:
        base = (p["name"], p["width"], p["dLp"], p["x"], p["y"])
        jobs.append(base + (p["ls"], "nominal", 0.0))
        jobs += [base[:2] + (p["dLp"], p["x"], p["y"], p["ls"] + d, "cable", d) for d in DLS_TOL]
        jobs += [base[:2] + (p["dLp"] + d, p["x"], p["y"], p["ls"], "primary", d) for d in DLP_TOL]
    return jobs


def window(rows: list[dict], cap: float) -> dict:
    """Cable-length window around nominal (on the solved offsets) where the build is tensioned at brace and at or
    under the strain cap + the root band (0.003 %, the band every root of the search is solved to)."""
    cab = sorted([r for r in rows if r["which"] in ("cable", "nominal")], key=lambda r: r["d"])
    good = [r["d"] for r in cab if r.get("eps") is not None and r["status"] == "ok" and r["minTp_N"] > 0.0
            and r["eps"] <= cap + 0.003 + 1e-9]
    lo = hi = 0.0
    ds = [r["d"] for r in cab]
    i0 = ds.index(0.0)
    for r in reversed(cab[:i0]):
        if r["d"] in good:
            lo = r["d"]
        else:
            break
    for r in cab[i0 + 1:]:
        if r["d"] in good:
            hi = r["d"]
        else:
            break
    return dict(lo_mm=lo, hi_mm=hi, width_mm=hi - lo, nominal_ok=0.0 in good)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["coarse", "search", "tolerance"])
    ap.add_argument("--workers", type=int, required=True)
    ap.add_argument("--carriers", default=",".join(CARRIERS))
    ap.add_argument("--families", default=",".join(FAMILIES))
    a = ap.parse_args(argv)
    store = Store()
    if a.stage == "coarse":
        jobs = coarse_jobs()
        print(len(jobs), "coarse roots,", sum(1 for j in jobs if store.cache.get((round(j[0], 3), round(j[1], 3),
              round(j[2], 3), float(j[3])))), "cached", flush=True)
        # in blocks, so that a stopped run keeps what it solved
        for i in range(0, len(jobs), 40):
            store.solve(jobs[i:i + 40], a.workers)
            print(f"{min(i + 40, len(jobs))}/{len(jobs)}", time.strftime("%H:%M:%S"), flush=True)
        return
    if a.stage == "search":
        search(store, a.workers, tuple(a.carriers.split(",")), tuple(a.families.split(",")))
        return
    from px2_twin.sims.string_opt.buildable_report import picks_to_detail

    picks = [j for j in picks_to_detail() if j["name"] != "today"]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        rows = list(ex.map(_tol_job, tolerance_jobs(picks)))
    out = {}
    for p in picks:
        rr = [r for r in rows if r["name"] == p["name"]]
        out[p["name"]] = dict(pick=p, rows=rr, window=window(rr, cap_of(p["fam"])))
    TOL.write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v["window"])


if __name__ == "__main__":
    main()
