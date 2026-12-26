"""GUIDE-GLUE: solid FE (CalculiX, tools/fe) of the closed lug pockets and of the guide's lugs, 100 N at a time. -> fe.json

    python -m docs.dryfire.guide_glue.fe_lugs [mesh scale] [case ...]

One MidPlateV2, held as GUIDE-HOLD's plate_fe.py:
middle       100 N down on the strip's top at x -100 (the strip bent as a whole; no lug load)
up_/down_    100 N of one lug up on the roof, or down on the floor, of the rear or front pocket, over the lug's 0.4 mm of seat
today_*      the same on today's open pockets (floor flats 0.6 mm long)
The guide, pushed at mid span with 100 N, held at its lugs: guide_down (its undersides) and guide_up (its tops); two lugs share a pair's load.
Simulated, still loads, elastic."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.guide_glue import shapes as S
from tools import fe

HERE = Path(__file__).resolve().parent
M = "docs.dryfire.guide_glue.shapes:"
HOLD = [fe.fix(fe.box([-270, 3, -12], [-184, 13, 26])), fe.fix(fe.box([8, 3, -12], [15, 13, 26]))]
ZONE = {"rear": ([-171.5, 3.4, 19.0], [-158.5, 7.6, 23.1]), "front": ([-40, 3.4, 19.0], [-26.5, 7.6, 23.1]), "slot's rear end": ([-183, 3, 17], [-175, 8, 23.6]), "web": ([-12, 6, 8], [7, 8, 23.6])}


def near(a, b, z, h, g=0.35, d=0.8):
    """Fine round a lug's outline in x-z."""
    x, l = (a + b) / 2, (b - a) / 2
    return f"{h}+{g}*Max(0, Sqrt(Max(0,Abs(x-({x}))-{l})^2+Max(0,Abs(z-{z})-{d})^2+Max(0,y-4.1)^2)-0.3)"


def cases(q: float = 1.0) -> dict:
    old = {"rear": (-168.628, -165.578), "front": (-37.2, -34.15)}
    c = {}
    for tag, new, lugs in (("", True, S.LUGS), ("today_", False, old)):
        f = [near(a, b, 21.2, 0.2 * q) for a, b in lugs.values()] + [f"{0.6 * q}+0.3*Max(0, Sqrt((x+179.6)^2+(z-19)^2)-2.5)", f"{0.9 * q}+0.25*Max(0, Abs(x+5)-9)+0.25*Max(0, 9-z)"]
        base = dict(geometry={"py": M + "mid", "args": {"new": new}, "cache_tag": "gg1"}, material="7075-T6", fix=HOLD, h=3.0, fields=f)
        c[tag + "middle"] = base | dict(loads=[fe.force({"box": [[-104, 3.4, 22.9], [-96, 7.6, 23.1]], "normal": [0, 0, 1], "centroid": True}, [0, 0, -100.0])])
        for n, (a, b) in lugs.items():
            k = 0.9 if new else 1.25
            zf = (S.z_under(a) + S.z_under(b)) / 2 - (S.DEEPER if new else 0)
            c[f"{tag}down_{n}"] = base | dict(loads=[fe.force({"box": [[a + k, 3.49, zf - 0.05], [b - k, 3.9, zf + 0.05]], "normal": [0, 0, 1], "tol": 0.1, "centroid": True}, [0, 0, -100.0])])
            if new:
                c[f"up_{n}"] = base | dict(loads=[fe.force({"box": [[a + k, 3.49, S.ROOF - 0.05], [b - k, 3.9, S.ROOF + 0.05]], "normal": [0, 0, -1], "tol": 0.1, "centroid": True}, [0, 0, 100.0])])
    f = [f"{0.25 * q}+0.5*Max(0, Sqrt(Max(0,Abs(x-({(a + b) / 2}))-4.6)^2+Max(0, 3.0-Abs(y))^2)-0.3)" for a, b in S.LUGS.values()]
    for n, z0, nz, F in (("guide_down", None, -1, -100.0), ("guide_up", S.LUG_TOP, 1, 100.0)):
        fix = [fe.fix({"box": [[a + 0.8, y0, (z0 or S.z_under(a) - S.DEEPER) - 0.06], [b - 0.8, y1, (z0 or S.z_under(b) - S.DEEPER) + 0.06]], "normal": [0, 0, nz], "tol": 0.1, "centroid": True}, "yz" if i else "xyz")
               for i, (a, b) in enumerate(S.LUGS.values()) for y0, y1 in ((3.5, 4.0), (-4.0, -3.5))]  # only what lies over the plate
        c[n] = dict(geometry={"py": M + "guide", "args": {"new": True}, "cache_tag": "gg1"}, material="6061-T6", h=2.0, fields=["0.9"] + f, fix=fix,
                    loads=[fe.force({"box": [[-102, -3.5, 23.3], [-96, 3.5, 23.7]], "normal": [0, 0, 1], "tol": 0.3, "centroid": True}, [0, 0, F])])
    for k, v in c.items():
        z = "front" if "front" in k else "rear"
        v["peak_in"] = {"box": [[-40, -4, 19], [-26.5, 4, 24]]} if k.startswith("guide") else {"box": list(ZONE[z])}
    return {k: dict(v, name="gg_" + k) for k, v in c.items()}


def main(argv: list[str]) -> None:
    q = float(argv[0]) if argv else 1.0
    p = HERE / "fe.json"
    db = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else dict(label="simulated, 100 N still, elastic; von Mises MPa", cases={})
    for n, c in cases(q).items():
        if argv[1:] and n not in argv[1:]:
            continue
        r = fe.solve(c)
        f = r.fields()
        X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
        rec = dict(mesh_scale=q, fe_key=r.key, nodes=len(X), equilibrium=bool(r.reaction_audit.get("equilibrium_ok", True)) if isinstance(r.reaction_audit, dict) else None, warnings=[str(w)[:160] for w in r.warnings][:3], spots={})
        zones = ZONE if not n.startswith("guide") else {"rear": ([-171, -4, 19], [-158, 4, 24]), "front": ([-40, -4, 19], [-26.5, 4, 24]), "middle": ([-120, -4, 19], [-80, 4, 24])}
        for z, (lo, hi) in zones.items():
            k = np.all((X > lo) & (X < hi), axis=1)
            i = np.flatnonzero(k)[vm[k].argmax()]
            rec["spots"][z] = dict(MPa=round(float(vm[i]), 1), at=X[i].round(2).tolist(), next_99_9=round(float(np.quantile(vm[k], 0.999)), 1))
        db["cases"][n if q == 1.0 else f"{n}, mesh {q}"] = rec
        print(n, json.dumps(rec), flush=True)
        p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
