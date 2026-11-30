"""Gate 3: as-built tolerance analysis of the trigger_v3 latch group.

Each case is one as-built instance: the generator is re-run with deviations drawn inside the tolerance bands
(insert faces, dowel positions, milled outline offset, edge break), the three pivots are moved by hole position
+ pin clearance, friction is set, and the full latch cycle runs with the same checks as the nominal design.
Nothing in the checks changes; only the parts do.

Bands (decisions D12, 03_tolerances.md):
  insert face (nut catch, trigger blade)  +-0.08  = engraved/filed pocket +-0.05 + bond line/seating +-0.03
  dowel centres (nose, tail)              +-0.02 per axis (reamed / milled seat)
  milled 7075 outline offset              +-0.02 per part
  edge break                              0.05 .. 0.20
  pivots                                  +-0.02 per axis in the part + +-0.02 per axis in the plate + Ø3 H7/h6
                                          clearance 0..0.016 diametral (0..0.008 radial, random direction)
  friction                                each instance at mu 0.05 and 0.30 (the band ends)

Modes:  mc <n> <seed> <out.jsonl> [mu,mu]   Monte Carlo, uniform in every band (default mu 0.05,0.30)
        corners <out.jsonl>           one-at-a-time band ends
        r14 <n> <out.jsonl> <in.jsonl>...   re-run the n worst cases with the twin's R14 check (half step)
All modes run one worker per CPU core, skip cases already in <out>, and save every run's full trajectory
(gzip JSON) under audit_out/gate3_runs/ (gitignored).
Run from DigitalTwin/:  python docs/trigger_v2/gate3_tolerance.py mc 150 1 scratch/gate3_mc_a.jsonl"""
import copy, json, math, os, sys, tempfile, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import trigger_v3 as G

PRESET = "trigger_v3_candidate"
FACE, DOWEL, OFFSET, EB, PIV_PART, PIV_PLATE, CLR = 0.08, 0.02, 0.02, (0.05, 0.20), 0.02, 0.02, 0.008
MUS = (0.05, 0.30)
KEYS = ("latch_capture", "latch_release", "latch_interference", "latch_push_angle", "latch_trigger_pull",
        "latch_self_hold", "latch_corner_contact", "latch_hold_angle")
TMP = Path(tempfile.mkdtemp(prefix="gate3_"))
ENG = TwinEngine()
BASE = load_preset(PRESET)
SPEC = json.loads((ROOT / "data/cad_snapshots" / BASE.latch.profile_spec_file).read_text())


def sample(rng):
    u = lambda a: float(rng.uniform(-a, a))
    piv = lambda: [u(PIV_PART) + u(PIV_PLATE) + c for c in _clr(rng)]
    return {"tol_ns_face_mm": u(FACE), "tol_st_face_mm": u(FACE),
            "tol_nose_dowel_B": [u(DOWEL), u(DOWEL)], "tol_tail_dowel_B": [u(DOWEL), u(DOWEL)],
            "tol_offset_mm": {"nut": u(OFFSET), "sear": u(OFFSET), "trigger": u(OFFSET)},
            "edge_break_mm": float(rng.uniform(*EB)),
            "_piv": {"nut": piv(), "sear": piv(), "trigger": piv()}}


def _clr(rng):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0, CLR)
    return [r * math.cos(a), r * math.sin(a)]


_GEN = {}


def run_case(dev, mu, name, save_dir=None, conv=False):
    params = {**SPEC["parameters"], **{k: v for k, v in dev.items() if not k.startswith("_")}}
    key = json.dumps(params, sort_keys=True)
    if key not in _GEN:                     # one generation per as-built instance, reused for both mu
        _GEN.clear()
        _GEN[key] = G.generate(params)
    spec = {**SPEC, **copy.deepcopy(_GEN[key]), "parameters": params}
    piv = dev.get("_piv", {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]})
    for k in ("sear", "trigger"):
        spec["pivots_B"][k] = [spec["pivots_B"][k][0] + piv[k][0], spec["pivots_B"][k][1] + piv[k][1]]
    p = TMP / f"{name}.json"
    p.write_text(json.dumps(spec))
    d = BASE.model_copy(deep=True)
    d.latch.profile_spec_file = str(p)
    d.latch.nut_pivot_B = (BASE.latch.nut_pivot_B[0] + piv["nut"][0], BASE.latch.nut_pivot_B[1] + piv["nut"][1])
    d.latch.mu = mu
    d.solver.latch_convergence_check = bool(conv)
    ENG.clear_cache()
    r = ENG.run(d, targets=["latch_contact"])
    lc = r.sims["latch_contact"]
    ch = {c.id: {"status": c.status, "value": c.value} for c in r.checks if c.id in KEYS}
    # R1 / R3 at latch: contact-to-corner distances in the latched frame (R3 = trigger blade, contact to the
    # start of the release-edge break; R1 = nut and sear at the nut-sear contact)
    from types import SimpleNamespace
    from px2_twin.sims.latch_contact.sim import contact_corner_distances
    geom = {"nut_pivot_B": d.latch.nut_pivot_B, "nut_poly": spec["profiles_rel_B"]["nut"],
            "sear_pivot_B": spec["pivots_B"]["sear"], "sear_poly": spec["profiles_rel_B"]["sear"],
            "trigger_pivot_B": spec["pivots_B"]["trigger"], "trigger_poly": spec["profiles_rel_B"]["trigger"],
            "sear_vs_nut": spec["profiles_rel_B"].get("sear_vs_nut")}
    latched = [f for f in lc["frames"] if f["phase"] == "pull_away" and f["contact_ns_B"] is not None]
    at_latch = contact_corner_distances(SimpleNamespace(**latched[-1]), geom) if latched else {}
    p.unlink()
    row = {"case": name, "mu": mu, "dev": dev, "captured": lc["captured"], "released": lc["released"],
           "break_deg": lc["sear_break_deg"], "neutral_deg": lc["trigger_neutral_angle_deg"],
           "pull_N": lc["peak_trigger_pull_N"], "N_ns": lc["latched_N_ns_N"], "N_st": lc["latched_N_st_N"],
           "max_interf_mm": lc["max_interf_mm"], "interf_what": lc["interf_what"], "min_push_deg": lc["min_push_deg"],
           "th_rear": lc["th_rear_deg"], "at_latch": at_latch, "checks": ch,
           "solver": {"travel_step_mm": d.solver.latch_travel_step_mm, "trigger_step_deg": d.solver.latch_trigger_step_deg}}
    if conv:
        cc = [c for c in r.checks if c.id == "latch_convergence"]
        row["R14"] = {"status": cc[0].status, "note": cc[0].note} if cc else None
    if save_dir is not None:
        _save_run(Path(save_dir), name, mu, dev, d, spec, lc, row)
    return row


FRAME_KEYS = ("t_mm", "phase", "rear_pin_B", "nut_deg", "sear_deg", "trigger_deg", "string_B", "holder",
              "contact_ns_B", "fn_ns_B", "N_ns_N", "contact_st_B", "fn_st_B", "N_st_N", "F_trigger_N")


def _save_run(save_dir, name, mu, dev, d, spec, lc, row):
    """One gzip JSON per run: perturbation, solver, resolved pivots and part polygons (B), every frame, summary."""
    import gzip
    save_dir.mkdir(parents=True, exist_ok=True)
    piv = {"nut": list(d.latch.nut_pivot_B), "sear": spec["pivots_B"]["sear"], "trigger": spec["pivots_B"]["trigger"]}
    absB = lambda key, pv: [[round(pv[0] + x, 5), round(pv[1] + z, 5)] for x, z in spec["profiles_rel_B"][key]]
    out = {
        "case": name, "mu": mu, "frame": "B (mm, deg)",
        "perturbation": dev,
        "nominal_parameters": SPEC["parameters"],
        "solver": {"latch_travel_step_mm": d.solver.latch_travel_step_mm,
                   "latch_trigger_step_deg": d.solver.latch_trigger_step_deg,
                   "latch_convergence_check": d.solver.latch_convergence_check},
        "latch_spec": d.latch.model_dump(mode="json"),
        "pivots_B": piv,
        "polygons_B_at_rest": {"nut": absB("nut", piv["nut"]), "sear": absB("sear", piv["sear"]),
                               "trigger": absB("trigger", piv["trigger"]),
                               "sear_vs_nut": [[[round(piv["sear"][0] + x, 5), round(piv["sear"][1] + z, 5)] for x, z in r]
                                               for r in spec["profiles_rel_B"].get("sear_vs_nut") or []]},
        "frames": [{k: f.get(k) for k in FRAME_KEYS} for f in lc["frames"]],
        "trigger_curve": lc.get("trigger_curve"),
        "summary": {k: v for k, v in row.items() if k != "dev"},
    }
    safe = name.replace("/", "_").replace("[", "(").replace("]", ")")
    with gzip.open(save_dir / f"{safe}_mu{mu:.2f}.json.gz", "wt") as fh:
        json.dump(out, fh, separators=(",", ":"))


# ---------------- parallel driver ----------------
def _worker_init():
    """Each worker gets its own engine and its own temp folder for spec files."""
    global ENG, TMP, _GEN
    ENG = TwinEngine()
    TMP = Path(tempfile.mkdtemp(prefix="gate3_w_"))
    _GEN = {}


def _worker(task):
    name, dev, mu, save_dir, conv = task
    t0 = time.time()
    row = run_case(dev, mu, name, save_dir, conv)
    row["s"] = round(time.time() - t0, 1)
    return row


def _margins(r):
    """Signed margin per rule (negative = fail), for progress lines and for picking the worst cases."""
    a = r.get("at_latch", {}); c = r["checks"]
    r3 = a.get("st", {}).get("trigger"); r1 = min(a.get("ns", {}).values()) if a.get("ns") else None
    brk = r["break_deg"]
    m = {"capture": 0.0 if r["captured"] else -1.0,
         "R1": None if r1 is None else r1 - 1.0,
         "R3": None if r3 is None else min(r3 - 0.8, 1.0 - r3),
         "R4": (c["latch_corner_contact"]["value"] - 0.3) if isinstance(c["latch_corner_contact"]["value"], (int, float)) else -1.0,
         "R6": -max(r["neutral_deg"] + 2.0, -5.0 - r["neutral_deg"]) if r["captured"] else -1.0,
         "R7": None if brk is None else min(brk - 2.0, 4.0 - brk),
         "R8": 45.0 - r["pull_N"],
         "R12_push": r["min_push_deg"] - 12.0,
         "R12_interf": -r["max_interf_mm"]}
    return m


def run_parallel(tasks, out, progress_file, procs=None):
    """tasks: (name, dev, mu, save_dir, conv). Rows are appended to `out` as they finish; a progress line
    (done/total, worst margin per rule so far) is rewritten to `progress_file` after each run."""
    import multiprocessing as mp
    procs = procs or os.cpu_count() or 1
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    done = {(json.loads(l)["case"], json.loads(l)["mu"]) for l in open(out)} if Path(out).exists() else set()
    todo = [t for t in tasks if (t[0], t[2]) not in done]
    worst, n = {}, len(done)
    t0 = time.time()
    with mp.get_context("fork").Pool(procs, initializer=_worker_init) as pool, open(out, "a") as fh:
        for row in pool.imap_unordered(_worker, todo):
            fh.write(json.dumps(row) + "\n"); fh.flush(); n += 1
            for k, v in _margins(row).items():
                if v is not None and (k not in worst or v < worst[k][0]):
                    worst[k] = (round(v, 4), f"{row['case']}@mu{row['mu']}")
            Path(progress_file).write_text(json.dumps({"done": n, "total": len(tasks), "elapsed_s": round(time.time() - t0),
                                                       "worst_margin_by_rule": worst}))
    return n


RUNS = Path(os.environ.get("GATE3_RUNS_DIR", ROOT / "audit_out" / "gate3_runs"))   # override to keep a separate set
SCALE = {"capture": 1.0, "R1": 0.5, "R3": 0.1, "R4": 0.1, "R6": 1.5, "R7": 1.0, "R8": 15.0, "R12_push": 12.0, "R12_interf": 0.05}


def mc(n, seed, out, mus=None, save=True):
    """All samples at the preset's (converged) step only; R14 is shown afterwards on the worst cases (mode r14)."""
    rng = np.random.default_rng(int(seed))
    mus = tuple(float(m) for m in mus.split(",")) if mus else MUS
    devs = [sample(rng) for _ in range(int(n))]          # drawn first, in order: same instances as the serial runs
    save_dir = str(RUNS / f"mc{seed}") if save else None
    tasks = [(f"mc{seed}_{i}", dev, mu, save_dir, False) for i, dev in enumerate(devs) for mu in mus]
    return run_parallel(tasks, out, str(Path(out).with_suffix(".progress.json")))


def r14(n_worst, out, *inputs):
    """Re-run the n worst cases (smallest normalised margin over all rules) with the twin's own R14 check on:
    the case at the preset step and at half travel + half trigger step, compared by latch_convergence."""
    rows = [json.loads(l) for f in inputs for l in open(f)]
    def score(r):
        m = _margins(r)
        return min(v / SCALE[k] for k, v in m.items() if v is not None)
    worst = sorted(rows, key=score)[: int(n_worst)]
    tasks = [(r["case"], r["dev"], r["mu"], str(RUNS / "r14"), True) for r in worst]
    return run_parallel(tasks, out, str(Path(out).with_suffix(".progress.json")))


def corners(out):
    """Each deviation alone at both band ends (pivots: each axis), at both friction ends."""
    z = {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]}
    cases = [("nominal", {})]
    for k, a in (("tol_ns_face_mm", FACE), ("tol_st_face_mm", FACE)):
        cases += [(f"{k}{s:+.2f}", {k: s}) for s in (-a, a)]
    for k in ("tol_nose_dowel_B", "tol_tail_dowel_B"):
        for ax in (0, 1):
            for s in (-DOWEL, DOWEL):
                v = [0.0, 0.0]; v[ax] = s
                cases.append((f"{k}[{'xz'[ax]}]{s:+.2f}", {k: v}))
    for part in ("nut", "sear", "trigger"):
        for s in (-OFFSET, OFFSET):
            cases.append((f"offset_{part}{s:+.2f}", {"tol_offset_mm": {"nut": 0, "sear": 0, "trigger": 0, part: s}}))
        a = PIV_PART + PIV_PLATE + CLR
        for ax in (0, 1):
            for s in (-a, a):
                v = copy.deepcopy(z); v[part][ax] = s
                cases.append((f"pivot_{part}[{'xz'[ax]}]{s:+.3f}", {"_piv": v}))
    cases += [(f"edge_break{e:.2f}", {"edge_break_mm": e}) for e in EB]
    tasks = [(name, dev, mu, str(RUNS / "corners"), False) for name, dev in cases for mu in MUS]
    return run_parallel(tasks, out, str(Path(out).with_suffix(".progress.json")))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "mc":
        mc(*sys.argv[2:6])
    elif mode == "r14":
        r14(*sys.argv[2:])
    elif mode == "corners":
        corners(sys.argv[2])
    elif mode == "one":
        print(json.dumps(run_case(json.loads(sys.argv[2]), float(sys.argv[3]), "one"), indent=1))
