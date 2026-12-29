"""SHOT-SWING: crowds of ordinary shots and of dry fires on the bow of 12-29, read swing by swing. One record per run in runs.json (a record there is not run again).

    python -m docs.dryfire.swing.shot.study 190 | light | 250 | 400 | dry | 190stiff | lightstiff ... [workers]

STRING-SWING's model (docs/dryfire/swing/model.py: string free to climb, bolt guide and deck in its way, air) and its spread of inputs (study.py
SPAN, 30 sets, fixed seed), with the bolt pushed as STRING-FRONT did and the limb tips of 12-29 (docs/cad/CAD-RESYNC-BOW/shot.py `tip`).
Groups: a bolt weight; `light`: 154 to 158 gr, drawn too. Cord in a shot: EA 170 to 313 kN drawn too (SHOT-CORD: likely 170 to 250, stiffest 313);
`stiff`: the same sets at 313 kN. `again`: `again()` below. Dry fire: 313 kN, rule 28's. Limb E 37 GPa.
Needs scratch/settle as docs/dryfire/settle/study.py says. Per side, N, ms. Simulated on assumed inputs; no shot or dry fire has been measured."""
from __future__ import annotations

import importlib.util
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.swing import study as W  # puts numba on the path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = HERE / "runs.json"
S = W.S
SCR = S.SCR / "shot_swing"
BOLTS = {"190": (190, 190), "light": (154, 158), "250": (250, 250), "400": (400, 400), "170": (170, 170), "dry": None}
T_MS = dict(shot=50.0, dry=60.0)
COL = dict(cable=7, cable_cam=8, string_nock=9, string=10, axle=11, limb_end=12)      # columns of the model's history, one side


def draws(group: str, n: int = 30) -> dict[str, dict]:
    stiff = group.endswith("stiff")
    bolt = BOLTS[group.removesuffix("stiff")]
    span = W.SPAN | ({} if bolt is None else dict(ea=(170e3, 313e3), gr=bolt))
    rng = np.random.default_rng(1229)
    u = {k: (rng.permutation(n) + rng.random(n)) / n for k in span}
    out = {}
    for i in range(n):
        kw = {k: float(a * (b / a) ** u[k][i] if k in (*W.LOG, "ea") else a + (b - a) * u[k][i]) for k, (a, b) in span.items()}
        gr = kw.pop("gr", None)
        if gr:
            kw["bolt_kg"] = gr * S.GRAIN
        if stiff or not gr:
            kw["ea"] = 313e3
        out[f"{group} {i:02d}"] = S.BEST | W.WIDE | kw
    return out


def again(group: str, sets: int = 5) -> dict[str, dict]:
    """The sets whose one shot pulled hardest (load.py `one_pull_N`), shot six more times each with the string 0.01 to 0.03 mm higher or lower at the nut, a
    change nobody could measure: how much of a hard shot is that bow, how much is chance."""
    sw = json.loads((HERE / "swings.json").read_text(encoding="utf-8"))
    d = draws(group)
    top = sorted((n for n in d if n in sw), key=lambda n: -sw[n]["one_pull_N"])[:sets]
    return {f"{n} again {1e6 * z:+.0f}": d[n] | dict(z_nut=d[n]["z_nut"] + z) for n in top for z in (-3e-5, -2e-5, -1e-5, 1e-5, 2e-5, 3e-5)}


def case(new: bool = True):
    """The bow with the tips of 12-29 (docs/limbclamp_one/shot.py `run`, weights by CAD-RESYNC-BOW's `tip`)."""
    sp = importlib.util.spec_from_file_location("resync_shot", REPO / "docs/cad/CAD-RESYNC-BOW/shot.py")
    R = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(R)
    c = S.case("t5")
    su, a, z = c["ft"]["setup"], R.tip(new), R.tip(False)
    b = su.family.bodies
    b["tip_rest_com_m"] = np.array(b["tip_rest_com_m"]) + (a["com"] - z["com"]) * 1e-3
    b["tip_rest_kg"] = a["g"] * 1e-3
    vv = su.mass_model.v
    k2 = math.sqrt(float(vv("tip_rest_radius_of_gyration"))**2 - z["k"]**2 + a["k"]**2)

    class MM:
        v = staticmethod(lambda n: k2 if n == "tip_rest_radius_of_gyration" else vv(n))
    object.__setattr__(su, "mass_model", MM)
    return c, a["g"]


def turns(x: np.ndarray, least: float) -> list[int]:
    """Indices of the turning points of x, swings under `least` left out."""
    out, lo, hi = [0], 0, 0
    way = 0
    for i in range(1, len(x)):
        if x[i] > x[hi]:
            hi = i
        if x[i] < x[lo]:
            lo = i
        if way >= 0 and x[hi] - x[i] > least:
            out.append(hi)
            way, lo, hi = -1, i, i
        elif way <= 0 and x[i] - x[lo] > least:
            out.append(lo)
            way, lo, hi = 1, i, i
    out.append(len(x) - 1)
    return sorted(set(out))


def one(name: str, kw: dict, t_ms: float | None = None) -> tuple[str, dict]:
    from docs.dryfire.swing.model import Swing, SwingBow

    t0 = time.time()
    c, tip_g = case()
    b = SwingBow(c["ft"], Swing(**kw))
    r = b.run3(b.solve(b.guess(), b.held_nut()), t_ms or T_MS["shot" if kw.get("bolt_kg") else "dry"])
    bad = np.flatnonzero(~(r["err"] < 0.01 * r["E0"]))      # nothing after the energy balance breaks counts
    n = max(int(bad[0]) - 10, 0) if len(bad) else len(r["err"])
    h, t = r["h"][:n], r["h"][:n, 0] * 1e3
    if n < 12_000 or b.res > 1.0:
        raise RuntimeError(f"{name}: rejected, energy balance lost at {n / 1000:.1f} ms, static residual {b.res:.3g} N")
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SCR / (W.slug(name) + ".npz"), h=h[:, [0, 6, *COL.values()]].astype(np.float32), x=r["g"][:n, 9].astype(np.float32))
    v = float(h[:, 6].max())
    rec = dict(inputs=kw, tip_g=round(tip_g, 2), valid_to_ms=round(float(t[-1]), 1), err_J=float(r["err"][:n].max()), E0_J=r["E0"], static_residual_N=b.res, bolt_mps=round(v, 2),
               bolt_J=round(0.5 * kw.get("bolt_kg", 0) * v * v, 2), latched={k: round(float(h[0, j]), 1) for k, j in COL.items()},
               peak={k: [round(float(h[:, j].max()), 1), round(float(t[h[:, j].argmax()]), 2)] for k, j in COL.items()}, seconds=round(time.time() - t0))
    return name, json.loads(json.dumps(rec, default=float))


def main(a: list[str]) -> None:
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated on assumed inputs; per side; N, ms; limb E 37 GPa"}
    nw = int(a.pop()) if a[-1].isdigit() and int(a[-1]) < 9 else 4
    todo = [(n, k) for q in a for n, k in (again(q[:-5]) if q.endswith("again") else draws(q)).items() if n not in db]
    with ProcessPoolExecutor(nw) as ex:
        for f in as_completed([ex.submit(one, *j) for j in todo]):
            if f.exception():      # one refused run must not lose the others
                print("FAILED", f.exception(), flush=True)
                db["refused"] = sorted({*db.get("refused", []), str(f.exception())})
            else:
                n, r = f.result()
                db[n] = r
                print(f"{n:14s} string {r['peak']['string']} axle {r['peak']['axle']} limb end {r['peak']['limb_end']} {r['bolt_mps']} m/s err {r['err_J']:.3f} to {r['valid_to_ms']} ms {r['seconds']}s", flush=True)
            OUT.write_text(json.dumps(db) .replace('}, "', '},\n "') + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
