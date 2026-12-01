"""STR-02 sweep stages (grids). Each stage appends to <out>/<stage>.csv and is resumable.

coarse: 4-D geometric grid over primary length, cable length, anchor x, anchor y.
fine:   denser grid around the feasible frontier found by coarse (defined in this file, from its result).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from px2_twin.sims.string_opt.sweep import POST0, run_grid

GRIDS = {
    "coarse": dict(
        dLp=[-10, 0, 10, 20, 30, 40, 50],
        dLs=[-20, -15, -10, -5, 0, 5, 10, 15, 20],
        post_x=[-240.0, -215.0, POST0[0], -165.0, -140.0, -115.0],
        post_y=[-15.0, 0.0, 10.0, POST0[1], 45.0, 60.0],
    ),
    # coarse found the best fill on the edge of its range (anchor y -15, primary +50) and next to the
    # cable-tangent boundary; fine extends the range there and halves the spacing.
    "fine": dict(
        dLp=[30, 45, 60, 75],
        dLs=[-20, -12.5, -5, 2.5, 10],
        post_x=[-200.0, -180.0, -165.0, -150.0, -140.0, -130.0, -120.0],
        post_y=[-40.0, -25.0, -15.0, -5.0, 5.0, 15.0, POST0[1], 37.5],
    ),
    # the best fill of coarse+fine sat at the forward edge, anchor x -115, y 45: extend forward and outward
    "edge": dict(
        dLp=[30, 40, 50, 60],
        dLs=[-20, -15, -10, -5, 0],
        post_x=[-115.0, -105.0, -95.0, -85.0],
        post_y=[37.5, 45.0, 52.5, 60.0, 75.0],
    ),
}


def cases_for(stage: str) -> list[tuple]:
    g = GRIDS[stage]
    return [(float(a), float(b), (float(x), float(y)))
            for x in g["post_x"] for y in g["post_y"] for a in g["dLp"] for b in g["dLs"]]


def run_stage(stage: str, out: Path, workers: int):
    if stage == "hand":
        return run_hand(out, workers)
    if stage == "details":
        return run_details(Path("docs/strings/map_summary.json"), out / "details.json", workers)
    if stage.startswith("contour"):  # contour_<src>_<cap>_<t>, e.g. contour_coarse_1.0_5
        _, src, cap, t = stage.split("_")
        return run_contour(out / f"{src}.csv", out / f"{stage}.csv", float(cap), float(t), workers)
    cases = cases_for(stage)
    print(f"{stage}: {len(cases)} cases, {workers} workers", flush=True)
    rows = run_grid(cases, out / f"{stage}.csv", workers)
    st = {}
    for r in rows:
        st[r["status"]] = st.get(r["status"], 0) + 1
    print(st)


# ----------------------------------------------------------------------------- contour stage
# For each (anchor, cable length) of a source grid, find the primary length at which the peak strain of a
# t-mm limb (bending + membrane bound, width sized to 517 N) equals the cap. Secant on dLp, bracketed by
# the source grid. Every solve is written as a row, so the map keeps all of them.

def _strain_t(r: dict, t: float) -> float | None:
    from px2_twin.sims.string_opt.map_report import derive

    if r.get("status") not in ("ok", "cam_rotation") or r.get("strain_pct") is None:
        return None
    return derive(r, t)["eps"]


def contour_job(args):
    from px2_twin.sims.string_opt.sweep import solve_case

    dLs, post, (a, ea), (b, eb), cap, t = args
    rows = []
    for _ in range(4):
        if eb is None or ea is None or abs(eb - ea) < 1e-9:
            break
        x = a + (cap - ea) * (b - a) / (eb - ea)
        x = float(np.clip(x, min(a, b) - 25.0, max(a, b) + 25.0))
        r = solve_case(round(x, 3), dLs, post)
        rows.append(r)
        e = _strain_t(r, t)
        if e is None:
            break
        if abs(e - cap) < 0.003:
            break
        # keep the bracket if there is one, else move the secant
        if (ea - cap) * (e - cap) < 0:
            b, eb = x, e
        else:
            a, ea = x, e
    return rows


def contour_cases(src_rows: list[dict], cap: float, t: float) -> list[tuple]:
    groups: dict = {}
    for r in src_rows:
        groups.setdefault((r["post_x"], r["post_y"], r["dLs_rel_mm"]), []).append(r)
    jobs = []
    for (px, py, dls), rr in groups.items():
        pts = sorted([(r["dLp_mm"], _strain_t(r, t)) for r in rr if _strain_t(r, t) is not None])
        if len(pts) < 2:
            continue
        pair = None
        for (x0, e0), (x1, e1) in zip(pts[:-1], pts[1:]):
            if (e0 - cap) * (e1 - cap) <= 0:
                pair = ((x0, e0), (x1, e1))
        if pair is None:  # extrapolate from the two points nearest the cap, within 25 mm
            pts.sort(key=lambda p: abs(p[1] - cap))
            pair = (pts[0], pts[1])
        jobs.append((float(dls), (float(px), float(py)), pair[0], pair[1], cap, t))
    return jobs


def run_contour(src: Path, out_csv: Path, cap: float, t: float, workers: int):
    import csv
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from px2_twin.sims.string_opt.sweep import FIELDS, read_rows

    jobs = contour_cases(read_rows(src), cap, t)
    print(f"contour cap {cap} t {t}: {len(jobs)} root searches", flush=True)
    new = not out_csv.exists()
    with open(out_csv, "a", newline="", encoding="utf-8") as fh, ProcessPoolExecutor(max_workers=workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        for k, f in enumerate(as_completed([ex.submit(contour_job, j) for j in jobs]), 1):
            for r in f.result():
                w.writerow(r)
            fh.flush()
            if k % 25 == 0:
                print(f"{k}/{len(jobs)}", flush=True)


# ----------------------------------------------------------------------------- detail stage
DETAIL_PICKS = [  # (label, pick key in map_summary.json); the first is the main pick (max energy at 517 N)
    ("max energy, t5, 1.0 %", "t5_cap1.0_maxenergy"),
    ("max fill, t5, 1.0 %", "t5_cap1.0"),
    ("max fill, anchor y >= 15, t5, 1.0 %", "t5_cap1.0_y15"),
    ("max fill, CAD anchor (strings only), t5, 1.0 %", "t5_cap1.0_cadpost"),
    ("max fill, hand <= today, t5, 1.0 %", "t5_cap1.0_any_hand"),
    ("max energy, t6, 1.0 %", "t6_cap1.0_maxenergy"),
    ("max energy, t5, 1.2 % (what-if)", "t5_cap1.2_maxenergy"),
]


def _detail_job(args):
    from px2_twin.sims.string_opt.sweep import detail_case

    label, kw = args
    try:
        return label, detail_case(**kw)
    except Exception as e:  # reported, not hidden
        return label, dict(error=str(e), inputs=kw)


def run_details(summary_json: Path, out_json: Path, workers: int):
    import json
    from concurrent.futures import ProcessPoolExecutor

    picks = json.loads(summary_json.read_text())["picks"]
    jobs = [("today's build", dict(dLp=20.0, dLs_rel=0.0, post=POST0, width=20.0, thick=5.0))]
    main = None
    for label, key in DETAIL_PICKS:
        p = picks.get(key)
        if not p:
            continue
        kw = dict(dLp=p["dLp_mm"], dLs_rel=p["dLs_rel_mm"], post=tuple(p["post_B"]), width=p["width_mm_scaled25"],
                  thick=p["thickness_mm"])
        jobs.append((label, kw))
        if main is None:
            main = kw
    # convergence (draw step halved twice) and direct E 30 / 40 on the main pick
    for st in (0.25, 0.125):
        jobs.append((f"main pick, draw step {st}", dict(main, draw_step_mm=st)))
    for e in (30.0, 40.0):
        jobs.append((f"main pick, E {e:.0f}", dict(main, E=e)))
    jobs.append(("main pick, rectangular rip", dict(main, section_mode="rectangular")))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = dict(ex.map(_detail_job, jobs))
    out_json.write_text(json.dumps(res, default=float))
    for k, v in res.items():
        m = v.get("metrics")
        print(k, v.get("error") or (round(m["peak_hook_N"], 2), round(m["stored_energy_J"], 3),
                                     round(m["fill_factor"], 5), round(m["peak_strain_pct"], 4),
                                     round(m["cam_rotation_deg"], 2), round(v["hand_max_N"], 1)))


# ----------------------------------------------------------------------------- hand pass
def run_hand(out: Path, workers: int, eps_max: float = 1.3):
    """Re-solve the valid rows that could matter (strain at t 5 <= eps_max) to add the lever hand force."""
    from px2_twin.sims.string_opt.map_report import derive, load

    rows = load(out)
    todo = [(r["dLp_mm"], r["dLs_rel_mm"], (r["post_x"], r["post_y"])) for r in rows
            if r["status"] == "ok" and r.get("hand_N") is None and derive(r, 5.0)["eps"] <= eps_max]
    print(f"hand pass: {len(todo)} rows", flush=True)
    run_grid(todo, out / "hand.csv", workers)
