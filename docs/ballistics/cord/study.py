"""SHOT-CORD: normal shots with the settled free model (docs/dryfire/settle/model.py) over the cord's stiffness and the bolts.

    python -m docs.ballistics.cord.study        writes runs.json (a record there is not run again)

EA is the cord's stiffness at the shot's own speed. Needs scratch/settle/nb and case_*.pkl, as docs/dryfire/settle/study.py says.
Loads per side, N; limb E 37 GPa. Simulated on assumed inputs."""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.settle.study import BEST, FL, GRAIN, HI, REAL, one

OUT = Path(__file__).resolve().parent / "runs.json"
END = {190: 10.0, 250: 11.0, 400: 13.0}  # ms, well past the first stop


def shot(ea: float, gr: int, **k) -> dict:
    return BEST | dict(case="t5", ea=ea * 1e3, bolt_kg=gr * GRAIN, t_ms=END[gr]) | k


EAS = (146.0, 170.0, 200.0, 222.5, 240.0, 256.0, 272.0, 290.0, 313.0, 340.0)
RUNS = {f"{gr} gr EA {ea:g}": shot(ea, gr) for gr in END for ea in EAS}
RUNS |= {f"190 gr EA {ea:g}": shot(ea, 190) for ea in (160.0, 180.0, 190.0, 209.0, 230.0, 250.0, 264.0, 281.0, 300.0, 322.0)}
RUNS |= {f"{gr} gr EA 209": shot(209.0, gr) for gr in (250, 400)}
for ea in (170.0, 209.0, 250.0, 256.0, 313.0):
    RUNS |= {f"190 gr EA {ea:g} | {n}": shot(ea, 190, **k) for n, k in {
        "loss 0.02": dict(eta=0.02), "loss 0.1": HI, "half step": dict(dt=0.025e-6), "pieces 1.7 mm": dict(h_cord=1.7e-3, dt=0.035e-6),
        "limb 36": dict(n_limb=36, dt=0.02e-6), "knob 1.4e7": dict(k_post=1.4e7), "knob 3e7": dict(k_post=3e7), "cam d13": dict(case="d13"),
        "cam E37": dict(case="E37"), "two sides, one limb 5 % softer": dict(nside=2, ei2=0.95), "axle spring 3e7": dict(k_pin=3e7)}.items()}


def main() -> None:
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    with ProcessPoolExecutor(4) as ex:
        for f in as_completed([ex.submit(one, n, k) for n, k in RUNS.items() if n not in db]):
            try:
                n, r = f.result()
            except Exception as e:  # one failed case must not lose the others
                print("FAILED", repr(e), flush=True)
                continue
            db[n] = r
            OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"{n:46s}", {a: (round(max(v)), round(r["t_ms"][a][0], 2)) for a, v in r["peak"].items() if "mean" not in a},
                  f"v {r['bolt_mps']:.2f} x {r['x_max_mm']:.1f} err {r['err_J']:.4f} {r['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
