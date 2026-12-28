"""STRING-FRONT: shots with a bolt, the bolt guide and the deck in the string's way. One record per run in runs.json (a record there is not run again).

    python -m docs.string_front.study check             no contact, no air, level string: must repeat docs/limbclamp_one/shot.json
    python -m docs.string_front.study shots | e35 | draws | inputs [workers]
    python -m docs.string_front.study table

shots   154, 190, 250, 400 gr and 186 to 194 gr, today's limb clamp (old) and LIMBCLAMP-ONE's (new), contact on, 80 ms.
draws   190 gr, 18 sets of inputs over STRING-SWING's ranges and the shot's cord stiffness, the two clamps by turns: the later swings are chaotic, one run is chance.
inputs  one input at a time.
e35     `shots` with the limb at 35 GPa on the same strings; everything else here is the design case, 37.
Model: docs/dryfire/swing/model.py (his string free to climb) with the bolt; tip weights as docs/limbclamp_one/shot.py. The guide and the plates are cut from the CAD export
of 12-27 (R20 at the slope's foot), read from data/meshes, or from scratch/px2_2026-12-27.glb while that set is not on main.
Needs scratch/settle as docs/dryfire/settle/study.py says. Forces on the whole guide (both sides), N, mm, ms. Simulated on assumed inputs."""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.swing import study as W  # puts numba on the path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = HERE / "runs.json"
S = W.S
SCR = S.SCR / "string_front"
SET = "px2_2026-12-27"
G = S.GRAIN
SHOT = S.BEST | dict(ea=S.EA_SHOT)
FLAT = W.OFF | dict(cd=0.0, g=0.0, z_nut=25.51e-3)
T_MS = 80.0
SPAN = W.SPAN | dict(ea=(159e3, 270e3))  # the shot's cord: BOLT-GUIDE-REAL's range about 222.5 kN


def draws(n: int = 18) -> dict:
    rng = np.random.default_rng(1228)
    u = {k: (rng.permutation(n) + rng.random(n)) / n for k in SPAN}
    out = {}
    for i in range(n):
        kw = {k: float(a * (b / a) ** u[k][i] if k in W.LOG else a + (b - a) * u[k][i]) for k, (a, b) in SPAN.items()}
        out[f"draw {i:02d}, 190 gr {('old', 'new')[i % 2]}"] = SHOT | W.WIDE | kw | dict(bolt_kg=190 * G)
    return out


GROUPS = {
    "check": {f"check {g} gr {t}": SHOT | FLAT | dict(bolt_kg=g * G) for g in (190, 400) for t in ("old", "new")},
    "shots": {f"{g} gr {t}": SHOT | dict(bolt_kg=g * G) for g in (154, 190, 250, 400, 186, 188, 192, 194) for t in ("old", "new")},
    "e35": {f"{g} gr E35 {t}": SHOT | dict(bolt_kg=g * G) for g in (154, 190, 250, 400, 186, 188, 192, 194) for t in ("old", "new")},
    "draws": draws(),
    "inputs": {f"190 gr, {n} new": SHOT | dict(bolt_kg=190 * G) | k for n, k in {
        "no contact": W.OFF, "wall 1e5": dict(k_wall=1e5), "wall 1e7": dict(k_wall=1e7), "string at the CAD sketch's height": dict(z_nut=25.389e-3, z_cam=25.389e-3)}.items()},
}


def glb() -> Path:
    p = REPO / "data/meshes" / SET / "px2.glb"
    return p if p.is_file() else REPO / "scratch" / f"{SET}.glb"


def outlines() -> dict:
    """model.signed_distance's grids, on the 12-27 export. Kept in scratch."""
    from docs.dryfire.swing import model as M

    keep = S.SCR / f"distance_{SET}.npz"
    if not keep.exists():
        import shapely
        import trimesh
        from scipy.spatial import cKDTree

        from px2_twin import cad_outline as co

        sc = trimesh.load(glb(), force="scene")
        x, z = np.arange(-200e-3, 25e-3, M.GRID), np.arange(5e-3, 45e-3, M.GRID)
        X, Z = (a.ravel() for a in np.meshgrid(x, z, indexing="ij"))
        out = []
        for part in (M.GUIDE, M.DECK):
            ps = []
            for n in part:
                T, g = sc.graph[n]
                m = sc.geometry[g].copy()
                m.apply_transform(T)
                ps.append(shapely.Polygon(co.outline_of(co._project_y(m.vertices, m.faces)) * 1e-3).buffer(0))
            g = shapely.union_all(ps)
            edge = np.vstack([shapely.get_coordinates(b.segmentize(1e-5)) for b in shapely.get_parts(g.boundary)])
            shapely.prepare(g)
            d = cKDTree(edge).query(np.c_[X, Z], workers=2)[0]
            d[shapely.contains_xy(g, X, Z)] *= -1.0
            out.append(d.reshape(len(x), len(z)))
        np.savez(keep, d=np.stack(out), x0=x[0], z0=z[0])
    k = np.load(keep)
    return dict(d=k["d"], x0=float(k["x0"]), z0=float(k["z0"]))


def case(new: bool, e_gpa: float = 37.0):
    """The bow with its limb tips as they are, or with LIMBCLAMP-ONE's clamp (docs/limbclamp_one/shot.py `run`)."""
    from docs.limbclamp_one.shot import tip

    c = S.case("t5")
    su, a, z = c["ft"]["setup"], tip(new), tip(False)
    c["ft"]["limb"]["ei"] *= e_gpa / 37.0  # case t5 is at 37: 2 limbs x 291.1 mm4
    b = su.family.bodies
    b["tip_rest_com_m"] = np.array(b["tip_rest_com_m"]) + (a["com"] - z["com"]) * 1e-3
    b["tip_rest_kg"] = a["g"] * 1e-3
    if new:
        vv = su.mass_model.v
        k2 = math.sqrt(float(vv("tip_rest_radius_of_gyration"))**2 - z["k"]**2 + a["k"]**2)

        class MM:
            v = staticmethod(lambda n: k2 if n == "tip_rest_radius_of_gyration" else vv(n))
        object.__setattr__(su, "mass_model", MM)
    return c


def swings(t, x, z, pull) -> list[dict]:
    """Every time the string's middle comes forward past x -34: its furthest place, height, and pull there; 1 ms apart at least."""
    out = []
    for i in np.flatnonzero((x[1:-1] >= x[:-2]) & (x[1:-1] > x[2:]) & (x[1:-1] > -34)) + 1:
        r = dict(t_ms=round(float(t[i]), 2), x_mm=round(float(x[i]), 2), z_mm=round(float(z[i]), 2), pull_N=round(float(pull[i])))
        if out and r["t_ms"] - out[-1]["t_ms"] < 1.0:
            if r["x_mm"] > out[-1]["x_mm"]:
                out[-1] = r
        else:
            out.append(r)
    return out


def touches(t, g) -> list[dict]:
    """Every separate touch of the guide (over 1 N, more than 0.1 ms apart), in order."""
    on = np.flatnonzero(g[:, 2] > 1.0)
    out = []
    for w in np.split(on, np.flatnonzero(np.diff(on) > 100) + 1) if len(on) else []:
        a, b, i = w[0], w[-1] + 1, w[0] + int(g[w[0]:w[-1] + 1, 2].argmax())
        i0 = max(a - 10, 0)
        out.append(dict(t_ms=round(float(t[a]), 2), x_mm=round(float(g[i, 9] * 1e3), 1), z_mm=round(float(g[i, 10] * 1e3), 2), speed_mps=round(float((g[a, 9] - g[i0, 9]) / max((t[a] - t[i0]) * 1e-3, 1e-9)), 1),
                        push_N=round(float(g[i, 2]), 1), down_N=round(float(g[a:b, 1].max()), 1), forward_N=round(float(-g[a:b, 0].min()), 1),
                        lasts_ms=round(float(t[b - 1] - t[a]), 3)))
    return out


def one(name: str, kw: dict, t_ms: float = T_MS) -> tuple[str, dict]:
    from docs.dryfire.swing import model as M

    t0 = time.time()
    M._SD.update(outlines())
    c = case(name.endswith("new"), 35.0 if "E35" in name else 37.0)
    b = M.SwingBow(c["ft"], M.Swing(**kw))
    r = b.run3(b.solve(b.guess(), b.held_nut()), t_ms)
    bad = np.flatnonzero(~(r["err"] < 0.01 * r["E0"]))
    n = max(int(bad[0]) - 10, 0) if len(bad) else len(r["err"])
    h, g = r["h"][:n], r["g"][:n]
    t, v = h[:, 0] * 1e3, float(h[:, 6].max())
    H = r["hits"][:n]
    rows = np.flatnonzero(H[:, :, 2].any(1))
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SCR / (W.slug(name) + ".npz"), h=h[:, [0, 6, 9, 10, 15]].astype(np.float32), g=g[:, :11].astype(np.float32), rows=rows, hits=H[rows])
    rec = dict(inputs=kw, valid_to_ms=round(float(t[-1]), 1), err_J=float(r["err"][:n].max()), static_residual_N=b.res, bolt_mps=round(v, 2), bolt_J=round(0.5 * kw["bolt_kg"] * v * v, 2),
               furthest_x_mm=round(float(g[:, 9].max() * 1e3), 2), furthest_x_first_20ms_mm=round(float(g[:20000, 9].max() * 1e3), 2),
               swings=swings(t, g[:, 9] * 1e3, g[:, 10] * 1e3, h[:, 9]), guide=touches(t, g), deck_push_N=round(float(g[:, 6].max()), 1), seconds=round(time.time() - t0))
    return name, json.loads(json.dumps(rec, default=float))


def table() -> None:
    """The handoff's table, from runs.json. Slope: touches ahead of x -29."""
    db = {n: r for n, r in json.loads(OUT.read_text(encoding="utf-8")).items() if isinstance(r, dict) and not n.startswith("check")}
    near = ("186", "188", "190", "192", "194")
    rows = [(f"{g} gr, E {e}, {t}", [r for n, r in db.items() if n.endswith(t) and "," not in n and ("E35" in n) == (e == 35) and (n[:3] in near if g == "186-194" else n.startswith(g))])
            for g in ("154", "186-194", "250", "400") for e in (37, 35) for t in ("old", "new")] + [("draws, 190 gr, E 37", [r for n, r in db.items() if n.startswith("draw")])]
    span = lambda v: f"{min(v):.4g} to {max(v):.4g}" if len(set(v)) > 1 else f"{v[0]:.4g}"  # noqa: E731
    print("case | runs | first swing, x | furthest, x | touches | hardest N | on the slope: runs, touches, hardest N")
    for n, rs in rows:
        first = [max([s["x_mm"] for s in r["swings"] if s["t_ms"] < 11], default=-34.0) for r in rs]
        on = [[q["push_N"] for q in r["guide"] if q["x_mm"] > -29] for r in rs]
        print(" | ".join((n, str(len(rs)), span(first), span([r["furthest_x_mm"] for r in rs]), span([len(r["guide"]) for r in rs]), span([max(q["push_N"] for q in r["guide"]) for r in rs]),
                          f"{sum(bool(o) for o in on)}, {span([len(o) for o in on])}, {max(max(o, default=0) for o in on):.0f}")))


def main(a: list[str]) -> None:
    if a == ["table"]:
        return table()
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated on assumed inputs; mm, ms, N on the whole guide, both sides"}
    outlines()
    nw = int(a.pop()) if a[-1].isdigit() else 3
    todo = {n: k for q in a for n, k in GROUPS[q].items() if n not in db}
    with ProcessPoolExecutor(nw) as ex:
        for f in as_completed([ex.submit(one, n, k, 20.0 if n.startswith("check") else T_MS) for n, k in todo.items()]):
            n, r = f.result()
            db[n] = r
            OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"{n:28s} {r['bolt_mps']} m/s x {r['furthest_x_mm']} touches {len(r['guide'])} most {max([q['push_N'] for q in r['guide']], default=0)} N deck {r['deck_push_N']} ok to {r['valid_to_ms']} {r['seconds']}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
