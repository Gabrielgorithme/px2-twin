"""TRIG-NUT follow-up: latch re-check of the final one-piece steel nut (tn_geom.SteelNutT) in the 2D latch twin.

The twin's nut profile (docs/trigger_fix/trigfix_spec.json) is replaced by the SteelNutT outline (frame B, relative to
the nut pivot, simplified 0.002 like the spec); sear, trigger, pivots and parameters unchanged. Nothing in px2_twin is
edited. Three re-runs:
  closing : TRIG-CHK2's closing (docs/trigger_chk2/chk2v2_closing.py run()) on both midarm eyes (eye40 CAD R4.0,
            eye475 R4.75 / Ø5.1), 517 / 600 N, mu 0.05 / 0.15 / 0.30, mu_st 0.005; plus its geometric least
            nut-midarm gap over every closing pose, on the new outline
  latch   : TRIG-CHK1's nominal latch rows (docs/trigger_chk1/chk1_fix.py nominal: 517 / 600 N x mu 0.05 / 0.15 /
            0.30 x mu_st 0.001 / 0.005, eye40) through TRIG-FIX's rule set (trigfix.rules: capture, release, R1, R3,
            R4, R6, R7, R8, R9a at 0 / 1.3 / 2.0 / 5.6 mrad, R12)
  clear   : in every frame of every run above (approach, rear stop, pull-away, trigger pull, fire), each step cut in
            10 sub-steps (linear in the nut and sear angles), the least distance from the sear outline (body,
            nose dowel and lock-pin lobe: the spec's sear profile and its sear_vs_nut rings) to (a) the steel added by
            the new outline, (b) the new nut outline in the riser/scallop zone, (c) today's outline in the same zone.
            The sear is what the nut meets in the twin (the spec's sear_vs_nut rings: centre plate with the Ø1.5 lock
            pin, and the Ø3 nose dowel; the cheeks |y| 3.5-5.25 lie outside the nut band |y| <= 3.33).
The twin resolves the sear-nut pair as a contact (no interference flag), so (a) > 0 in every pose is the clearance
proof; identical latch rows (angles, N_ns) confirm that the sear never met the added steel.

    python docs/trigger_nut/tn_latch.py run        -> audit_out/trigger_nut/*.jsonl  (24 runs, 4 workers)
    python docs/trigger_nut/tn_latch.py tables     -> docs/trigger_nut/tn_latch.json
Loads, angles simulated (2D twin); outlines: design values; nothing measured.
"""
import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_fix", ROOT / "docs" / "trigger_chk1",
          ROOT / "docs" / "trigger_chk2", ROOT / "docs" / "trigger_mfg", HERE):
    sys.path.insert(0, str(q))

RAW = ROOT / "audit_out" / "trigger_nut"
SPEC_OUT = RAW / "tn_steel_spec.json"
OUT = HERE / "tn_latch.json"
ZONE_LOC = (-3.6, -2.2, -1.8, 0.3)             # riser fillet / riser line / old scallop / blend zone, local (s0, z0, s1, z1)
NSUB = 10


def steel_spec():
    """TRIG-FIX spec with the nut profile replaced by the SteelNutT outline."""
    from shapely.geometry import Polygon
    import nut_geom as NG
    import tn_geom as TG
    spec = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_spec.json").read_text(encoding="utf-8"))
    piv = np.asarray(spec["pivots_B"]["nut"], float)
    geo = TG.SteelNutT()
    pB = Polygon([tuple(NG.to_B(*p) - piv) for p in geo.outline.exterior.coords]).buffer(0).simplify(0.002)
    old = Polygon(spec["profiles_rel_B"]["nut"]).buffer(0)
    if pB.exterior.is_ccw != Polygon(spec["profiles_rel_B"]["nut"]).exterior.is_ccw:
        pB = Polygon(list(pB.exterior.coords)[::-1])
    spec = copy.deepcopy(spec)
    spec["profiles_rel_B"]["nut"] = [[round(x, 5), round(z, 5)] for x, z in pB.exterior.coords[:-1]]
    spec["note"] = "TRIG-NUT: TRIG-FIX spec, nut = one-piece steel nut tn_geom.SteelNutT (C-open + blend), no insert"
    spec["trig_nut"] = {"added_area_mm2": round(pB.difference(old).area, 5), "removed_area_mm2": round(old.difference(pB).area, 5)}
    return spec


def ensure_spec():
    RAW.mkdir(parents=True, exist_ok=True)
    if not SPEC_OUT.exists():
        SPEC_OUT.write_text(json.dumps(steel_spec()) + "\n", encoding="utf-8", newline="\n")
    return SPEC_OUT


# ---------------------------------------------------------------- clearance in every pose
def _geom(spec):
    from shapely.geometry import Polygon
    base = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_spec.json").read_text(encoding="utf-8"))
    prof = spec["profiles_rel_B"]
    sear = list(prof.get("sear_vs_nut") or [prof["sear"]])
    new = Polygon(prof["nut"]).buffer(0)
    old = Polygon(base["profiles_rel_B"]["nut"]).buffer(0)
    piv = np.asarray(spec["pivots_B"]["nut"], float)
    import nut_geom as NG
    s0, z0, s1, z1 = ZONE_LOC
    zone = Polygon([tuple(NG.to_B(s, z) - piv) for s, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))])
    # the steel added by design: new minus old without the simplification slivers (< 0.006 thick) of the 0.002 spec
    # export, split into the riser/blend patch and the tip fillet patch
    added = new.difference(old).buffer(-0.003).buffer(0.003)
    parts = list(getattr(added, "geoms", [added]))
    tip = Polygon([tuple(NG.to_B(s, z) - piv) for s, z in ((0.9, 0.3), (1.6, 0.3), (1.6, 1.2), (0.9, 1.2))])
    a_tip = [q for q in parts if q.intersects(tip)]
    a_rb = [q for q in parts if q.intersects(zone)]
    from shapely.ops import unary_union
    return {"nut_piv": tuple(piv), "sear_piv": tuple(spec["pivots_B"]["sear"]), "sear": sear,
            "added_riser_blend": unary_union(a_rb), "added_tip_fillet": unary_union(a_tip),
            "added_area_mm2": {"riser_blend": round(sum(q.area for q in a_rb), 4), "tip": round(sum(q.area for q in a_tip), 5),
                               "other (should be 0)": round(sum(q.area for q in parts if q not in a_rb and q not in a_tip), 6)},
            "new_zone": new.boundary.intersection(zone), "old_zone": old.boundary.intersection(zone),
            "new_tip": new.boundary.intersection(tip), "old_tip": old.boundary.intersection(tip)}


def _place(piv, geom, deg):
    from shapely import affinity
    return affinity.translate(affinity.rotate(geom, -deg, origin=(0, 0), use_radians=False), piv[0], piv[1])


def clearance(frames, spec):
    """Least distance sear -> added steel / new zone / old zone over the frames (sub-stepped)."""
    from shapely.geometry import Polygon, MultiPolygon
    g = _geom(spec)
    searP = MultiPolygon([Polygon(r).buffer(0) for r in g["sear"]]).buffer(0)
    KEYS = ("added_riser_blend", "added_tip_fillet", "new_zone", "old_zone", "new_tip", "old_tip")
    best = {k: [1e9, None] for k in KEYS}
    fr = [f for f in frames if f.get("sear_deg") is not None and f.get("nut_deg") is not None]
    for f0, f1 in zip(fr, fr[1:] + fr[-1:]):
        for k in range(NSUB if f1 is not f0 else 1):
            a = k / NSUB
            nd = (1 - a) * f0["nut_deg"] + a * f1["nut_deg"]
            sd = (1 - a) * f0["sear_deg"] + a * f1["sear_deg"]
            sB = _place(g["sear_piv"], searP, sd)
            for key in best:
                d = sB.distance(_place(g["nut_piv"], g[key], nd))
                if d < best[key][0]:
                    best[key] = [d, {"phase": f0["phase"], "t_mm": f0["t_mm"], "nut_deg": round(nd, 3),
                                     "sear_deg": round(sd, 3), "trigger_deg": f0.get("trigger_deg")}]
    return {k: {"least_mm": round(v[0], 4), "at": v[1]} for k, v in best.items()}


def _slim(frames):
    return [{k: f.get(k) for k in ("phase", "t_mm", "nut_deg", "sear_deg", "trigger_deg", "N_ns_N")} for f in frames]


# ---------------------------------------------------------------- runs
def _closing_job(job):
    variant, F, mu = job
    import trigchk2_closing as K
    import nut_pivot_cases as C
    spec = json.loads(Path(ensure_spec()).read_text())
    K.VARIANT["v"] = variant
    d = C.design_for(f"tnc_{variant}", mu, spec=spec, nut_pivot=tuple(spec["pivots_B"]["nut"]))
    d.latch.mu_st = 0.005
    r, _ = C.run_design(d, force_N=F)
    lc = r.sims["latch_contact"]
    lc = lc if isinstance(lc, dict) else lc.model_dump(mode="json")
    row = {"variant": variant, "F_N": F, "mu": mu}
    for k in ("captured", "released", "max_interf_mm", "interf_at_mm", "interf_what", "min_push_deg",
              "min_push_at_mm", "min_push_limit_deg", "th_rear_deg", "th_latched_deg", "min_pin_gap_mm"):
        row[k] = lc[k]
    row["N_ns"] = lc["latched_N_ns_N"]
    row["clearance"] = clearance(lc["frames"], spec)
    row["frames"] = _slim(lc["frames"])
    return row


def _latch_job(task):
    import trigfix as T
    import nut_pivot_cases as C
    T.SPEC = ensure_spec()
    spec = json.loads(Path(T.SPEC).read_text())
    seen = {}
    if not hasattr(C, "_tn_orig_run"):
        C._tn_orig_run = C.run_design

    def rd(d, force_N=None):
        r, s = C._tn_orig_run(d, force_N)
        lc = r.sims["latch_contact"]
        seen["frames"] = (lc if isinstance(lc, dict) else lc.model_dump(mode="json"))["frames"]
        return r, s
    C.run_design = rd
    row = T._worker(task)
    if "frames" in seen:
        row["clearance"] = clearance(seen["frames"], spec)
        row["frames"] = _slim(seen["frames"])
    return row


def run():
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    ensure_spec()
    import trigfix as T
    ctx = mp.get_context("spawn")
    cl = [(v, F, mu) for v in ("eye40", "eye475") for F in (517.0, 600.0) for mu in (0.05, 0.15, 0.30)]
    la = [(f"nominal_st{ms:.3f}", {"_mu_st": ms}, mu, F, False, "eye40") for F in T.LOADS for mu in T.MUS
          for ms in T.MU_ST]
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx, max_tasks_per_child=1) as ex:
        rows_c = list(ex.map(_closing_job, cl))
        rows_l = list(ex.map(_latch_job, la))
    (RAW / "closing.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows_c), encoding="utf-8", newline="\n")
    (RAW / "latch.jsonl").write_text("".join(json.dumps(r, default=str) + "\n" for r in rows_l), encoding="utf-8",
                                     newline="\n")


def midarm_gap():
    """chk2v2_closing.geometric() on the new nut outline (least nut-midarm distance over every closing pose)."""
    import chk2v2_closing as CC
    CC.SPEC = ensure_spec()
    return CC.geometric(None)


def sear_trajectory_change(rows_c):
    """Re-run the eye40 600 N mu 0.30 closing on today's TRIG-FIX spec and compare its sear / nut angles frame by frame
    with the same run on the steel outline (the twin resolves the sear-nut contact: any touch of the added steel would
    move the sear)."""
    import trigchk2_closing as K
    import nut_pivot_cases as C
    K.VARIANT["v"] = "eye40"
    spec = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_spec.json").read_text(encoding="utf-8"))
    d = C.design_for("tn_ref", 0.30, spec=spec, nut_pivot=tuple(spec["pivots_B"]["nut"]))
    d.latch.mu_st = 0.005
    r, _ = C.run_design(d, force_N=600.0)
    lc = r.sims["latch_contact"]
    old = _slim((lc if isinstance(lc, dict) else lc.model_dump(mode="json"))["frames"])
    new = next(r["frames"] for r in rows_c if r["variant"] == "eye40" and r["F_N"] == 600.0 and r["mu"] == 0.30)
    ds = [abs(a["sear_deg"] - b["sear_deg"]) for a, b in zip(old, new) if a["sear_deg"] is not None and b["sear_deg"] is not None]
    dn = [abs(a["nut_deg"] - b["nut_deg"]) for a, b in zip(old, new)]
    return {"frames": [len(old), len(new)], "max_sear_deg_change": round(max(ds), 4), "max_nut_deg_change": round(max(dn), 4),
            "phases": sorted({f["phase"] for f in new})}


def tables():
    import trigfix as T
    spec = json.loads(ensure_spec().read_text())
    rows_c = [json.loads(l) for l in (RAW / "closing.jsonl").read_text().splitlines()]
    rows_l = [json.loads(l) for l in (RAW / "latch.jsonl").read_text().splitlines()]
    ref_c = json.loads((ROOT / "docs" / "trigger_chk2" / "chk2v2_closing.json").read_text())
    ref_l = json.loads((ROOT / "docs" / "trigger_chk1" / "chk1_fix_tables.json").read_text())
    for r in rows_l + rows_c:                     # recomputed from the saved frames with the final clearance rule
        if r.get("frames"):
            r["clearance"] = clearance(r["frames"], spec)
    arms = T.finger_arms()
    lat = []
    for r in sorted(rows_l, key=lambda r: (r["F_case"], r["mu"], r.get("mu_st", 0))):
        if "error" in r:
            lat.append({"case": r["case"], "F": r["F_case"], "mu": r["mu"], "error": r["error"]})
            continue
        ru = T.rules(r, arms)
        lat.append({"case": r["case"], "F": r["F_case"], "mu": r["mu"], "mu_st": r.get("mu_st"),
                    "rules": {k: [v, ok] for k, (v, ok) in ru.items()}, "N_ns": r["N_ns"], "N_st": r["N_st"],
                    "R9a_features_ns": sorted({v["feature"] for v in r["R9a"]["ns"].values()}),
                    "clearance": r.get("clearance")})
    # before/after on the same runs (TRIG-CHK1 nominal on the TRIG-FIX spec)
    ref = {(t["case"], t["F"], t["mu"]): t for t in ref_l.get("nominal", []) if "rules" in t}
    diff = {}
    for t in lat:
        if "rules" not in t:
            continue
        o = ref.get((t["case"], t["F"], t["mu"]))
        if o is None:
            continue
        for k, (v, ok) in t["rules"].items():
            if k not in o["rules"]:
                continue
            ov = o["rules"][k][0]
            nums = lambda x: [x] if isinstance(x, (int, float)) and not isinstance(x, bool) else (
                [y for y in x.values() if isinstance(y, (int, float)) and not isinstance(y, bool)] if isinstance(x, dict) else [])
            a, b = nums(v), nums(ov)
            dd = max((abs(p - q) for p, q in zip(a, b)), default=0.0)
            e = diff.setdefault(k, {"max_abs_change": 0.0, "verdict_changed": 0})
            e["max_abs_change"] = round(max(e["max_abs_change"], dd), 4)
            e["verdict_changed"] += int(bool(ok) != bool(o["rules"][k][1]))
        e = diff.setdefault("N_ns", {"max_abs_change": 0.0, "verdict_changed": 0})
        e["max_abs_change"] = round(max(e["max_abs_change"], abs(t["N_ns"] - o["N_ns"])), 3)
    agg = {}
    for t in lat:
        for k, (v, ok) in t.get("rules", {}).items():
            a = agg.setdefault(k, {"n": 0, "pass": 0})
            a["n"] += 1
            a["pass"] += int(bool(ok))
    refc = {(r["variant"], r["F_N"], r["mu"]): r for r in ref_c["rows"]}
    clo = []
    for r in sorted(rows_c, key=lambda r: (r["variant"], r["F_N"], r["mu"])):
        o = refc.get((r["variant"], r["F_N"], r["mu"]), {})
        clo.append({**{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "frames"},
                    "ref_TRIG_CHK2": {k: o.get(k) for k in ("captured", "released", "max_interf_mm", "min_push_deg",
                                                             "th_rear_deg", "th_latched_deg", "min_pin_gap_mm", "N_ns")}})
    traj = sear_trajectory_change(rows_c)
    allcl = [t["clearance"] for t in lat if t.get("clearance")] + [r["clearance"] for r in rows_c]
    worst = {k: min((c[k] for c in allcl), key=lambda x: x["least_mm"]) for k in allcl[0]}
    res = {"provenance": "simulated (2D latch twin, true runs at 517 / 600 N); outlines design values; nothing measured",
           "spec_change": spec.get("trig_nut"), "zone_local": ZONE_LOC,
           "added_steel_mm2": _geom(spec)["added_area_mm2"],
           "sear_clearance_worst_all_runs": worst,
           "midarm_least_gap_new_outline": midarm_gap(),
           "midarm_least_gap_TRIG_CHK2": ref_c.get("geometric_all_poses"),
           "sear_trajectory_vs_TRIG_FIX_spec": traj,
           "closing": clo, "latch_rows": lat, "latch_yield": agg, "latch_change_vs_TRIG_CHK1_nominal": diff}
    OUT.write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: res[k] for k in ("spec_change", "added_steel_mm2", "sear_trajectory_vs_TRIG_FIX_spec", "sear_clearance_worst_all_runs", "midarm_least_gap_new_outline",
                                          "midarm_least_gap_TRIG_CHK2", "latch_yield",
                                          "latch_change_vs_TRIG_CHK1_nominal")}, indent=1, default=str))


if __name__ == "__main__":
    {"run": run, "tables": tables}[sys.argv[1]]()
