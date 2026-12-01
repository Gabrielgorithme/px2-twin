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


# ----------------------------------------------------------------------------- second rework (audit STR-02.2)
# Absolute cable lengths, primary track from the CAD mesh. No reference at the CAD Load pose is needed, so the
# anchors the first two issues called "no tangent" are solved like any other (F2). The window of cable lengths is
# placed from the straight distance between the anchor and CABLE_WINDOW_Q, a fixed point near the cam axle at full
# draw: on the valid points of the earlier sweeps the best cable length is that distance plus 25 to 43 mm. The
# window only decides where to look; the lengths in the CSV are absolute.
CABLE_WINDOW_Q = (-65.5, 69.0)
CABLE_WINDOW_OFFSETS = (22.5, 27.5, 32.5, 37.5, 42.5)
NO_REFERENCE_ANCHORS = [
    (-180.0, -40.0), (-165.0, -40.0), (-165.0, -25.0), (-150.0, -40.0), (-150.0, -25.0), (-150.0, -15.0),
    (-150.0, -5.0), (-140.0, -40.0), (-140.0, -25.0), (-140.0, -15.0), (-140.0, -5.0), (-140.0, 0.0), (-140.0, 5.0),
    (-140.0, 10.0), (-130.0, -40.0), (-130.0, -25.0), (-130.0, -15.0), (-130.0, -5.0), (-130.0, 5.0), (-130.0, 15.0),
    (-120.0, -40.0), (-120.0, -25.0), (-120.0, -15.0), (-120.0, -5.0), (-120.0, 5.0), (-120.0, 15.0),
    (-120.0, 27.677), (-115.0, -15.0), (-115.0, 0.0), (-115.0, 10.0), (-115.0, 27.677), (-105.0, 37.5),
    (-105.0, 45.0), (-95.0, 37.5), (-95.0, 45.0), (-95.0, 52.5), (-85.0, 37.5), (-85.0, 45.0), (-85.0, 52.5),
    (-85.0, 60.0)]  # the 40 anchors with status no_tangent in the first two issues (test_sweep checks the list)
# Own side of the body with the CAD knob: post centre y >= 21.5 (plate face 12.5 + knob with cable 9.0, F3).
# CAD-10 r2 (unaudited) asks y >= 23.5 along the front slot. Both lines, next to the energy ridge.
OWN_SIDE_LINE_ANCHORS = ([(float(x), 21.5) for x in range(-145, -110, 5)]
                         + [(float(x), 23.5) for x in range(-140, -115, 5)])


def _window_jobs(anchors, offsets=CABLE_WINDOW_OFFSETS, cap=1.0, t=5.0, track="mesh"):
    import math

    jobs = []
    for a in anchors:
        d = math.hypot(a[0] - CABLE_WINDOW_Q[0], a[1] - CABLE_WINDOW_Q[1])
        # an anchor closer to the axle than the keep-out cannot be valid: two lengths, to show it
        offs = offsets if d >= 42.6 else offsets[1::2]
        for o in offs:
            jobs.append((a, round(d + o, 2), 33.0 if a[0] < -110.0 else 50.0, cap, t, track))
    return jobs


def _done_pairs(csv_path: Path) -> set:
    from px2_twin.sims.string_opt.sweep import read_rows

    if not csv_path.exists():
        return set()
    return {(r["post_x"], r["post_y"], r["Ls_abs_req_mm"]) for r in read_rows(csv_path)}


def run_abs(stage: str, out: Path, workers: int):
    from px2_twin.sims.string_opt.sweep import run_root_jobs

    jobs = ABS_STAGES[stage]()
    done = _done_pairs(out / f"{stage}.csv")
    jobs = [j for j in jobs if (j[0][0], j[0][1], j[1]) not in done]
    print(f"{stage}: {len(jobs)} root searches, {workers} workers", flush=True)
    run_root_jobs(jobs, out / f"{stage}.csv", workers)


def mesh_resolve_jobs(out: Path, cap: float, t: float, only_otherwise_valid: bool) -> list[tuple]:
    """Every (anchor, cable length) that has a twin-track point on the strain line whose brace or full-draw pose
    leaves the cam past the R6 groove: the same point is solved on the mesh track and the strain line found again."""
    from px2_twin.sims.string_opt.map_report import WMAX, derive, load
    from px2_twin.sims.string_opt.sweep import PRI_R6_MESH_END_DEG as G

    best = {}
    for r in load(out):
        if r.get("track") not in (None, "twin") or r["status"] not in ("ok", "cam_rotation"):
            continue
        b, f = r.get("pri_leave_brace_deg"), r.get("pri_leave_full_deg")
        if b is None or (b >= G and f >= G):
            continue
        d = derive(r, t)
        if not (cap - 0.01 <= d["eps"] <= cap):
            continue
        if only_otherwise_valid and not (r["status"] == "ok" and r["cam_clear_mm"] >= 0.0 and d["width"] <= WMAX):
            continue
        k = (r["post_x"], r["post_y"], round(r["Ls_mm"], 2))
        if k not in best or d["eps"] > best[k][1]:
            best[k] = (r, d["eps"])
    return [((k[0], k[1]), k[2], r["dLp_mm"], cap, t, "mesh") for k, (r, _) in sorted(best.items())]


# The energy ridge runs along the cable's line of action (audit STR-02.2 O3): anchors further out on that line,
# beyond the searched y -40, to show the ridge is flat there and the edge of the range hides nothing.
RIDGE_EXTENSION_ANCHORS = [(-195.0, -60.0), (-210.0, -80.0)]


def refine_jobs(out: Path, cap: float = 1.0, t: float = 5.0, n_top: int = 8, step: float = 2.5) -> list[tuple]:
    """Cable length refined around the best valid point of the leading anchors: for the top anchors by energy
    and by fill, on the own side and over all anchors, at <= 30 and <= 25 mm, add cable lengths +/- step and
    +/- 2 step around the best one. Solved on the mesh track (the same curve as the twin's inside the groove)."""
    from px2_twin.sims.string_opt.map_report import ANCHOR_SETS, STACK_WIDTH_MM, WMAX, derive, feasible, load

    rows = load(out)
    have = {(r["post_x"], r["post_y"], round(r["Ls_mm"], 1)) for r in rows if r.get("Ls_mm") is not None}
    jobs = {}
    for aset in ("any", "own"):
        for wmax in (WMAX, STACK_WIDTH_MM):
            v = [r for r in rows if feasible(r, t, cap, wmax) and ANCHOR_SETS[aset](r)]
            for key in (lambda r: derive(r, t)["stored517"], lambda r: r["fill"]):
                best = {}
                for r in v:
                    k = (r["post_x"], r["post_y"])
                    if k not in best or key(r) > key(best[k]):
                        best[k] = r
                for k, r in sorted(best.items(), key=lambda kv: -key(kv[1]))[:n_top]:
                    for d in (-2 * step, -step, step, 2 * step):
                        ls = round(r["Ls_mm"] + d, 2)
                        if not any((k[0], k[1], round(ls + e, 1)) in have for e in (-0.5, -0.3, -0.1, 0.0, 0.1, 0.3, 0.5)):
                            jobs[(k, ls)] = (k, ls, r["dLp_mm"] - 1.27 * d, cap, t, "mesh")
    return list(jobs.values())


def gap_jobs(out: Path, cap: float = 1.0, t: float = 5.0, min_gap: float = 3.0) -> list[tuple]:
    """For the 40 anchors that still have no valid point: along the strain line, wherever two neighbouring cable
    lengths fail for different reasons (say width on one side, catch on the other), a valid point may sit between
    them. Solve the middle cable length. One round takes the cable resolution there from 5 to 2.5 mm."""
    from px2_twin.sims.string_opt.map_report import derive, feasible, load, reject

    rows = load(out)
    jobs = []
    for a in NO_REFERENCE_ANCHORS:
        rr = [r for r in rows if (r["post_x"], r["post_y"]) == a and r["track"] == "mesh"
              and r["status"] in ("ok", "cam_rotation") and r.get("strain_pct") is not None]
        if any(feasible(r, t, cap) for r in rr):
            continue
        band = sorted([r for r in rr if cap - 0.0031 <= derive(r, t)["eps"] <= cap], key=lambda r: r["Ls_mm"])
        for u, v in zip(band[:-1], band[1:]):
            if v["Ls_mm"] - u["Ls_mm"] >= min_gap and reject(u, t, cap) != reject(v, t, cap):
                jobs.append((a, round(0.5 * (u["Ls_mm"] + v["Ls_mm"]), 2), 0.5 * (u["dLp_mm"] + v["dLp_mm"]), cap, t, "mesh"))
    return jobs


ABS_STAGES = {
    "abs_notan": lambda: _window_jobs(NO_REFERENCE_ANCHORS),
    "abs_own": lambda: _window_jobs(OWN_SIDE_LINE_ANCHORS),
    # the same 40 anchors, cable window widened on both sides (shorter and longer cables)
    "abs_notan_wide": lambda: _window_jobs(NO_REFERENCE_ANCHORS, offsets=(12.5, 17.5, 47.5, 52.5)),
    "abs_ridge": lambda: _window_jobs(RIDGE_EXTENSION_ANCHORS, offsets=(37.5, 40.0, 42.5, 45.0, 47.5)),
}


def run_stage(stage: str, out: Path, workers: int):
    if stage in ABS_STAGES:
        return run_abs(stage, out, workers)
    if stage.startswith("abs_gap"):  # abs_gap1, ...: each round reads the data so far
        from px2_twin.sims.string_opt.sweep import run_root_jobs

        if (out / f"{stage}.csv").exists():
            raise SystemExit(f"{stage}.csv exists: a new round takes a new number")
        jobs = gap_jobs(out)
        print(f"{stage}: {len(jobs)} root searches, {workers} workers", flush=True)
        return run_root_jobs(jobs, out / f"{stage}.csv", workers)
    if stage.startswith("abs_refine"):  # abs_refine1, abs_refine2, ...: each round reads the data so far
        from px2_twin.sims.string_opt.sweep import run_root_jobs

        if (out / f"{stage}.csv").exists():
            raise SystemExit(f"{stage}.csv exists: a new round takes a new number")
        jobs = refine_jobs(out)
        print(f"{stage}: {len(jobs)} root searches, {workers} workers", flush=True)
        return run_root_jobs(jobs, out / f"{stage}.csv", workers)
    if stage.startswith("mesh_resolve_"):  # mesh_resolve_<cap>_<t>[_valid]
        from px2_twin.sims.string_opt.sweep import run_root_jobs

        parts = stage.split("_")
        jobs = mesh_resolve_jobs(out, float(parts[2]), float(parts[3]), len(parts) > 4)
        done = _done_pairs(out / f"{stage}.csv")
        jobs = [j for j in jobs if (j[0][0], j[0][1], j[1]) not in done]
        print(f"{stage}: {len(jobs)} root searches, {workers} workers", flush=True)
        return run_root_jobs(jobs, out / f"{stage}.csv", workers)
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
DETAIL_PICKS = [  # (label, pick key in map_summary.json)
    ("max energy, own side, <= 30", "t5_cap1.0_own_maxenergy"),
    ("max energy, own side y >= 23.5, <= 30", "t5_cap1.0_own235_maxenergy"),
    ("max energy, knob moved along x only (CAD y)", "t5_cap1.0_cady_maxenergy"),
    ("max energy, own side, primary not on the flat", "t5_cap1.0_own_pri_maxenergy"),
    ("max energy, own side, <= 25 (CAD stack)", "t5_cap1.0_own_w25_maxenergy"),
    ("max energy, own side, not on the flat, <= 25", "t5_cap1.0_own_pri_w25_maxenergy"),
    ("max fill, own side", "t5_cap1.0_own"),
    ("max fill, own side, primary not on the flat", "t5_cap1.0_own_pri"),
    ("max energy, any anchor (through the body)", "t5_cap1.0_maxenergy"),
    ("max fill, any anchor", "t5_cap1.0"),
    ("strings only (CAD anchor)", "t5_cap1.0_cadpost_maxenergy"),
    ("max energy, own side, hand <= today", "t5_cap1.0_own_hand"),
    ("max energy, t6, own side", "t6_cap1.0_own_maxenergy"),
    ("max energy, 1.2 % (what-if), own side", "t5_cap1.2_own_maxenergy"),
    ("max energy, 0.77 % (STR-05 draft), own side", "t5_cap0.77_own_maxenergy"),
]
# all solver steps x2, /2, /4; and, for picks solved on the mesh track, the flat's regularisation radius
CONVERGENCE_PICKS = ("t5_cap1.0_own_maxenergy", "t5_cap1.0_own", "t5_cap1.0_maxenergy", "t5_cap1.0")
FLAT_RADII = (200.0, 800.0, 1600.0, 3200.0, 6400.0)  # nominal 400 (mesh_track.FLAT_RADIUS_MM)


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
    today = dict(dLp=20.0, dLs_rel=0.0, post=POST0, width=20.0, thick=5.0)
    jobs = [("today's build", today), ("today's build, mesh track", dict(today, track="mesh"))]
    kws = {}
    for label, key in DETAIL_PICKS:
        p = picks.get(key)
        if not p:
            continue
        # absolute cable length and the track the pick was solved on
        kw = dict(dLp=p["dLp_mm"], dLs_rel=None, post=tuple(p["post_B"]), width=p["width_mm_scaled25"],
                  thick=p["thickness_mm"], ls_abs=p["Ls_mm"], track=p["track"])
        jobs.append((label, kw))
        kws[key] = (label, kw)
    main = kws[CONVERGENCE_PICKS[0]][1]
    seen = set()
    for key in CONVERGENCE_PICKS:
        if key not in kws or json.dumps(kws[key][1], sort_keys=True) in seen:
            continue
        seen.add(json.dumps(kws[key][1], sort_keys=True))
        label, kw = kws[key]
        for div, name in ((0.5, "all steps x2 (coarser)"), (2.0, "all steps /2"), (4.0, "all steps /4")):
            jobs.append((f"conv | {label} | {name}", dict(kw, steps_div=div)))
        if kw["track"] == "mesh":
            for fr in FLAT_RADII:
                jobs.append((f"flat | {label} | flat radius {fr:.0f}", dict(kw, flat_radius=fr)))
            jobs.append((f"twin | {label} | twin track (arc the cam does not have)", dict(kw, track="twin")))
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
