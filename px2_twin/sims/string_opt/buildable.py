"""STR-13: the STR-02 map re-run inside the anchor envelope the CAD accepts (CAD-10, merged r4).

Frame B: mm, N, J, deg. Every solve is a full draw_force solution through `sweep.solve_case` on the mesh primary track
(STR-02 F1), with an absolute cable length (STR-02 F2). Nothing in draw_force, carriage_statics or the STR-02 map is
edited; this file only reads them.

Feasible set, read from data/cad_snapshots/2026-12-01_anchor_envelope.json (CAD-10 r4) - nothing typed in:
- carrier "slot":    the Tensioner knob slot as drawn (carriers.Tensioner_ear_+Y.as_drawn_post_centre_locus, a line).
- carrier "ear":     a new Tensioner ear (carriers.Tensioner_ear_+Y.needs_new_tensioner.post_centre_region).
- carrier "body":    a bracket on the body plates (carriers.Body_plates_+Y.post_centre_region_with_pose_margin).
- carrier "between": a bracket between the limbs (carriers.Between_limbs_+Y.post_centre_region_with_pose_margin).
Both cams take mirror-image anchors, so every region is the +Y region intersected with the mirror of the -Y one
(the -Y front-pin hardware stands 9.0 mm proud of its plate against 3.0 mm on +Y).
STR-02's own keep-out (post centre to cam axle >= sweep.keep_out_mm() at every solved state) is applied on top: the
stricter governs; `bound_by` in each result says which one bound.

Families (decided from the task and Gabriel's answers of 2026-12-01):
- P1_w30 / P1_w25: acceptance line 3. 517 N at the nut at E 35, strain <= 1.0 % (larger of bending and bending +
  membrane), width sized for 517 N, at most 30 / 25 mm.
- P2: Gabriel 2026-12-01. Strain <= 0.77 %, full-width strip (25 or 30 mm, factory edges), peak at the nut <= 600 N
  at E 35; if a full width exceeded 600 N the width is cut to the 600 N width (not reached in practice: reported).
The strain line is geometry only (membrane strain per unit strain is width-independent for the scaled section), so
P1_w30 and P1_w25 share their solves and P2 at 25 and 30 mm shares one geometry.

Reachability (SUP 11:10, CAD-11): the part has the R6 groove from 180 to 132.079 deg only (read from
2026-12-01_cam_grooves_hooks.json). A build whose primary leaves the cam past that angle at brace is flagged
`flat_at_brace`; it is kept in the data but never picked as reachable until STR-15 gives the CAD curve.

Usage (repo root, at most 4 workers on Winder):
    python -m px2_twin.sims.string_opt.buildable search --workers 4
    python -m px2_twin.sims.string_opt.buildable points --workers 4
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from shapely.affinity import scale as _scale
from shapely.geometry import LineString, Point, shape
from shapely.geometry import box as _box

from px2_twin.sims.string_opt.sweep import (
    CATCH_SEAT_X, FIELDS, PEAK_NOMINAL_N, PEAK_OVERLOAD_N, REF_E, REF_T, REF_W, I_single, abs_root_job,
    keep_out_mm, membrane_strain_pct, read_rows, width_for_peak,
)

ROOT = Path(__file__).resolve().parents[3]
ENVELOPE = ROOT / "data" / "cad_snapshots" / "2026-12-01_anchor_envelope.json"
GROOVES = ROOT / "data" / "cad_snapshots" / "2026-12-01_cam_grooves_hooks.json"
OUT = ROOT / "audit_out" / "str13"
T = 5.0  # limb thickness, stock
CAP_P1 = 1.0  # % acceptance line 3 (North Star default)
CAP_P2 = 0.77  # % Gabriel 2026-12-01
# Brace floor (audit STR-13.1 F2): lowest primary tension over the draw (at brace), E 35, at the build's own width.
# Only > 0 is the twin's rule; 5 N is the pick rule of this task so that a pick keeps tension over its string-length
# tolerance (see buildable_global.py, tolerance stage). evaluate(..., floor=0.0) gives the slack-edge figures.
FLOOR_N = 5.0
BAND = 0.003  # a root ends with the strain in [cap - 0.003, cap] (sweep.abs_root_job)
KEEP_OUT = keep_out_mm()
# x0, y0, x1, y1 of the latch-zone pocket taken out of the body region (see regions()); y 29.5 is the -Y front-pin
# reach mirrored (CAD-10 carriers.Body_plates_-Y: hardware 9.0 mm proud of the face y 12.5, + post R 8.0).
LATCH_POCKET_BOX = (-180.0, 0.0, -164.0, 29.5)


def envelope() -> dict:
    return json.loads(ENVELOPE.read_text(encoding="utf-8"))


def cad11_r6_end_deg() -> float:
    """End of the R6 primary groove on the part (CAD-11), deg about the R6 centre, cam frame."""
    g = json.loads(GROOVES.read_text(encoding="utf-8"))
    arcs = [e for e in g["cam"]["primary_track"]["path_from_open_end"] if e["kind"] == "arc" and e.get("R") == 6.0]
    return float(min(arcs[0]["a_start_deg"], arcs[0]["a_end_deg"]))


R6_END_CAD11 = cad11_r6_end_deg()


def post_numbers(env: dict | None = None) -> dict:
    """Flange radius, post-centre keep-out and pose margin, as CAD-10 gives them."""
    env = env or envelope()
    kn = env["z_band"]["cableknob"]
    m = re.search(r"keep-out R ([0-9.]+)", env["provenance"]["post_size"])
    return dict(flange_R=float(kn["flange_radius"]), post_keepout_R=float(m.group(1)),
                pose_margin=float(env["pose_margin"]["M_POSE"]), groove_z_slot=float(kn["groove_z"]),
                groove_z_new=float(env["z_band"]["free_band_for_cable"]["new_post_groove_height"]["recommended_groove_z"]))


def _mirror(g):
    return _scale(g, 1.0, -1.0, origin=(0.0, 0.0))


def regions(env: dict | None = None) -> dict:
    """Carrier -> shapely geometry of allowed post centres (+Y cam, symmetric pair)."""
    env = env or envelope()
    c = env["carriers"]
    slot = LineString(c["Tensioner_ear_+Y"]["as_drawn_post_centre_locus"]["coordinates"])
    slot_m = LineString(c["Tensioner_ear_-Y"]["as_drawn_post_centre_locus"]["coordinates"])
    ear = shape(c["Tensioner_ear_+Y"]["needs_new_tensioner"]["post_centre_region"])
    ear_m = shape(c["Tensioner_ear_-Y"]["needs_new_tensioner"]["post_centre_region"])
    out = dict(slot=slot, slot_minus_y_mirrored=_mirror(slot_m), ear=ear.union(_mirror(ear_m)).buffer(0))
    for k, name in (("body", "Body_plates"), ("between", "Between_limbs")):
        p = shape(c[f"{name}_+Y"]["post_centre_region_with_pose_margin"]).buffer(0)
        m = _mirror(shape(c[f"{name}_-Y"]["post_centre_region_with_pose_margin"]).buffer(0))
        out[k] = p.intersection(m)
        out[k + "_plus_y_only"] = p
    # Latch-zone pocket (SUP 2026-12-01 09:00, 14:15, 17:25): the strip the symmetric body region keeps beside the
    # nut and sear pivots, x -175.8 .. -164 at |y| 20.5 .. 29.5 (B(-174.0/-174.5, +-21.0)), is boxed in (0.90 mm to the
    # front-pin dowel at the rear stop, 0.28-0.32 mm to the ear under the flange, cannot be held from below) and waits
    # for TRIG-10. It is taken out of the searched set; B(-170.5, +-31.0) is CAD-10's point for that direction.
    out["body_latch_pocket"] = out["body"].intersection(_box(*LATCH_POCKET_BOX))
    out["body"] = out["body"].difference(_box(*LATCH_POCKET_BOX))
    # the new ear: the +Y and the mirrored -Y regions are side by side (0.1 mm asymmetry); a post must suit both
    out["ear"] = ear.intersection(_mirror(ear_m)) if ear.intersection(_mirror(ear_m)).area > 1.0 else ear
    return out


def in_region(reg, x: float, y: float, tol: float = 1e-6) -> bool:
    if isinstance(reg, LineString):
        return reg.distance(Point(x, y)) <= 0.01
    return reg.buffer(tol).contains(Point(x, y))


def edge_distance(reg, x: float, y: float) -> float:
    """Distance from the post centre to the edge of its region (0 on the edge)."""
    if isinstance(reg, LineString):
        return 0.0
    return float(reg.exterior.distance(Point(x, y))) if reg.geom_type == "Polygon" else float(
        reg.boundary.distance(Point(x, y)))


# ----------------------------------------------------------------------------- evaluation of a solved row

def k_section(width: float, E: float = REF_E, mode: str = "scaled_25mm") -> float:
    return (E / REF_E) * I_single(width, T, mode) / I_single(REF_W, REF_T, "scaled_25mm")


def strain_total(r: dict) -> float:
    """Larger of bending and bending + membrane (membrane is a positive upper bound, so it is the sum)."""
    eb = r["strain_pct"] * T / REF_T
    return eb + membrane_strain_pct(r, 25.0, T)


def basic(r: dict) -> str:
    """'' if the geometry is valid apart from width and strain; else why not."""
    if r.get("status") != "ok":
        return str(r.get("status"))
    if r.get("track") != "mesh":
        return "track"
    if r["post_axle_min_mm"] < KEEP_OUT:
        return "cam_keep_out_STR02"
    if r["brace_x"] > CATCH_SEAT_X:
        return "brace_forward_of_catch"
    return ""


def flat_at_brace(r: dict) -> bool:
    return bool(r.get("pri_leave_brace_deg") is not None and r["pri_leave_brace_deg"] < R6_END_CAD11)


def evaluate(r: dict, fam: str, floor: float = FLOOR_N) -> dict:
    """Energy and validity of a solved geometry for a family. E 35 unless stated. `floor`: brace tension floor, N."""
    why = basic(r)
    eps = strain_total(r) if r.get("strain_pct") is not None else None
    res = dict(why=why, eps=eps, flat=flat_at_brace(r) if not why else None)
    if why:
        res.update(ok=False, E_J=None)
        return res
    cap = CAP_P1 if fam.startswith("P1") else CAP_P2
    if eps > cap + 1e-9:
        res.update(ok=False, why="strain", E_J=None)
        return res
    if fam.startswith("P1"):
        wmax = 30.0 if fam == "P1_w30" else 25.0
        w = width_for_peak(r["peak_N"], T)
        res.update(width=w, peak_N=PEAK_NOMINAL_N, E_J=PEAK_NOMINAL_N * r["fill"] * r["stroke_mm"] / 1000.0)
        if w > wmax:
            res.update(ok=False, why="width")
            return res
    else:
        w = 30.0 if fam != "P2_w25" else 25.0
        pk = r["peak_N"] * k_section(w)
        if pk > PEAK_OVERLOAD_N:
            w = width_for_peak(r["peak_N"], T, peak_target=PEAK_OVERLOAD_N)
            pk = PEAK_OVERLOAD_N
        res.update(width=w, peak_N=pk, E_J=r["stored_J"] * k_section(w))
    res["minTp_N"] = float(r.get("min_Tp_N") or 0.0) * k_section(res["width"])
    if res["minTp_N"] < floor:
        res.update(ok=False, why="brace_floor")
        return res
    res["ok"] = True
    return res


# ----------------------------------------------------------------------------- root solves with a cache

def _key(x, y, ls, cap):
    return (round(float(x), 3), round(float(y), 3), round(float(ls), 3), float(cap))


class Store:
    """Every solve goes to solves.csv; the final row of each root search to roots.csv. Resumable."""

    def __init__(self, out: Path = OUT):
        self.out = out
        out.mkdir(parents=True, exist_ok=True)
        self.roots_csv, self.solves_csv = out / "roots.csv", out / "solves.csv"
        self.cache = {}
        if self.roots_csv.exists():
            for r in read_rows(self.roots_csv):
                self.cache[_key(r["post_x"], r["post_y"], r["Ls_abs_req_mm"], r["cap"])] = r

    def _append(self, path: Path, rows: list[dict], fields: list[str]):
        new = not path.exists()
        with open(path, "a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            if new:
                w.writeheader()
            for r in rows:
                w.writerow(r)

    def solve(self, jobs: list[tuple], workers: int) -> list[dict]:
        """jobs: (x, y, ls_abs, cap, dlp0). Returns the root row of each job (cached or new)."""
        todo, res = [], {}
        for j in jobs:
            k = _key(j[0], j[1], j[2], j[3])
            if k in self.cache:
                res[k] = self.cache[k]
            elif k not in [_key(*t[:4]) for t in todo]:
                todo.append(j)
        if todo:
            args = [((float(x), float(y)), float(ls), float(d0), float(cap), T, "mesh") for x, y, ls, cap, d0 in todo]
            with ProcessPoolExecutor(max_workers=workers) as ex:
                for j, rows in zip(todo, ex.map(abs_root_job, args)):
                    k = _key(j[0], j[1], j[2], j[3])
                    for r in rows:
                        r["cap"] = j[3]
                    self._append(self.solves_csv, rows, FIELDS + ["cap"])
                    best = _pick_root(rows, j[3])
                    best["cap"] = j[3]
                    best["Ls_abs_req_mm"] = float(j[2])
                    best["post_x"], best["post_y"] = float(j[0]), float(j[1])
                    self._append(self.roots_csv, [best], FIELDS + ["cap"])
                    self.cache[k] = {kk: _num(v) for kk, v in best.items()}
                    res[k] = self.cache[k]
        return [res[_key(*j[:4])] for j in jobs]


def _num(v):
    if isinstance(v, str):
        try:
            return float(v)
        except ValueError:
            return v
    return v


def _pick_root(rows: list[dict], cap: float) -> dict:
    """The solve of a root search that ended in the strain band; else the last ok one; else the last."""
    good = [r for r in rows if r.get("status") in ("ok", "cam_rotation") and r.get("strain_pct") is not None]
    inband = [r for r in good if cap - 2 * 0.0015 - 1e-9 <= strain_total(r) <= cap + 1e-9]
    if inband:
        return dict(inband[-1])
    if good:
        return dict(min(good, key=lambda r: abs(strain_total(r) - cap)))
    return dict(rows[-1])


# ----------------------------------------------------------------------------- pattern search inside a region

def dlp_guess(r: dict | None, cap: float) -> float:
    if r is None or r.get("dLp_mm") is None:
        return 40.0 if cap < 0.9 else 20.0
    return float(r["dLp_mm"])


def objective(e: dict, r: dict) -> float:
    """Search objective: the energy of a reachable valid build; a flagged (flat at brace) but otherwise valid build
    scores below every reachable one and climbs toward the groove (larger brace angle); an invalid one scores -1e3."""
    if e["ok"] and not e["flat"]:
        return float(e["E_J"])
    if e["ok"] and e["flat"]:
        return -100.0 + 0.1 * float(r["pri_leave_brace_deg"])
    if e.get("why") == "brace_floor":  # valid but under the brace floor: climbs toward tension
        return -500.0 + float(e["minTp_N"])
    return -1.0e3


def pattern_search(store: Store, reg, fam: str, seed: tuple, workers: int, steps=((5.0, 4.0), (2.5, 2.0),
                   (1.25, 1.0), (0.625, 0.5)), log=print, max_iter: int = 40) -> dict:
    """Compass search in (x, y, Ls) on the strain line of the family, inside the region. On a slot (a line) the
    anchor moves along the line. Returns the best point and the search history."""
    cap = CAP_P1 if fam.startswith("P1") else CAP_P2
    x, y, ls, d0 = seed
    line = isinstance(reg, LineString)
    if line:
        s0 = reg.project(Point(x, y))
    cur = store.solve([(x, y, ls, cap, d0)], workers)[0]
    ev = evaluate(cur, fam)
    best = dict(x=x, y=y, ls=ls, row=cur, ev=ev, E=objective(ev, cur))
    hist = [dict(step=None, x=x, y=y, ls=ls, E=best["E"])]
    for da, dl in steps:
        it = 0
        while it < max_iter:
            it += 1
            cands = []
            if line:
                for ds in (-da, da):
                    s = min(max(reg.project(Point(best["x"], best["y"])) + ds, 0.0), reg.length)
                    p = reg.interpolate(s)
                    cands.append((round(p.x, 3), round(p.y, 3), best["ls"]))
            else:
                for dx, dy in ((da, 0), (-da, 0), (0, da), (0, -da)):
                    cands.append((best["x"] + dx, best["y"] + dy, best["ls"]))
            cands += [(best["x"], best["y"], best["ls"] + dl), (best["x"], best["y"], best["ls"] - dl)]
            cands = [c for c in cands if in_region(reg, c[0], c[1]) and (c[0], c[1], c[2]) != (best["x"], best["y"], best["ls"])]
            if not cands:
                break
            rows = store.solve([(cx, cy, cl, cap, dlp_guess(best["row"], cap)) for cx, cy, cl in cands], workers)
            imp = None
            for (cx, cy, cl), r in zip(cands, rows):
                e = evaluate(r, fam)
                val = objective(e, r)
                if val > best["E"] + 1e-4 and (imp is None or val > imp[0]):
                    imp = (val, cx, cy, cl, r, e)
            if imp is None:
                break
            best.update(E=imp[0], x=imp[1], y=imp[2], ls=imp[3], row=imp[4], ev=imp[5])
            hist.append(dict(step=da, x=best["x"], y=best["y"], ls=best["ls"], E=best["E"]))
            log(f"  {fam} step {da}: {best['E']:.4f} J at ({best['x']:.2f}, {best['y']:.2f}) Ls {best['ls']:.2f}")
    return dict(best=best, history=hist)


# ----------------------------------------------------------------------------- seeds from the STR-02 map

def seeds_from_map(reg, fam: str, n: int = 1) -> list[tuple]:
    """Best reachable STR-02 map rows (docs/strings/map_sweep.csv) inside reg. A row is usable if it was solved on the
    mesh track, or on the twin's track with brace and full draw inside the R6 groove (same curve: map_report.track_ok);
    its solved cable length Ls_mm is the absolute length used here. For P2 the rows already on the 0.77 % side are
    ranked by P2 energy; if none, the best P1 row is used with 22 mm more primary (about the 0.23 % strain step)."""
    from px2_twin.sims.string_opt.map_report import track_ok

    rows = read_rows(ROOT / "docs" / "strings" / "map_sweep.csv")
    cand = []
    for r in rows:
        if r.get("status") != "ok" or not track_ok(r) or r.get("Ls_mm") is None or r.get("post_axle_min_mm") is None:
            continue
        if not in_region(reg, r["post_x"], r["post_y"]) or flat_at_brace(r):
            continue
        r = dict(r, track="mesh")  # same curve on both tracks for these rows (track_ok)
        if basic(r):
            continue
        e = evaluate(r, fam if fam != "P2" else "P2")
        if e["ok"]:
            cand.append((1, e["E_J"], r, 0.0))
        elif fam == "P2" and e["why"] == "strain":
            e1 = evaluate(r, "P1_w30")
            if e1["ok"]:
                cand.append((0, e1["E_J"], r, 22.0))
    cand.sort(key=lambda t: (-t[0], -t[1]))
    return [(r["post_x"], r["post_y"], r["Ls_mm"], r["dLp_mm"] + dd) for _, _, r, dd in cand[:n]]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["search", "points", "refine"])
    ap.add_argument("--workers", type=int, required=True)
    ap.add_argument("--carriers", default="body,between,ear,slot")
    ap.add_argument("--families", default="P1_w30,P1_w25,P2")
    ap.add_argument("--keys", default="")
    a = ap.parse_args(argv)
    store = Store()
    if a.stage == "points":
        from px2_twin.sims.string_opt.buildable_points import run_points

        run_points(store, a.workers, families=tuple(a.families.split(",")))
        return
    reg = regions()
    res_path = OUT / "search_results.json"
    results = json.loads(res_path.read_text()) if res_path.exists() else {}
    if a.stage == "refine":
        # continue a finished search at finer steps until the last level moves the best by < 0.1 J (acceptance 3)
        for key in a.keys.split(","):
            car, fam = key.split("|")
            v = results[key]
            steps = [(0.3125, 0.25), (0.15625, 0.125), (0.078125, 0.0625)]
            for da, dl in steps:
                e0 = v["E"]
                sr = pattern_search(store, reg[car], fam, (v["x"], v["y"], v["ls"], v["dLp"]), a.workers,
                                    steps=((da, dl),), log=lambda s: print(s, flush=True))
                b = sr["best"]
                v.update(x=b["x"], y=b["y"], ls=b["ls"], E=b["E"], dLp=b["row"].get("dLp_mm"))
                v["history"] += [dict(h, step=da) for h in sr["history"][1:]]
                results[key] = v
                res_path.write_text(json.dumps(results, indent=1))
                print(key, "level", da, "best", b["E"], "moved", b["E"] - e0, flush=True)
                if b["E"] - e0 < 0.1:
                    break
        return
    for car in a.carriers.split(","):
        for fam in a.families.split(","):
            key = f"{car}|{fam}"
            seeds = seeds_from_map(reg[car], fam)
            if car in ("slot", "ear"):
                p = reg["slot"].coords[0]
                rows = [r for r in read_rows(ROOT / "docs" / "strings" / "map_sweep.csv") if r.get("track") == "mesh"
                        and r.get("Ls_abs_req_mm") is not None and abs(r["post_x"] - p[0]) < 0.1 and abs(r["post_y"] - p[1]) < 0.1]
                ls0 = rows[0]["Ls_abs_req_mm"] if rows else 165.0
                seeds = seeds or [(p[0], p[1], ls0, 40.0 if fam.startswith("P2") else 20.0)]
            if not seeds:
                print(key, "no seed")
                continue
            t0 = time.perf_counter()
            print(key, "seed", seeds[0], flush=True)
            steps = ((1.0, 4.0), (0.5, 2.0), (0.25, 1.0), (0.125, 0.5)) if car in ("slot", "ear") else (
                (5.0, 4.0), (2.5, 2.0), (1.25, 1.0), (0.625, 0.5))
            sr = pattern_search(store, reg[car], fam, seeds[0], a.workers, steps=steps,
                                log=lambda s: print(s, flush=True))
            b = sr["best"]
            results[key] = dict(x=b["x"], y=b["y"], ls=b["ls"], E=b["E"], dLp=b["row"].get("dLp_mm"),
                                history=sr["history"], seed=list(seeds[0]), minutes=(time.perf_counter() - t0) / 60)
            res_path.write_text(json.dumps(results, indent=1))
            print(key, "best", results[key]["E"], b["x"], b["y"], b["ls"], f"{results[key]['minutes']:.1f} min", flush=True)


if __name__ == "__main__":
    main()
