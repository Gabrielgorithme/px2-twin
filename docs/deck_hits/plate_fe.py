"""DECK-HITS: solid FE (CalculiX, tools/fe) of OutPlateV2 as his CAD has it on 12-27, still pushes of 100 N on the top of its strip. -> plate_fe.json

    python -m docs.deck_hits.plate_fe [scale] [case ...]

down_<x>   100 N down on 3 mm of the strip's top, full 2 mm width, at x.   side_<x>   the same patch, 100 N outward (y).
edge_<x>   100 N down on the outer 0.4 mm of the width only: the string leans on the plate's edge.
The solid is GUIDE-HOLD's (`python -m docs.dryfire.guide_hold.shapes` -> scratch/gh/out.brep, CAD export 12-25): his file has the same SHA-256 in the 12-25 and
12-27 records of data/cad_sync (68751e4c...), and the twin's two meshes of it are the same to the last digit.
Held behind x -184 and ahead of x 7, where the bow's screws clamp it. Simulated, still loads, elastic."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BREP = REPO / "scratch" / "gh" / "out.brep"
DOWN = (-155, -140, -120, -100, -80, -60, -50, -43, -35, -25, -15)
SIDE = (-140, -100, -60, -43, -30)
EDGE = (-100, -43)
REAR, NOSE = (-165.4, 11.5, 19.0), (-12.1, 11.5, 18.9)  # the slot's rear end, and where its front end curves down


def plate(gmsh) -> None:
    gmsh.model.occ.importShapes(str(BREP))


def cases(q: float = 1.0) -> dict:
    from tools import fe

    def near(c, r, h):
        return f"{h * q}+0.25*Max(0, Sqrt((x-({c[0]}))^2+(z-({c[2]}))^2)-{r})"

    def patch(x, y0=10.4):
        return {"box": [[x - 1.5, y0, 22.95], [x + 1.5, 12.6, 23.05]], "normal": [0, 0, 1], "centroid": True}

    base = dict(material="7075-T6", h=3.0, converge=False, geometry={"py": "docs.deck_hits.plate_fe:plate", "args": {}, "cache_tag": "dh1"},
                fix=[fe.fix(fe.box([-270, 10, -12], [-184, 13, 26])), fe.fix(fe.box([7, 10, -12], [15, 13, 26]))])
    strip = f"{0.8 * q}+0.4*Max(0, 18.5-z)"
    c = {}
    for kind, xs, y0, F in (("down", DOWN, 10.4, [0, 0, -100.0]), ("side", SIDE, 10.4, [0, 100.0, 0]), ("edge", EDGE, 12.05, [0, 0, -100.0])):
        for x in xs:
            f = [strip, near(REAR, 2.0, 0.25), near(NOSE, 2.5, 0.35), f"{0.3 * q}+0.3*Max(0, Sqrt((x-({x}))^2+(z-23)^2)-2)"]
            c[f"{kind}_{-x}"] = base | dict(name=f"dh_{kind}_{-x}", fields=f, loads=[fe.force(patch(x, y0), F)])
    return c


def solve(q: float, only: list[str]) -> None:
    from tools import fe

    p = HERE / "plate_fe.json"
    for n, c in cases(q).items():
        if only and n not in only:
            continue
        r = fe.solve(c, where=os.environ.get("DH_FE", "winder"), quiet=True)
        f = r.fields()
        X, U, vm = (np.asarray(f[k], float) for k in ("nodes", "disp", "vm"))
        x = -float(n.split("_")[1])
        near = lambda a, r_: np.hypot(X[:, 0] - a[0], X[:, 2] - a[2]) < r_  # noqa: E731
        ax = 1 if n.startswith("side") else 2
        k = (np.abs(X[:, 0] - x) < 1.2) & (X[:, 2] > 19) & (X[:, 2] < 21)
        rec = dict(fe_key=r.key, nodes=len(X), equilibrium=bool(r.reaction_audit.get("equilibrium_ok", True)), slot_end_MPa=round(float(vm[near(REAR, 2.5)].max()), 1), nose_MPa=round(float(vm[near(NOSE, 4)].max()), 1),
                   under_load_MPa=round(float(vm[(np.abs(X[:, 0] - x) < 4) & (X[:, 2] > 19)].max()), 1), moves_um=round(float(np.abs(U[k, ax]).mean() * 1e3), 1), warnings=[str(w)[:160] for w in r.warnings][:2])
        db = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else dict(label="simulated, still 100 N, elastic; one plate", cad="SliderBody_OutPlateV2.SLDPRT 68751e4c, records 2026-12-25 and 2026-12-27", cases={})
        db["cases"].setdefault(f"mesh {q:g}", {})[n] = rec
        p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(q, n, json.dumps(rec), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    solve(float(a[0]) if a else 1.0, a[1:])
