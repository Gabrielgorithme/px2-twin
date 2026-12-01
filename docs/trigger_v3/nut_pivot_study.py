"""TRIG-14 study driver: every run of docs/trigger_v3/nut_pivot.md, appended to one JSON-lines file (resumable).

    python docs/trigger_v3/nut_pivot_study.py <out.jsonl> [procs] [set,set,...]

Sets:
  main     v3a16 / v3b16 / v3c17 x (nominal + the reviewer's worst-20 instances) x mu 0.05/0.15/0.30 x 517/600 N,
           and asbuilt16 / asbuilt17 / legacy17 nominal x mu x load
  tband    asbuilt16 / asbuilt17 with the trigger outline of each band (y 1.0 notch, y 3.0, y 4.5 lobe and its
           bracket), nominal x mu x load
  step     v3b16 / v3c17 / v3a16 / asbuilt16 / asbuilt17: nominal + instances (v3) at half and quarter step, 517 N
  lattice  nominal of every design at hold lattice 2^-8 and 2^-10 deg, 517 N
  chord    asbuilt16 / asbuilt17 with the CAD outlines discretised at chord 0.0005 mm (default 0.002), nominal x mu x load
  play     asbuilt16 / asbuilt17 with the whole nut moved +-0.15 mm in x and in z (CAD-12 pivot_pins: the M3 screw's
           r 1.35 reduced shank in the r 1.5 NutV2 bore), nominal x mu x load
Uses at most 4 worker processes by default (Winder load rule of the task notes).
"""
import json
import multiprocessing as mp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

MUS = (0.05, 0.15, 0.30)
LOADS = (517.0, 600.0)
V3 = ("v3a16", "v3b16", "v3c17")
AB = ("asbuilt16", "asbuilt17")


def jobs(sets):
    import nut_pivot_cases as C
    devs, worst = C.devs_and_worst()
    cases = ["nominal"] + worst
    out = []
    if "main" in sets:
        out += [(dsg, c, devs[c], mu, F, 1.0, None) for dsg in V3 for c in cases for mu in MUS for F in LOADS]
        out += [(dsg, "nominal", None, mu, F, 1.0, None) for dsg in AB + ("legacy17",) for mu in MUS for F in LOADS]
    if "tband" in sets:
        for kw in ({"trig_y": 1.0}, {"trig_y": 4.5}, {"trig_y": 4.5, "trig_outline": "bracket"}):
            out += [(dsg, "nominal", None, mu, F, 1.0, kw) for dsg in AB for mu in MUS for F in LOADS]
    if "step" in sets:
        out += [(dsg, c, devs[c], mu, 517.0, k, None) for k in (2.0, 4.0) for dsg in V3 for c in cases for mu in MUS]
        out += [(dsg, "nominal", None, mu, 517.0, k, None) for k in (2.0, 4.0) for dsg in AB + ("legacy17",) for mu in MUS]
    if "pushfine" in sets:  # audit TRIG-14.1 finding 1: closing push at step /8 and /16 where it sits near atan(mu)
        out += [("v3c17", c, devs[c], 0.30, 517.0, k, None) for k in (8.0, 16.0) for c in cases]
        out += [("asbuilt17", "nominal", None, mu, 517.0, k, None) for k in (8.0, 16.0) for mu in MUS]
    if "lattice" in sets:
        out += [(dsg, "nominal", None, mu, 517.0, 1.0, {"_lattice": L}) for L in (8, 10)
                for dsg in V3 + AB + ("legacy17",) for mu in MUS]
    if "play" in sets:      # CAD-12 pivot_pins: M3 screw r1.35 reduced shank in the r1.5 NutV2 bore, 0.15 mm radial
        out += [(dsg, "nominal", None, mu, F, 1.0, {"nut_shift": sh}) for sh in ([0.15, 0.0], [-0.15, 0.0], [0.0, 0.15], [0.0, -0.15])
                for dsg in AB for mu in MUS for F in LOADS]
    if "chord" in sets:
        out += [(dsg, "nominal", None, mu, F, 1.0, {"chord": 0.0005}) for dsg in AB for mu in MUS for F in LOADS]
    return out


def key(design, case, mu, F, step_div, kw):
    return json.dumps([design, case, mu, F, step_div, kw or {}], sort_keys=True)


def _run(job):
    import nut_pivot_cases as C
    try:
        return C.run_job(job)
    except Exception as e:                      # a failed run is a result: record it, do not drop it
        import traceback
        d, c, _, mu, F, k, kw = job
        return {"design": d, "case": c, "mu": mu, "F_N": F, "step_div": k, "kw": kw, "error": repr(e),
                "trace": traceback.format_exc()[-1500:]}


def main(out, procs="4", sets="main"):
    out = Path(out)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add(key(r["design"], r["case"], r["mu"], r.get("F_req", r["F_N"]), r["step_div"], r.get("kw")))
    todo = [j for j in jobs(sets.split(",")) if key(j[0], j[1], j[3], j[4], j[5], j[6]) not in done]
    print(f"{len(todo)} runs to do, {len(done)} already in {out}", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(procs)) as pool, open(out, "a") as fh:
        for job, row in zip(todo, pool.imap(_run, todo)):
            row["F_req"] = job[4]
            fh.write(json.dumps(row, default=str) + "\n")
            fh.flush()
            print(row["design"], row["case"], row["mu"], job[4], row.get("step_div"), row.get("kw"),
                  row.get("break_deg"), row.get("R4_mm"), row.get("error", ""), row.get("s"), flush=True)


if __name__ == "__main__":
    mp.freeze_support()
    main(*sys.argv[1:])
