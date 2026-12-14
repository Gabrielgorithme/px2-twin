"""SEAR-7075B: TRIG-HOLD's latch rows (rest stop -0.33 deg, steel nut spec) with the sear's elastic compliance,
4140 against 7075-T6 plates.

Job: docs/trig_hold/hold_twin.py's, unchanged in every input (TRIG-NUT steel spec, TRIG-FIX rules with R6 one-sided,
stops 2.03 / 51.6 deg, TRIG-REVIEW-CHK spring bands per load case, rest = trigger outline turned about its pivot,
pivot-only d12 Monte Carlo seed 1214). The one change: the steel spec is rebuilt from TRIG-FIX's parameters with the
nose dowel and the roller axle moved, relative to the pivot pin, by SEAR-7075's FE mean displacement
(docs/sear_7075/sear7075_fe.json, keys 6a1c3cb035f6b4c5 / 1bed47fb85d23aa3), scaled linearly with the latch load F/600
(N_ns is proportional to F: 872.3/1012.4 = 517/600). The generator puts the offsets into the outline and into the
exact sear-trigger contact chain, so no part of the spec is regenerated from other parameters. mu 0.05 cases reuse
the mu 0.30 offsets (SEAR-7075's method, conservative: N_ns is lower at mu 0.05). Offset method: assumed (a fixed
offset at the latched load, not an elastic twin), as in SEAR-7075.

    python docs/sear_7075b/sear7075b_twin.py run <set> [workers]  -> audit_out/sear_7075b/rows.jsonl
    python docs/sear_7075b/sear7075b_twin.py table                -> docs/sear_7075b/sear7075b_twin.json
Loads and angles: simulated; springs, stops, tolerance bands: design values (assumed); nothing measured.
"""
import copy
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_fix", ROOT / "docs" / "trigger_chk1",
          ROOT / "docs" / "trigger_hw", ROOT / "docs" / "trigger_nut", ROOT / "docs" / "trigger_mfg",
          ROOT / "docs" / "trig_hold"):
    sys.path.insert(0, str(q))
RAW = ROOT / "audit_out" / "sear_7075b"
OUT = HERE / "sear7075b_twin.json"
FE = json.loads((ROOT / "docs" / "sear_7075" / "sear7075_fe.json").read_text(encoding="utf-8"))["cases"]


def offsets(mat, F):
    """Nose dowel and roller axle displacement relative to the pivot pin (frame B x, z; mm) at latch load F.
    "B2_<mat>": SEAR-BEARING's Ø7 roller variant (tail_dowel_d_mm 7.0, as docs/sear_7075/sear7075_twin.py ran it) with
    the same offsets."""
    mat = mat.replace("B2_", "")
    if mat == "rigid":
        return {"tol_nose_dowel_B": [0.0, 0.0], "tol_tail_dowel_B": [0.0, 0.0]}
    u = FE[f"{mat}_600_mu030"]["u_mean_xz_mm"]
    f = F / 600.0
    pin = u["pivot_pin"]
    rel = lambda k: [round((u[k][0] - pin[0]) * f, 5), round((u[k][1] - pin[1]) * f, 5)]
    return {"tol_nose_dowel_B": rel("nose_dowel"), "tol_tail_dowel_B": rel("roller_axle")}


def spec_path(mat, F):
    """TRIG-NUT steel spec (tn_latch.steel_spec: TRIG-FIX spec, nut = SteelNutT) built with the sear offsets."""
    import trigfix as T
    import tn_latch
    out = RAW / "spec" / f"steel_{mat}_{F:.0f}.json"
    if out.exists():
        return out
    params = T.params0()
    params.update(offsets(mat, F))
    if mat.startswith("B2_"):
        params["tail_dowel_d_mm"] = 7.0
    built = T.build(params)
    base = tn_latch.steel_spec()                       # nut replaced on the nominal TRIG-FIX spec
    spec = copy.deepcopy(base)
    spec["profiles_rel_B"]["sear"] = built["profiles_rel_B"]["sear"]
    spec["profiles_rel_B"]["sear_vs_nut"] = built["profiles_rel_B"]["sear_vs_nut"]
    spec["profiles_rel_B"]["trigger"] = built["profiles_rel_B"]["trigger"]   # unchanged by the offsets; B2 re-cuts it
    spec["parameters"] = built["parameters"]
    spec["sear7075b"] = {"material": mat, "F_N": F, **offsets(mat, F)}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec) + "\n", encoding="utf-8", newline="\n")
    return out


def case_name(mat, load, rest, mc):
    return f"{mat}_{load}_rest{rest:+.2f}" + (f"_mc{mc}" if mc is not None else "")


def _job(task):
    mat, load, rest, mc = task
    import hold_twin as H
    import hw_twin
    import tn_latch
    import trigfix as T
    name = case_name(mat, load, rest, mc)
    F, mu, mu_st, tsp, ssp = H.LOADS[load]
    sp = spec_path(mat, F)
    tn_latch.ensure_spec = lambda: sp                 # hw_twin._job reads the spec through this
    if rest:
        hw_twin.REST[name] = rest
    hw_twin.RAW = RAW / "spec" / name
    extra = {} if mc is None else {"_piv": H.mc_devs()[int(mc[1:])]["_piv"]}
    orig = T._worker

    def worker(t):
        return orig((t[0], {**t[1], **extra}, *t[2:]))
    T._worker = worker
    row = hw_twin._job((name, F, mu, mu_st, 2.03, 51.6, tsp, ssp))
    row.update({"load": load, "rest": rest, "mc": mc, "material": mat})
    return row


LOADS_ALL = ("d517_mu005", "d517_mu030", "d600_mu005", "d600_mu030", "r331_mu005", "r331_mu030", "r408_mu030")
LOADS_MC = ("d517_mu005", "d517_mu030", "d600_mu030")


def tasks_for(which):
    if which == "nom":       # rest -0.33: rigid check rows, then 4140 and 7075 at every load
        return ([("rigid", l, -0.33, None) for l in ("d517_mu005", "d517_mu030")]
                + [(m, l, -0.33, None) for m in ("7075", "4140") for l in LOADS_ALL])
    if which.startswith("mc"):   # mc:<mat>:<rest>:<n>
        _, mat, rest, n = which.split(":")
        return [(mat, l, float(rest), f"p{i}") for i in range(int(n)) for l in LOADS_MC]
    if which == "b2":       # B2 (Ø7 roller): creep and floor rows at today's rest 0 and TRIG-HOLD's -0.33
        return [(m, l, r, None) for m in ("B2_rigid", "B2_4140", "B2_7075") for r in (0.0, -0.33)
                for l in ("d517_mu030", "d517_mu005")]
    if which.startswith("rest"):  # rest:<mat>:<rest>  nominal parts, every load
        _, mat, rest = which.split(":")
        return [(mat, l, float(rest), None) for l in LOADS_ALL]
    raise SystemExit(which)


def run(which, workers="3"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / "rows.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(l)["case"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}
    todo = [t for t in tasks_for(which) if case_name(*t) not in done]
    for t in todo:                                     # build the specs once, before the workers start
        import hold_twin as H
        spec_path(t[0], H.LOADS[t[1]][0])
    print(f"{len(todo)} to run", flush=True)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for r in ex.map(_job, todo):
            with path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r) + "\n")
            print(r["case"], r.get("s"), "s", flush=True)


def table():
    import hold_twin as H
    rows = {}
    for l in (RAW / "rows.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            rows[r["case"]] = r
    out = []
    for r in rows.values():
        s = H._row_summary(r)
        s["material"] = r.get("material")
        out.append(s)
    out.sort(key=lambda o: (o.get("mc") is not None, o.get("material", ""), -(o.get("rest") or 0), o.get("load", ""),
                            int(str(o.get("mc") or "p0")[1:])))
    OUT.write_text(json.dumps({"provenance": "simulated (2D latch twin, TRIG-HOLD job, TRIG-NUT steel spec with the "
                                             "sear FE deflection as a fixed offset at the latched load: assumed "
                                             "method); springs, stops, d12 bands: design values (assumed)",
                               "offsets_mm": {f"{m}_{F:.0f}": offsets(m, F) for m in ("4140", "7075")
                                              for F in (331.0, 408.0, 517.0, 600.0)},
                               "rows": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
    for o in out:
        if "error" in o:
            print(o)
            continue
        print(f"{o['case']:34s} hold {o['R6_hold_deg']:6.2f} break {o['R7_break_deg']:5.2f} pull "
              f"{o['R8_lower_N']:6.2f}-{o['R8_upper_N']:6.2f} held {o['R6_least_self_closing_held_deg']} "
              f"R1 {o['R1_mm']:.3f} R3 {o['R3_mm']:.3f} R4 {o['R4_mm']:.3f} fails {o['fails_TRIGFIX_rules']}")


if __name__ == "__main__":
    {"run": run, "table": table}[sys.argv[1]](*sys.argv[2:])
