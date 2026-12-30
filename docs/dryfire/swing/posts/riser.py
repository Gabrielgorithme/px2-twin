"""POST-SWING: the riser half under each of the limbs' four pushes alone, so that any instant of a dry fire can be added up from them.

    python -m docs.dryfire.swing.posts.riser [a] [b] [c] [d]      a coarse, b fine; c, d the same for the neighbour window's corner; writes riser.json (keys)

Same part, supports and way of loading as docs/cad/CAD-RESYNC-BOW/limb_root_solve.py `riser_case` (his RiserLeft of 12-29, linear, held where body and clamp grip it), but one
push at a time, 1000 N per limb, on one mesh: `along`, `post`, `rear`, `cushion`; `along60`, only to compare: the pin's old share. Mesh set by hand at the four spots that matter instead of by the solver's own search,
so every case has the same mesh sizes there. Simulated.

    python -m docs.dryfire.swing.posts.riser cure R3a R5a R6a R6b R6c R6d ...      -> riser.json "cure" (last letter: the mesh)

The window corner that governs, with a larger fillet: the corner is filled (z 18.2 to 27, the wall's height but for its lowest 1.4 mm) and the window cut again at that radius, tangent to
the same rib and floor; its rim stays sharp instead of rounded 1 mm. R3 is his radius done the same way: compare with that one, not with the CAD's. All four pushes
together, at one pull's peak (AT). A proposal's number, no CAD."""
from __future__ import annotations

import importlib
import json
import math
import sys
from pathlib import Path

from tools import fe

HERE = Path(__file__).resolve().parent
OUT = HERE / "riser.json"
L = importlib.import_module("docs.cad.CAD-RESYNC-BOW.limb_root_solve")
UNIT = 1000.0
SHARE = 0.80     # of the push along that the 10 mm pin takes: 3125 of 3920 N in HOLDER-PINHOLE's solve (friction 509, screws 285). CAD-RESYNC-BOW's 0.60 took friction and screws twice
SPOTS = {"window end": (-285.57, 24.26, 26.01), "10 mm hole": (-330.19, 65.05, 18.41), "10 mm hole, other end": (-330.19, 65.05, 28.39)}
OTHER = {"neighbour window's corner": (-278.4, 23.6, 26.0)}      # across the same neck, in tension; read on meshes c and d, made fine there only (audit, 12-30)
SIZE = {"a": 0.30, "b": 0.18, "c": 0.25, "d": 0.16}
OVER_Z = [{"at": [-278.4, 23.6, z], "r": 2.6} for z in (19.5, 21.5, 23.0, 24.5, 26.0)]
AT = dict(along=2221.0, post=449.0, cushion=591.0, rear=0.0)      # N per limb, the load the cure is solved at: the first reading of the nine-in-ten pull. The model is linear: load.py only takes ratios from it


def case(push: str, mesh: str) -> dict:
    # riser_case reads its loads through J: hand it one push at a time
    L.PIN_SHARE = 0.60 if push == "along60" else SHARE
    real, q = L.J, dict(post=0.0, cushion=0.0, rear=0.0, limb_end=0.0) | {{"along": "limb_end", "along60": "limb_end"}.get(push, push): UNIT}
    L.J = lambda p: {"loads": {"dry": q}} if Path(p).name == "limb_root.json" else real(p)
    try:
        c = L.riser_case("dry")
    finally:
        L.J = real
    keep = [f for f in c["loads"] if max(abs(x) for x in f.get("bearing") or f["force"]) > 1e-9]
    h = SIZE[mesh]
    if mesh in "cd":
        c |= dict(name=f"post_swing_riser_{push}_{mesh}", loads=keep, h=2.0, refine=[q | {"h": h} | ({"r": 1.6} if mesh == "d" else {}) for q in OVER_Z], converge=False)
        c.pop("fields")
        return c
    c |= dict(name="post_swing_riser_" + {"along": "along80", "along60": "along"}.get(push, push) + f"_{mesh}", loads=keep, h=2.0 if mesh == "a" else 1.7,
              refine=[r | {"h": r["h"] * h / 0.30} for r in c["refine"]] + [{"at": list(x), "r": 2.0, "h": h} for x in SPOTS.values()])
    c.pop("fields")
    c["converge"] = False      # one solve per mesh, on the mesh asked for; a against b is the convergence
    return c


def corner_build(gmsh, riser, record, R):
    L.riser_build(gmsh, riser, record)
    o = gmsh.model.occ
    gmsh.option.setNumber("Geometry.ToleranceBoolean", 2e-4)      # the CAD's top face is at 26.99995 to 26.99998, not 27
    body = [v for v in gmsh.model.getEntities(3)]
    y0, (x1, y1), (x2, y2) = 22.65, (-301.8302, 61.8731), (-285.51165, 26.9191)      # window's floor; two points of the rib's wall, read off the CAD
    n = math.hypot(x2 - x1, y2 - y1)
    up = ((x1 - x2) / n, (y1 - y2) / n)      # along the rib, away from the corner
    out = (-up[1], up[0]) if -up[1] > 0 else (up[1], -up[0])      # into the rib
    v = (x2 + (y0 - y2) / up[1] * up[0], y0)      # where wall and floor would meet
    half = math.acos(-up[0]) / 2
    at = lambda s, t: (v[0] + s * up[0] + t * out[0], v[1] + s * up[1] + t * out[1])  # noqa: E731

    def prism(pts, arc=None):
        p = [o.addPoint(*q, 18.2) for q in pts]
        lines = [o.addLine(p[i], p[(i + 1) % len(p)]) if i != arc else o.addCircleArc(p[i], o.addPoint(*centre, 18.2), p[(i + 1) % len(p)]) for i in range(len(p))]
        return [e for e in o.extrude([(2, o.addPlaneSurface([o.addCurveLoop(lines)]))], 0, 0, 26.99998 - 18.2) if e[0] == 3]
    far, d = 14.0, R / math.tan(half)
    centre = (v[0] - d, y0 + R)
    fill = prism([(v[0] - far, 20.9), (v[0] + 0.8, 20.9), at(0.6, 1.6), at(far, 1.6), at(far, 0), (v[0] - far, y0)])
    fill, _ = o.cut(fill, [(3, o.addCylinder(-310, 17.65, 17.0, 40, 0, 0, 6.0))])      # the riser's round clearance for the body, through three points of its edge; its 1 mm edge break is filled here
    body, _ = o.fuse(body, fill)
    cut = prism([(v[0] - far - 0.5, y0), (v[0] - d, y0), at(d, 0), at(far + 0.5, 0)], arc=1)
    assert abs(o.getMass(*body[0]) - 34400) > 300      # the fill took (it is lost without a word when it touches the clearance by a hair)
    body, _ = o.cut(body, cut)
    o.synchronize()
    vol = [e for e in gmsh.model.getEntities(3)]
    assert len(vol) == 1, vol
    print("corner", R, "volume", round(o.getMass(*vol[0]), 1), "mm3", flush=True)


def cure(name: str) -> dict:
    R, mesh, q = float(name[1:-1]), name[-1], AT
    L.PIN_SHARE = SHARE
    real = L.J
    L.J = lambda p: {"loads": {"dry": dict(post=q["post"], cushion=q["cushion"], rear=q["rear"], limb_end=q["along"])}} if Path(p).name == "limb_root.json" else real(p)
    try:
        c = L.riser_case("dry")
    finally:
        L.J = real
    c.pop("fields")
    h = SIZE[mesh]
    c |= dict(name=f"post_swing_riser_corner_{name}", h=2.0 if mesh == "a" else 1.7, converge=False, refine=[{"at": [-286.5, 24.8, z], "r": 3.5, "h": h} for z in (19.5, 22.0, 24.5, 26.5)],
              geometry={"py": "docs.dryfire.swing.posts.riser:corner_build", "args": {"riser": L.STEP["riser"], "record": L.RECORD, "R": R}, "cache_tag": "c5"},
              peak_in={"box": [[-297.0, 21.0, 18.3], [-280.0, 38.0, 27.1]]})
    if mesh in "cd":      # the neighbour's corner; 0.6 mm on the new arc
        c |= dict(h=2.0, refine=[q | {"h": h} | ({"r": 1.6} if mesh == "d" else {}) for q in OVER_Z] + [{"at": [-287.0, 25.0, 23.0], "r": 5.5, "h": 0.6}], peak_in={"box": [[-282.5, 21.0, 18.3], [-272.0, 32.0, 27.1]]})
    if mesh == "b":      # finer only round the two places the coarse mesh of R6 names: the new arc's middle, and its end at the rim
        c |= dict(h=2.0, refine=[{"at": [-287.9, 25.35, z], "r": 1.8, "h": 0.2} for z in (20.5, 23.0, 25.5)] + [{"at": [-285.82, 28.42, 27.0], "r": 1.5, "h": 0.2}, {"at": [-286.5, 24.8, 23.0], "r": 5.5, "h": 0.6}])
    return c


if __name__ == "__main__":
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated; 1000 N per limb, one push at a time"}
    if sys.argv[1:2] == ["cure"]:
        for n in sys.argv[2:]:
            r = fe.solve(cure(n), timeout_s=3600)
            db.setdefault("cure", {})[n] = dict(key=r.key, nodes=r["n_nodes"], peak_vm_MPa=round(r.peak_vm, 1), peak_at=[round(x, 2) for x in r.peak_at], h_at_peak=round(r["h_at_peak"], 3), warnings=[w[:300] for w in r.get("warnings") or []])
            OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print(n, db["cure"][n], flush=True)
        sys.exit()
    for m in sys.argv[1:] or ["a", "b"]:
        for p in ("along", "post", "rear", "cushion", *(["along60"] if m in "ab" else [])):
            r = fe.solve(case(p, m), timeout_s=3600)
            db[f"{p}_{m}"] = dict(key=r.key, nodes=r["n_nodes"], peak_vm_MPa=round(r.peak_vm, 2), peak_at=[round(x, 2) for x in r.peak_at], equilibrium=(r.get("reaction_audit") or {}).get("equilibrium_ok"), warnings=[w[:200] for w in r.get("warnings") or []])
            OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print(p, m, db[f"{p}_{m}"], flush=True)
