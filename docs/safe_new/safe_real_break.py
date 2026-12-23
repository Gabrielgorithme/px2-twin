"""SAFE-REAL: break angles for the safety's margin, on TRIG-TOL-REAL's model (docs/trig_tol_real/tol_real.py, unchanged).

What that task did not run: the one-at-a-time ends and the shortest-travel corner at 408, 517 and 600 N with mu 0.05, where
the trigger breaks earliest. Rest -0.80 = the trigger's pose in the CAD, so 'break_deg' is the turn from the CAD pose.

    python docs/safe_new/safe_real_break.py [workers]    -> audit_out/safe_real/rows.jsonl (done rows are kept)
Simulated (2D); bands, springs and friction assumed.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "trig_tol_real"))
import tol_real as T  # noqa: E402

RAW = ROOT / "audit_out" / "safe_real"
T.H.RAW = T.RAW = RAW
REST = -0.80
LOADS = (408.0, 517.0)


def oat():
    return [T.case(f"oat{F:.0f}_{k}{s}", F, "mu005", REST, tol=T.vec({k: b if s == "+" else -b}))
            for F in LOADS for k, b in T.BAND.items() for s in "+-"]


def nominal():
    return [T.case(f"nom{F:.0f}", F, "mu005", REST) for F in (331.0, 408.0, 517.0, 600.0)]


def draws():                                            # 408 N: tol_real.json has them; 517 N: the bench load
    return [T.case(f"draw517_{k}", 517.0, "mu005", REST, tol=t) for k, t in T.draws().items()]


def corners():
    """Every input at the end that costs the most margin; signs from safe_real.py (needs the oat rows)."""
    import safe_real as S
    return [T.case(f"corner{F:.0f}", F, "mu005", REST, tol=T.vec(S.worst_inputs(F))) for F in (331.0, 408.0, 517.0, 600.0)]


def run(cases, workers=4):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    import real_load as R
    RAW.mkdir(parents=True, exist_ok=True)
    R._base_pickle()
    T.H.cad_sear_ref()
    have = T.H.load()
    todo = [o for o in cases if o["name"] not in have or "error" in have[o["name"]]]
    T._cache_cad()
    for o in todo:
        T.H.make_spec(o)
    with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as ex:
        for r in ex.map(job, todo):
            with (RAW / "rows.jsonl").open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r, default=float) + "\n")
            T.H.line(r)


def job(o):
    T.H.RAW = RAW
    return T.H.job(o)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    run(nominal() + oat() + draws(), n)
    run(corners(), n)
