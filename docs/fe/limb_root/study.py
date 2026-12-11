"""LIMB-ROOT study driver: every root and tip case, results to docs/fe/limb_root/results.json (merged per run).
Run: PYTHONPATH=. python docs/fe/limb_root/study.py root|tip   (3 worker processes, one line per case)"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2]))
OUT = HERE / "results.json"

STATES = ["brace", "full", "rear_stop", "shot"]


def cases(kind):
    six = STATES + ["full_E40", "rear_stop_E40"]
    if kind == "root":
        c = [dict(state=s) for s in six]
        c += [dict(state=s, mu=mu) for s in ("full", "rear_stop") for mu in (0.1, 0.3)]
        c += [dict(state=s, mat=mt) for s in ("full", "rear_stop") for mt in ("soft", "stiff")]
        c += [dict(state=s, dens=2) for s in ("full", "rear_stop")]
        c += [dict(state=s, geo="r40") for s in STATES] + [dict(state="full", geo="r40", dens=2)]
        return c
    c = [dict(state=s) for s in six]
    c += [dict(state="rear_stop", mu=mu) for mu in (0.1, 0.3)]
    c += [dict(state="rear_stop", mat=mt) for mt in ("soft", "stiff")]
    c += [dict(state="rear_stop", dens=2)]
    return c


def _one(kind, kw):
    sys.path.insert(0, str(HERE))
    if kind == "root":
        import root2d
        o = root2d.solve_root(**kw)
    else:
        import tip2d
        o = tip2d.solve_tip(**kw)
    base = kw.get("mu", 0.2) == 0.2 and kw.get("mat", "nom") == "nom" and kw.get("dens", 1) == 1
    if not base:
        o.pop("profile", None)
    return o


def main(kind):
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    rows = []
    with ProcessPoolExecutor(4) as ex:
        futs = {ex.submit(_one, kind, kw): kw for kw in cases(kind)}
        for f in as_completed(futs):
            try:
                rows.append(f.result())
            except Exception as e:  # keep the batch going, report the failure
                print("FAILED", futs[f], e, flush=True)
                rows.append(dict(**futs[f], failed=str(e)))
    key = lambda o: (o.get("geo", "cad"), o.get("state"), o.get("mat", "nom"), o.get("mu", 0.2), o.get("dens", 1))
    res[kind] = sorted(rows, key=lambda o: tuple(str(v) for v in key(o)))
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for k in sys.argv[1:] or ["root", "tip"]:
        main(k)
