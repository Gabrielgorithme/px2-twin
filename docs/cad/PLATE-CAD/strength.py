"""PLATE-CAD: strength of the edited CAD itself, notch and pockets together, with GUIDE-GLUE's and MID-WEB's own methods. -> strength/*.json

    python -m docs.cad.PLATE-CAD.strength take <plate.step> <guide.step>      frame B solids, scratch/pc/<name>_<hash>.brep
    python -m docs.cad.PLATE-CAD.strength lugs [mesh scale] [case ...]         guide_glue/fe_lugs.py's cases, 100 N at a time -> strength/fe_lugs.json
    python -m docs.cad.PLATE-CAD.strength web [mesh scale ...]                 mid_web/web.py's cases and its fit -> strength/fe.json, fit_cad.json
    python -m docs.cad.PLATE-CAD.strength loads [workers] [cad | mw]           GUIDE-GLUE's 30 runs replayed at 0.05, 0.10, 0.15 mm play -> strength/loads_<fit>.json

Only the solids differ from those studies: they come out of the CAD's STEP. The strips' front spring is fitted twice, equally well: free (cad: 51.6 N m/rad, web 0.64,
miss 4.1 %) and at MID-WEB's own values (mw: 234 N m/rad, web 0.25, miss 4.7 %): the three still loads do not tell the two apart, so both are replayed.
Typical / 9 in 10 / worst of 30 sets of inputs. Simulated on assumed inputs, elastic."""
from __future__ import annotations

import hashlib
import importlib
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ME = "docs.cad.PLATE-CAD.strength"
src = importlib.import_module("docs.cad.PLATE-CAD.src")
from docs.dryfire.guide_glue import fe_lugs as F  # noqa: E402
from docs.dryfire.guide_glue import loads as L  # noqa: E402
from docs.dryfire.guide_glue import shapes as S  # noqa: E402
from docs.dryfire.mid_web import verdict as V  # noqa: E402
from docs.dryfire.mid_web import web as W  # noqa: E402

REPO = src.REPO
OUT = Path(os.environ.get("PLATE_CAD_OUT", Path(__file__).resolve().parent / "strength"))  # another folder for a trial
KEEP = REPO / "scratch/pc"
X0 = 235.88673  # plate: part y of frame B's x = 0
PLAYS = (0.05, 0.10, 0.15)
AT = {"front": -33.19, "middle": -100.0, "rear": -164.59}  # where web.py's 100 N lands on this plate: middle of the new, longer pocket floors


def _load(gmsh, brep: str) -> None:
    gmsh.model.occ.importShapes(str(KEEP / brep))


def mid(gmsh, brep: str) -> None:
    _load(gmsh, brep)


def guide(gmsh, brep: str) -> None:
    _load(gmsh, brep)


def take(plate: str, bar: str) -> None:
    import gmsh

    KEEP.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    c, s = math.cos(S.TILT), math.sin(S.TILT)
    # guide: underside today (part z -2.68) lies on z_under; x B = part x - 173.10, turned by the guide's slope
    z0 = S.z_under(-173.10) + 2.68 * c
    o = {}
    for n, f, m in (("mid", plate, [0, 1, 0, -X0, 0, 0, -1, 7.5, -1, 0, 0, 0]), ("guide", bar, [c, 0, -s, -173.10, 0, 1, 0, 0, s, 0, c, z0])):
        h = hashlib.sha256(Path(f).read_bytes()).hexdigest()[:12]
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Terminal", 0)
        v = [q for q in gmsh.model.occ.importShapes(str(f), highestDimOnly=True) if q[0] == 3]
        src.place(gmsh.model.occ, v, m)
        gmsh.model.occ.synchronize()
        (one,) = gmsh.model.getEntities(3)
        name = f"{n}_{h}.brep"
        gmsh.write(str(KEEP / name))
        o[n] = dict(brep=name, step_sha256_12=h, volume_mm3=round(gmsh.model.occ.getMass(*one), 3), box=[round(q, 3) for q in gmsh.model.getBoundingBox(*one)])
        gmsh.finalize()
        print(n, o[n], flush=True)
    (OUT / "solids.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


def solids() -> dict:
    return json.loads((OUT / "solids.json").read_text(encoding="utf-8"))


def geometry(n: str) -> dict:
    return {"py": f"{ME}:{n}", "args": {"brep": solids()[n]["brep"]}, "cache_tag": "pc1"}


_lug_cases, _web_cases = F.cases, W.cases


def lug_cases(q: float = 1.0) -> dict:
    return {k: dict(c, geometry=geometry("guide" if k.startswith("guide") else "mid"), name="pc_" + k) for k, c in _lug_cases(q).items() if not k.startswith("today")}


def web_cases(shape: str, k: float = 1.0) -> dict:
    return {n: dict(c, geometry=geometry("mid"), name="pc_web_" + n) for n, c in _web_cases("new", k).items()}


def one(a: tuple) -> tuple:
    from docs.dryfire.guide_hold import hold

    from docs.dryfire.mid_web.loads import Watch
    i, play, front = a
    L.HERE = OUT
    f = np.load(src.RUNS / f"draw_{i:02d}_closed.npz")
    z = {k: v for k, v in f.items() if k in ("rows", "hits")}
    h = hold.Held(hold.Shape(screws=L.LUG_X, lugs=(), deeper=S.DEEPER, front=tuple(front)), screws_play=True)
    K = L.fields(h)
    h.W = Watch(h)
    r = L.replay(h, hold.pushes(z, h), play, K)
    return i, play, {k: float(f"{v:.3g}") for k, v in r.items()}, h.W.hull.round(4).tolist()


def verdict(fit: str, k: str) -> dict:
    """verdict.py reads <HERE>/fe.json, fit_<shape>.json and loads_<shape>.json by one shape name: given a folder with them."""
    d = KEEP / f"verdict_{fit}"
    d.mkdir(exist_ok=True)
    for a, b in ((f"fit_{fit}.json", "fit_cad.json"), (f"hulls_{fit}.json", "loads_cad.json"), ("fe.json", "fe.json")):
        (d / b).write_bytes((OUT / a).read_bytes())
    V.HERE = d
    return V.web("cad", k)


def loads(workers: int, fit: str) -> None:
    # L.field reads <HERE>/fe.json: the lugs' cases go in beside the web's, which have other names
    db = json.loads((OUT / "fe.json").read_text(encoding="utf-8"))
    db["cases"].update(json.loads((OUT / "fe_lugs.json").read_text(encoding="utf-8"))["cases"])
    (OUT / "fe.json").write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    if fit == "mw":
        q = json.loads((REPO / "docs/dryfire/mid_web/fit_new.json").read_text(encoding="utf-8"))
        kt, web = q["turning_spring_Nm_per_rad"], q["web_over_strip_stiffness"]
        q = q | dict(miss=None, front_force_N_moment_Nm={n: W.still(x, kt, web)[2].round(4).tolist() for n, x in AT.items()})
        (OUT / "fit_mw.json").write_text(json.dumps(q, indent=1) + "\n", encoding="utf-8", newline="\n")
    q = json.loads((OUT / f"fit_{fit}.json").read_text(encoding="utf-8"))
    front = (2e8, 2 * q["turning_spring_Nm_per_rad"], q["web_over_strip_stiffness"])
    runs: dict = {p: {} for p in PLAYS}
    hulls: dict = {p: {} for p in PLAYS}
    with ProcessPoolExecutor(workers) as ex:
        for i, p, r, hull in ex.map(one, [(i, p, front) for p in PLAYS for i in range(30)]):
            runs[p][i], hulls[p][i] = r, hull
            print(p, i, r["lug rear, MPa"], r["pocket rear, MPa"], flush=True)
    s = {f"play {p}": {k: [float(f"{np.quantile([r[k] for r in runs[p].values()], a):.3g}") for a in (0.5, 0.9, 1.0)] for k in runs[p][0]} for p in PLAYS}
    case = dict(zip(PLAYS, ("held", "held_play", "today")))  # verdict.py's own three names
    (OUT / f"hulls_{fit}.json").write_text(json.dumps({"label": "force N and moment N m at one strip's front end; held 0.05, held_play 0.10, today 0.15 mm play",
                                                    "runs": {str(i): {case[p]: {"hull_N_Nm": hulls[p][i]} for p in PLAYS} for i in range(30)}}) + "\n", encoding="utf-8", newline="\n")
    v = verdict(fit, "1")
    v07 = verdict(fit, "0.7")
    for p in PLAYS:
        s[f"play {p}"]["web, u"] = {z: r["u"] for z, r in v[case[p]].items()}
        s[f"play {p}"]["web, u, mesh 0.7"] = {z: r["u"] for z, r in v07[case[p]].items()}
        s[f"play {p}"]["web, MPa"] = {z: r["MPa"] for z, r in v[case[p]].items()}
    out = dict(label="simulated on assumed inputs, elastic beams with FE factors on the edited CAD; typical, 9 in 10, worst of 30", front=front, limits_MPa={"6061-T6": 276, "7075-T6": 460},
               web_mesh=v["mesh"], summary=s, runs={str(p): runs[p] for p in PLAYS})
    (OUT / f"loads_{fit}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(s, indent=0))


def main() -> None:
    a = sys.argv[1:]
    F.HERE, F.cases, W.HERE, W.cases, W.AT = OUT, lug_cases, OUT, web_cases, AT
    if a[0] == "take":
        take(*a[1:3])
    elif a[0] == "lugs":
        t, keep = OUT / "fe_lugs.json", OUT / "fe.json"     # fe_lugs.main writes fe.json: kept apart from the web's
        old = keep.read_text(encoding="utf-8") if keep.is_file() else None
        if t.is_file():
            t.replace(keep)
        elif keep.is_file():
            keep.unlink()
        try:
            F.main(a[1:])
        finally:
            if keep.is_file():
                keep.replace(t)
            if old is not None:
                keep.write_text(old, encoding="utf-8", newline="\n")
    elif a[0] == "web":
        W.solve("cad", [float(q) for q in a[1:]] or [1.0])
        W.fit("cad")
    elif a[0] == "fit":
        W.fit("cad")
    elif a[0] == "loads":
        loads(int(a[1]) if a[1:] else 3, a[2] if a[2:] else "cad")


if __name__ == "__main__":
    main()
