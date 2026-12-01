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


# ----------------------------------------------------------------------------- refine stages (rework, audit STR-02.1)
# Anchors next to the two boundaries of the anchor region, with no source grid: the strain line is root-found
# directly. Chosen from the anchor map (docs/strings/map_anchor.png): "." valid, "x" no cable tangent,
# "k" inside the cam keep-out.
def _strip_anchors() -> list[tuple[float, float]]:
    """The two valid 5 mm grid anchors nearest the no-tangent line, for y -25..40 (energy optimum, F4)."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.string_opt.sweep import ref_cable_length

    cad = load_snapshot()
    out = []
    for y in np.arange(-25.0, 40.1, 5.0):
        valid = []
        for x in np.arange(-110.0, -200.1, -5.0):  # from the cam rearward: first two with a tangent
            try:
                ref_cable_length((float(x), float(y)), cad)
            except ValueError:
                continue
            valid.append((float(x), float(y)))
            if len(valid) == 2:
                break
        out += valid
    return out


def _has_tangent(post) -> bool:
    from px2_twin.sims.string_opt.sweep import ref_cable_length

    try:
        ref_cable_length(post)
        return True
    except ValueError:
        return False


REFINE = {
    # energy optimum along the no-tangent line; cable near its reference, where the energy peaks (audit O1)
    "refine_energy": dict(anchors=_strip_anchors, dLs=[-2.5, 0.0, 2.5, 5.0]),
    # forward corner, where the best fill sits between the cam keep-out, 120 deg and the strain line (F1, F2)
    "refine_fill": dict(
        anchors=lambda: [(x, y) for x in (-120.0, -117.5, -115.0, -112.5) for y in (40.0, 42.5, 45.0, 47.5, 50.0, 55.0)],
        dLs=[-17.5, -15.0, -12.5, -10.0, -7.5, -5.0, 0.0]),
    # refine_fill put the best fill on its own forward, inward edge (B(-112.5, 40)), and the solved axle path
    # leaves more room there than the audit's estimate: 2.5 mm grid up to the no-tangent line
    "refine_corner": dict(
        # every 2.5 mm anchor of x -115..-102.5, y 35..50 that has a cable tangent and is not in refine_fill
        anchors=lambda: [(-115.0, 37.5), (-110.0, 42.5), (-110.0, 45.0), (-110.0, 47.5), (-110.0, 50.0),
                         (-107.5, 45.0), (-107.5, 47.5), (-107.5, 50.0), (-105.0, 47.5), (-105.0, 50.0),
                         (-102.5, 50.0)],
        dLs=[-17.5, -15.0, -12.5, -10.0, -7.5]),
}


def refine_job(args):
    """Secant search on the primary length for strain(t) = cap at one (anchor, cable). No source grid needed."""
    from px2_twin.sims.string_opt.sweep import solve_case

    dLs, post, cap, t = args
    rows, pts = [], []
    guess = 31.5 - 1.27 * dLs  # slope of the 1.0 % line seen in the first sweep
    for x in (guess, guess + 5.0, guess - 8.0, guess + 12.0):
        x = float(np.clip(x, -10.0, 75.0))
        r = solve_case(round(x, 3), dLs, post)
        rows.append(r)
        e = _strain_t(r, t)
        if e is not None:
            pts.append((x, e))
        if len(pts) == 2:
            break
    if len(pts) < 2:
        return rows
    (a, ea), (b, eb) = pts
    target = cap - ROOT_HALF_BAND
    for _ in range(5):
        if abs(eb - target) <= ROOT_HALF_BAND or abs(eb - ea) < 1e-9:
            break
        x = float(np.clip(b + (target - eb) * (b - a) / (eb - ea), -10.0, 75.0))
        if abs(x - b) < 1e-3:
            break
        r = solve_case(round(x, 3), dLs, post)
        rows.append(r)
        e = _strain_t(r, t)
        if e is None:
            break
        (a, ea), (b, eb) = (b, eb), (x, e)
    return rows


def run_refine(stage: str, out: Path, workers: int, cap: float = 1.0, t: float = 5.0):
    import csv
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from px2_twin.sims.string_opt.sweep import FIELDS

    g = REFINE[stage]
    jobs = [(float(d), a, cap, t) for a in g["anchors"]() for d in g["dLs"]]
    out_csv = out / f"{stage}.csv"
    if out_csv.exists():
        raise SystemExit(f"{out_csv} exists: move it away to rerun this stage")
    out.mkdir(parents=True, exist_ok=True)
    print(f"{stage}: {len(jobs)} root searches, {workers} workers", flush=True)
    with open(out_csv, "a", newline="", encoding="utf-8") as fh, ProcessPoolExecutor(max_workers=workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for k, f in enumerate(as_completed([ex.submit(refine_job, j) for j in jobs]), 1):
            for r in f.result():
                w.writerow(r)
            fh.flush()
            if k % 20 == 0:
                print(f"{k}/{len(jobs)}", flush=True)


def run_axle(out: Path, workers: int, eps_max: float = 1.3):
    """Re-solve the rows of the first sweep (and of refine_energy) that could matter (strain at t 5 <= eps_max),
    to record what those solves did not keep: the post-to-axle distance over the stroke and where the primary
    leaves the cam. The merge checks that peak, fill and strain reproduce to 1e-6."""
    from px2_twin.sims.string_opt.map_report import derive, load

    rows = load(out)
    todo = [(r["dLp_mm"], r["dLs_rel_mm"], (r["post_x"], r["post_y"])) for r in rows
            if r["status"] in ("ok", "cam_rotation") and r.get("pri_leave_brace_deg") is None
            and derive(r, 5.0)["eps"] <= eps_max]
    print(f"axle pass: {len(todo)} rows", flush=True)
    run_grid(todo, out / "axle.csv", workers)


def run_stage(stage: str, out: Path, workers: int):
    if stage == "hand":
        return run_hand(out, workers)
    if stage == "axle":
        return run_axle(out, workers)
    if stage in REFINE:
        return run_refine(stage, out, workers)
    if stage == "details":
        return run_details(Path("docs/strings/map_summary.json"), out / "details.json", workers)
    if stage.startswith("polish_"):  # polish_<cap>_<t>: put a point just inside the cap wherever one is missing
        _, cap, t = stage.split("_")
        return run_polish(out, out / f"{stage}.csv", float(cap), float(t), workers)
    if stage.startswith("contour_"):  # contour_<src>_<cap>_<t>, e.g. contour_coarse_1.0_5
        src, cap, t = stage[len("contour_"):].rsplit("_", 2)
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


ROOT_HALF_BAND = 0.0015  # % strain. A root search stops with the strain in [cap - 0.003, cap], never above it.


def contour_job(args):
    from px2_twin.sims.string_opt.sweep import solve_case

    dLs, post, (a, ea), (b, eb), cap, t = args
    rows = []
    target = cap - ROOT_HALF_BAND  # aim just inside the cap: the accepted band is [cap - 2*half, cap]
    for _ in range(4):
        if eb is None or ea is None or abs(eb - ea) < 1e-9:
            break
        x = a + (target - ea) * (b - a) / (eb - ea)
        x = float(np.clip(x, min(a, b) - 25.0, max(a, b) + 25.0))
        r = solve_case(round(x, 3), dLs, post)
        rows.append(r)
        e = _strain_t(r, t)
        if e is None:
            break
        if abs(e - target) <= ROOT_HALF_BAND:
            break
        # keep the bracket if there is one, else move the secant
        if (ea - target) * (e - target) < 0:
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
        if any(cap - 2.0 * ROOT_HALF_BAND <= e <= cap for _, e in pts):
            continue  # this (anchor, cable) already has a point on the valid side of the line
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


def run_polish(out: Path, out_csv: Path, cap: float, t: float, workers: int, near: float = 0.03):
    """Over all stages together: for every (anchor, cable) that has a solved point within `near` % of the cap
    but none in the accepted band [cap - 0.003, cap], run the root search again from its two nearest points.
    The first root searches accepted cap +/- 0.003, so some ended just above the cap and gave no valid point."""
    import csv
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from px2_twin.sims.string_opt.map_report import load
    from px2_twin.sims.string_opt.sweep import FIELDS

    rows = load(out)
    close = {(r["post_x"], r["post_y"], r["dLs_rel_mm"]) for r in rows
             if _strain_t(r, t) is not None and abs(_strain_t(r, t) - cap) <= near}
    jobs = [j for j in contour_cases(rows, cap, t) if (j[1][0], j[1][1], j[0]) in close]
    print(f"polish cap {cap} t {t}: {len(jobs)} root searches", flush=True)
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
    ("max energy, t5, 1.0 %, width <= 30", "t5_cap1.0_maxenergy"),
    ("max energy, own side (y >= 15), width <= 30", "t5_cap1.0_y15_maxenergy"),
    ("max energy, width <= 25 (CAD stack)", "t5_cap1.0_w25_maxenergy"),
    ("max energy, own side, width <= 25", "t5_cap1.0_y15_w25_maxenergy"),
    ("max energy, knob moved along x only (CAD y)", "t5_cap1.0_cady_maxenergy"),
    ("max fill, t5, 1.0 %", "t5_cap1.0"),
    ("strings only (CAD anchor), t5, 1.0 %", "t5_cap1.0_cadpost_maxenergy"),
    ("max energy, hand <= today, t5, 1.0 %", "t5_cap1.0_hand"),
    ("max energy, t6, 1.0 %", "t6_cap1.0_maxenergy"),
    ("max energy, t5, 1.2 % (what-if)", "t5_cap1.2_maxenergy"),
    ("max energy, t5, 0.77 % (STR-05 draft)", "t5_cap0.77_maxenergy"),
]
CONVERGENCE_PICKS = ("t5_cap1.0_maxenergy", "t5_cap1.0_y15_maxenergy", "t5_cap1.0")  # all solver steps x2, /2, /4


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
    kws = {}
    for label, key in DETAIL_PICKS:
        p = picks.get(key)
        if not p:
            continue
        kw = dict(dLp=p["dLp_mm"], dLs_rel=p["dLs_rel_mm"], post=tuple(p["post_B"]), width=p["width_mm_scaled25"],
                  thick=p["thickness_mm"])
        jobs.append((label, kw))
        kws[key] = (label, kw)
    main = kws["t5_cap1.0_maxenergy"][1]
    # convergence: every solver step (draw, RK4, cam polyline) doubled, halved and quartered together
    for key in CONVERGENCE_PICKS:
        if key in kws:
            label, kw = kws[key]
            for div, name in ((0.5, "all steps x2 (coarser)"), (2.0, "all steps /2"), (4.0, "all steps /4")):
                jobs.append((f"conv | {label} | {name}", dict(kw, steps_div=div)))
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
