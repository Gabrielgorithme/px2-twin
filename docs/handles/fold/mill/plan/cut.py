"""HANDLE-MILL-PLAN: can his own cutters make the final grip halves in two clampings? Two methods on the same solids (halves.py) -> cut.json. simulated, 0.2 mm grid.
reach   bones_1/reach.py's height maps, both halves, walnut in, with his cutters: 4 mm flat and corner R0.5 (12 mm flutes, plain 4 mm shank: above the flutes nothing nearer than 0.1 to a wall),
        3 mm flat (9 mm flutes) and 3 mm ball (21 mm reach) on a 4 mm shank. 1 mm ball (10 reach) for the knurl. No 2 mm or 4 mm ball. ER11 nut 19 mm across (assumed).
job     the shared cut checker replays both clampings of one half move by move: stock, holder, and on the left half its three steel screw heads standing under the skin
Run: python cut.py reach | job left | job right | hard left | hard right | hard "key", "bow piece", "body middle", "short link", "long link left", lever"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "C:/PX2work/scratch/mill_all/sim"]
import halves as Q  # noqa: E402

K = Q.K
NUT = 19.0
HEAD_D, HEAD_H = 8.5, 3.5                                           # low head M5: what it takes of the seat


def save(k, v):
    f = HERE / "cut.json"
    o = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    o[k] = v
    f.write_text(json.dumps(o, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(k, json.dumps(v, indent=1, default=str)[:6000], flush=True)


def reach():
    sys.modules["geo"] = K
    b1 = HERE.parent / "bones_1"
    sys.path.insert(0, str(b1))
    import importlib.util
    s = importlib.util.spec_from_file_location("reach1", b1 / "reach.py")
    R = importlib.util.module_from_spec(s)
    s.loader.exec_module(R)
    plain, scene, g = R.ball, R.scene, K.G
    SHANK = {(2.0, 0.0): (12.0, 2.1), (2.0, 0.5): (12.0, 2.1), (1.5, 0.0): (9.0, 2.0), (1.5, 1.5): (21.0, 2.0), (0.5, 0.5): (10.0, 2.0)}      # above this height, this radius

    def ball(r, c, g=K.G):
        j, i, h = plain(r, c, g)
        if (r, c) not in SHANK:                                     # the holder nut and the shank's own length check
            return j, i, h
        up, rs = SHANK[r, c]
        n = int(np.ceil(rs / g))
        y, x = np.mgrid[-n:n + 1, -n:n + 1]
        d = np.hypot(x, y) * g
        k = (d > r + 1e-9) & (d < rs + 0.7 * g)                     # careful side of the grid
        return np.r_[j, y[k]], np.r_[i, x[k]], np.r_[h, np.full(k.sum(), up)]
    R.ball, long = ball, R.stick
    R.stick = lambda T, S, use, r, g2=0.6: long(T, S, use, r, g2) if use.any() else 0.0      # a cutter with nothing left to do
    R.TOOLS = {"flat 4": (2.0, 0.0), "flat 4, corner 0.5": (2.0, 0.5), "ball 4": (1.5, 1.5), "flat 3": (1.5, 0.0), "ball 3": (1.5, 1.5), "ball 2": (0.5, 0.5)}      # the script's names; "ball 4" is his 3 mm ball here, "ball 2" his 1 mm ball (knurl, slot edges)
    out = {}

    def from_b1(new=True):
        R.HERE = b1
        try:
            return scene(new)
        finally:
            R.HERE = Q.OUT
    R.scene = from_b1
    R.pins = lambda m: "-"
    (Q.OUT / "reach.json").unlink(missing_ok=True)
    R.main("new")
    out = json.loads((Q.OUT / "reach.json").read_text(encoding="utf-8"))["new"]
    out["note"] = "in the cutter lists 'ball 4' is his 3 mm ball, 'ball 2' his 1 mm ball"
    save("reach", out)


def coarse(side, tol=0.02):
    """few triangles for the cut checker; walnut is a body of its own there"""
    return Q.tri(Q.bone(side), tol)


def job(side):
    import millsim as S
    import trimesh
    c4 = lambda out, **k: S.Cutter(4, flute=12, out=out, holder=NUT, **k)
    c3 = lambda out, **k: S.Cutter(3, flute=9, out=out, neck=4.0, holder=NUT, **k)
    b3 = S.Cutter(3, ball=True, flute=21, out=24, neck=4.0, holder=NUT)
    part = coarse(side)
    f = Q.OUT / f"coarse_{side}.stl"
    part.export(f)
    part = S.load(str(f))
    blank = S.blank_box(part, 6.0)
    j = S.Job(part, blank, out=str(Q.OUT / f"job_{side}"), name=side)
    a = j.run(S.Setup("inside up", "-z", [S.Op(c4(16.5), floor=-14.2), S.Op(c3(14), floor=-12.2), S.Op(b3, floor=-10.7)]))
    heads = []
    if side == "left":
        for x, z in K.SCREWS:
            h = trimesh.creation.cylinder(HEAD_D / 2, HEAD_H, sections=48)
            h.apply_translation([x, z, K.SEAT_Y + HEAD_H / 2])
            heads.append(h)
    runs = [a]
    if heads:                                                       # same clamping: the head seats first, then its own three screws hold the half and stay in
        from shapely.geometry import Point
        from shapely.ops import unary_union
        seats = unary_union([Point(p).buffer(HEAD_D / 2 + 0.3 - 2.0) for p in K.SCREWS])
        runs.append(j.run(S.Setup("outside up, head seats", "+z", [S.Op(c4(20), area=seats)])))
    b = j.run(S.Setup("outside up", "+z", [S.Op(c4(24)), S.Op(c4(24, cr=0.5)), S.Op(b3), S.Op(c3(24))], clamp=heads))
    keep = ("uncut_mm2", "left", "gouges", "collisions", "warnings")
    save(f"job {side}", {"says": j.say(), "steel_heads_in_place": len(heads), **{r["name"]: {k: r.get(k) for k in keep} for r in (*runs, b)}})


def part(name):
    """key, bow piece, body middle, lever from the fold's final solids, each in its own upright axes; the set-screw holes of the links are drilled by picture.links' places and not in here"""
    import importlib.util
    s = importlib.util.spec_from_file_location("fold_plan", HERE / "fold.py")      # bones_2 has a fold.py too
    F = importlib.util.module_from_spec(s)
    s.loader.exec_module(F)
    E = F.V.E
    N = F.parts()[0]
    U, V = (np.array([1.0, 0]), np.array([0.0, 1.0]))
    if name == "key":
        U, V = E.L.U, E.L.V
    if name == "bow piece":
        U, V = E.FN, E.FS
    if name.endswith("link") or name.startswith("long link"):
        a, b = (E.L.B0, E.L.B) if name.startswith("long") else (E.L.A0, E.L.A)
        U = (np.asarray(b) - a) / np.linalg.norm(np.asarray(b) - a)
        V = np.array([-U[1], U[0]])
    R = np.array([[U[0], 0, U[1], 0], [0, 1.0, 0, 0], [V[0], 0, V[1], 0]])
    if np.linalg.det(R[:, :3]) < 0:
        R[1] *= -1
    return Q.tri(N[name].transform(R), 0.02)


def hard(side):
    import millsim as S
    if side not in ("left", "right"):
        f = Q.OUT / f"part_{side.replace(' ', '_')}.stl"
        part(side).export(f)
        r = S.hard_spots(S.load(str(f)), out=str(Q.OUT / f"hard_{side.replace(' ', '_')}.png"), name=side)
        return save(f"hard {side}", {"directions_needed": r["directions_needed"], "tilts": r["tilts"], "spots": [{k: v for k, v in q.items() if not k.startswith("_")} for q in r["spots"][:15]]})
    f = Q.OUT / f"coarse_{side}.stl"
    coarse(side, 0.03).export(f)
    r = S.hard_spots(S.load(str(f)), out=str(Q.OUT / f"hard_{side}.png"), name=side)
    save(f"hard {side}", {"directions_needed": r["directions_needed"], "tilts": r["tilts"], "spots": [{k: v for k, v in s.items() if not k.startswith("_")} for s in r["spots"][:15]]})


if __name__ == "__main__":
    {"reach": reach, "job": lambda: job(sys.argv[2]), "hard": lambda: hard(sys.argv[2])}[sys.argv[1]]()
