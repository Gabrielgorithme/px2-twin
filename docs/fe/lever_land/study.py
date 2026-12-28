"""LEVER-LAND: the landing over energies, inputs and cures. python docs/fe/lever_land/study.py  -> study.json   (simulated, flat transient model of land.py)

Peaks are read over the first upswing of the body's front (4 ms from the folded place), without damping unless said."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import land as A  # noqa: E402
import layers as L  # noqa: E402

OUT = HERE / "study.json"


def round_ends(gmsh, v):
    """outer plate: a round of R2.9 at the upper slot's rear end instead of R2.05"""
    c = gmsh.model.occ.addCylinder(-164.6, 5, 17.0, 0, 15, 0, 2.9)
    return gmsh.model.occ.cut(v, [(3, c)])[0]


def bodies():
    yield "today", {}, [dict(energy=e) for e in (1.25, 1.02, 1.484, 1.714, 0.5, 0.25, 0.1)] + [
        dict(energy=1.25, kc=60e3), dict(energy=1.25, kc=600e3), dict(energy=1.25, zeta=0.02), dict(energy=1.25, over=0.30), dict(energy=1.25, over=0.60),
        dict(energy=1.25, pad=dict(t=1.0, k=1000.0, loss=0.3)), dict(energy=1.25, pad=dict(t=1.0, k=400.0, loss=1.0)), dict(energy=1.25, pad=dict(t=1.0, k=3000.0, loss=3.0))]
    one = [dict(energy=1.25)]
    yield "no guide", dict(guide=False), one
    yield "carriage and mid arm half as heavy", dict(riders={k: g / 2 for k, g in A.RIDERS.items()}), one
    yield "carriage and mid arm 1.5 x as heavy", dict(riders={k: g * 1.5 for k, g in A.RIDERS.items()}), one
    yield "rear held at the two front holes only", dict(rear_hold=A.REAR[2:]), one
    yield "cure: outer plates 3 mm instead of 2", dict(thick=dict(out=3.0)), one
    yield "cure: rounder slot end in the outer plate", dict(edit=round_ends), one


def main():
    res = dict(label="simulated, plane-stress transient model, one density; MPa", limits=dict(yield_=A.YIELD, fatigue=A.FATIGUE, target_u=0.85), rows=[])
    if OUT.exists():                                                         # rows already there are kept: delete study.json to run them again
        res = json.loads(OUT.read_text(encoding="utf-8"))
    done = [(r["body"], r["landing"]) for r in res["rows"]]
    for tag, kw, lands in bodies():
        lands = [c for c in lands if (tag, c) not in done]
        if not lands:
            continue
        kw = dict(kw)
        e = kw.pop("edit", None)
        if e:
            kw["meshes"] = {"out": L.mesh(L.OUT, 11.5, fine=0.35, edit=e)}
        B = A.body(**kw)
        Sm = {k: A.stress_modes(B, k) for k in ("mid", "out")}
        i = B["touch"]["mid"][0][-20]
        st = float(A.static(B, {"mid": 60.0, "out": 40.0})[2 * i + 1])
        for c in lands:
            o = A.land(B, T=4e-3, **c)
            p = A.peaks(B, o, Sm)
            w = max(p, key=lambda k: p[k][0])
            res["rows"].append(dict(body=tag, landing=c, worst=[w, *p[w]], u_yield=round(p[w][0] / A.YIELD, 2), u_fatigue=round(p[w][0] / A.FATIGUE, 2),
                                    force_N=dict(zip(("chain", "mid plate", "outer plate"), o["F"].max(0).round().tolist())), front_rises_mm=round(float((o["q"] @ B["P"][2 * i + 1]).max()), 2),
                                    energy_mJ=dict(start=round(o["energy_start"]), end_body=round(o["energy_end"][0]), end_lever=round(o["energy_end"][1])), static_mm_per_100N=round(st, 2),
                                    f_Hz=np.sqrt(B["w2"][:4]).__truediv__(2 * np.pi).round().tolist(), zones=p))
            print(tag, c, res["rows"][-1]["worst"], res["rows"][-1]["u_yield"], res["rows"][-1]["front_rises_mm"], flush=True)
            OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
