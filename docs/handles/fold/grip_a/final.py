"""HANDLE-GRIP: the final exact meshes of the raised handle -> scratch/handle_grip/final/*.stl, real place (frame B). hinge_up/1's own files (read only), with four changes
of HANDLE-GRIP: the bow piece redrawn with a seat block 0.2 mm off the bones each side (up.py bow); the lever pin's hole in the right bone moved to the pin's new place; the R0.75 at the foot of the first bar of the key; the pocket for the frame's front plates cut past the plates' sharp corner in bones, woods and core. Also handle.json, motion.json and bow_black_screws.json in the page's format -> PAGE, with the five changed parts replaced.
Run: python final.py"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import trimesh

import grip_a as G
import bodies as S
import up as U
from grip_a import I

SRC = Path("C:/PX2work/scratch/hinge_up/1/result_clean/solids")
OUT = G.HERE.parents[3] / "scratch/handle_grip/final"
PAGE = Path("C:/PX2work/scratch/grip/mockup/final")
CHANGED = {"bone left": 1, "bone right": -1, "wood left": 1, "wood right": -1, "wood left no knurl": 1, "wood right no knurl": -1, "core": 0}


def page():
    """hinge_up/1's pack_up.py for the parts that changed"""
    import grip_p as P
    PAGE.mkdir(parents=True, exist_ok=True)
    low = lambda n: G.man(trimesh.load(OUT / f"{n}.stl")).translate([0, 0, -I.LIFT])
    src = json.loads((SRC.parent / "handle.json").read_text(encoding="utf-8"))
    P.SEEN = SRC.parent.as_posix() + "/"
    new = {r["id"]: r for r in P.records({n: low(n) for n in ("bone left", "bone right", "core")}) if r["id"] in ("bone left", "bone right", "core")}
    bake = sys.modules["bake"]
    old = {r["id"]: r for r in src}
    for n in ("bow piece", "key"):
        v, f = bake.arrays(P.small(low(n), 0.005, 6))
        new[n] = bake.record(n, "al", old[n]["group"], v, f, id=n, set="A", apart=0)
    for n, r in new.items():
        r.update({k: q for k, q in old[n].items() if k not in r or k in ("name", "mat", "group", "apart", "set")})
        r["lo"] = [r["lo"][0], r["lo"][1], round(r["lo"][2] + I.LIFT, 5)]
        assert abs(r["lo"][2] - old[n]["lo"][2]) < 0.6, (n, r["lo"], old[n]["lo"])
    (PAGE / "handle.json").write_text(json.dumps([new.get(r["id"], r) for r in src]), encoding="utf-8", newline="\n")
    for n in ("motion.json", "bow_black_screws.json", "sizes.json"):
        shutil.copy(SRC.parent / n, PAGE / n)


def bead(s):
    """up.floor_bead as a mesh, on the bone's own side"""
    import manifold3d as mf
    (a, b), sec = U.floor_round()
    t = (b - a) / np.linalg.norm(b - a)
    m = np.array([[-t[1], 0, t[0], a[0]], [0, 1, 0, 7.0], [t[0], 0, t[1], a[1]]])      # section (up from the wall, out from the floor), then along the wall
    k = mf.CrossSection([np.array(sec)], mf.FillRule.NonZero).extrude(float(np.linalg.norm(b - a))).transform(m)
    k = k if s > 0 else k.mirror([0, 1, 0])
    return k - G.plate(G.L.bar_slot(), 3, 12, s)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r1, o = U.relief(1), {}
    for f in sorted(SRC.glob("*.stl")):
        n = f.stem
        if n not in CHANGED:
            shutil.copy(f, OUT / f.name)
            continue
        s = CHANGED[n]
        k = G.man(trimesh.load(f)).translate([0, 0, -I.LIFT])
        cut = G.plate(r1, 3, 13, s) if s else G.plate(r1, 0, 5) + G.plate(r1, 0, 5, -1)
        q = k - cut
        if n.startswith("bone"):                                   # the smaller rear corners of the second bar's slot
            q = q - G.plate(U.rear_corners(), 3, 10, s)
        if n.startswith("bone"):                                   # the round at the floor of the side plates' pocket
            q = q + bead(s)
        if n == "bone right":                                      # the lever pin's hole follows the pin
            q = q + G.plate(G.L.circ(U.OLD_LEVER["PV"], 3.3), G.YI, G.YO, s) - G.plate(G.L.circ(G.L.PV, G.D["lever_pin_d"] / 2), 3, G.YO, s)
        G.tri(q.translate([0, 0, I.LIFT])).export(OUT / f.name)
        o[n] = {"mm3 before": round(k.volume(), 1), "after": round(q.volume(), 1), "pieces over 1 mm3": len([p for p in q.decompose() if p.volume() > 1])}
    S.begin("bow")
    b = [e for e in S.occ.importShapes(str(U.OUT / "up_bow.brep")) if e[0] == 3]
    S.occ.synchronize()
    m = S.mesh_of(b, 1.0, 40, 0)
    S.gmsh.finalize()
    assert m.is_volume
    m.apply_translation([0, 0, I.LIFT])
    m.export(OUT / "bow piece.stl")
    o["bow piece"] = {"mm3 before": round(trimesh.load(SRC / "bow piece.stl").volume, 1), "after": round(m.volume, 1)}
    S.begin("key")                                                 # the R0.75 at the foot of its first bar
    b = [e for e in S.occ.importShapes(str(U.OUT / "up_key.brep")) if e[0] == 3]
    S.occ.synchronize()
    m = S.mesh_of(b, 1.0, 40, 0)
    S.gmsh.finalize()
    assert m.is_volume
    m.apply_translation([0, 0, I.LIFT])
    m.export(OUT / "key.stl")
    o["key"] = {"mm3 before": round(trimesh.load(SRC / "key.stl").volume, 1), "after": round(m.volume, 1)}
    for n in ("M6 left", "M6 middle", "M6 right"):                 # not moved
        shutil.copy(Path(G.OLD) / f"{n}.stl", OUT / f"{n}.stl")
    page()
    print(json.dumps(o, indent=1), len(list(OUT.glob("*.stl"))))


if __name__ == "__main__":
    main()
