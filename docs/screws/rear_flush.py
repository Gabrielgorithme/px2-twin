"""SCREW-HEADS: the rear limb holder with flush screws, in HOLDER-PINHOLE's slipping-joint model: countersunk, or low heads in a deeper seat.

    python -m docs.screws.rear_flush <load>:<preload>:<hw>R<rim>[:low] ...  | merge      -> rear_flush.json
load dry | shot. Everything not named below is docs/dryfire/holder_pinhole/run.py, pin p10fin (10 x 16 cut to 12), snug, holder 7075-T6, which is his CAD today.
Axes: x along the limb, y out of the riser's edge (joint y 4, holder's outer face y 8.5), z 0 the plane of symmetry. Changed here:
- the two 1 mm deep recesses under the heads are not cut; 90 degree countersinks 8.4 across instead, holes 4.3 as today;
- screws: M4 with a 90 degree head 8.0 across (ISO 10642 / DIN 7991), its top 0.2 under the face, one metal with the riser from y 3.65 down;
- cone on cone contact, friction 0.1. Holder's u is on 460 MPa.
":low" instead: M4 low heads (DIN 7984, 7.0 across, 2.8 high) in today's two recesses cut 0.8 deeper and 7.7 wide instead of 7.5 (seat y 6.7, 2.7 mm of metal under it instead of 3.5),
friction under the heads 0.05 as HOLDER-PINHOLE. The outer face is left where it is (y 8.5); the proposal moves it out 1.0 mm, which only adds metal.
":low1" instead: the proposed shape itself: everything above y 7.2 stands 1.0 mm further out (face y 9.5), seat still y 6.7. The pin is left 12 long (end y 9.0; the proposal's 12.5 ends flush at 9.5).
":low2": the same with the proposal's pin, 12.5 long, end y 9.5 (0.3 chamfer, bears up to y 9.2). Give preload 2800 there for 2.69 kN: the lower seat makes the screws' grip shorter.
Loads shotnow, ring: today's design loads from SHOT-RING (docs/ballistics/shot_ring/loads.json `shot_design`; hole.py `dry_ring`), per limb; B<size> in the mesh: that element size at the pin hole's mouth too.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.ballistics.shot_ring.hole import LOADS as NOW
from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from docs.dryfire.holder_pinhole import run as P
from docs.dryfire.holder_share import model as S
from docs.dryfire.holder_share import run as SR
from tools import fe
from tools.fe import ccx

ALL = Path(__file__).with_name("rear_flush.json")
ROWS = M.ROOT / "scratch/fs/rear_rows"
FACE, SINK, HEAD_R, MOUTH_R, HOLE_R, PIN = 8.5, 0.2, 4.0, 4.2, 2.15, "p10fin"


LOW, CUT = 6.7, 7.2
LONG_PIN = dict(hi=9.2, tip=9.5)
TODAY = {"shotnow": NOW["shot_design"], "ring": NOW["dry_ring"]}


def build(gmsh, gaps, sha, low=False, out=0.0, long_pin=False):
    occ = gmsh.model.occ
    if long_pin:
        P.PINS[PIN].update(LONG_PIN)
        P.C.PINS[PIN] = P.PINS[PIN]
    M.SEATS.update({n: 7.5 for n in M.SEATS})                               # today's part is built first
    P.build(gmsh, gaps, PIN, sha, True, 0.0)
    if low:
        M.SEATS.update({n: LOW for n in M.SEATS})                           # from here on: screw pull, sizes and reading use the new seat
    box = lambda v: occ.getBoundingBox(*v)  # noqa: E731
    vols = occ.getEntities(3)
    hold = [v for v in vols if box(v)[5] > 20]
    heads = [v for v in vols if box(v)[1] > 7.0 and box(v)[3] - box(v)[0] < 7.5]
    shanks = [v for v in vols if 3.5 < box(v)[1] < 4.0 and box(v)[3] - box(v)[0] < 4.5]
    rest = [v for v in vols if v not in hold + heads + shanks and not 9.5 < box(v)[3] - box(v)[0] < 10.5]        # the pin stays apart: it only touches
    assert (len(hold), len(heads), len(shanks)) == (1, 2, 2), (len(hold), len(heads), len(shanks))
    cx = [0.5 * (box(v)[0] + box(v)[3]) for v in shanks]
    seat = 7.5
    f, r = M.SCREWS["front"], M.SCREWS["rear"]
    top = FACE
    if out:                                                                 # the outer skin with its rounds moves out, the holder's own section at y 7.2 fills the step
        slab = lambda a, b: (3, occ.addBox(-90, a, -5, 120, b - a, 60))  # noqa: E731
        v0 = sum(occ.getMass(*v) for v in hold)
        up, _ = occ.intersect(hold, [slab(CUT, 12)], removeObject=False)
        mid, _ = occ.intersect(hold, [slab(CUT - 0.1, CUT)], removeObject=False)
        area = sum(occ.getMass(*v) for v in mid) / 0.1
        occ.synchronize()
        face = [q for q in gmsh.model.getBoundary(mid, oriented=False) if box(q)[1] > CUT - 1e-3]
        fill = [v for v in occ.extrude(face, 0, out, 0) if v[0] == 3]
        occ.remove(mid, recursive=True)
        down, _ = occ.intersect(hold, [slab(-20, CUT)])
        occ.translate(up, 0, out, 0)
        hold, _ = occ.fuse(down, fill + up)
        got = sum(occ.getMass(*v) for v in hold) - v0
        assert len(hold) == 1 and abs(got - area * out) < 0.5, (len(hold), got, area)
    if low:
        ch = S.RIM
        cut = [(3, occ.addCylinder(x, LOW, 0, 0, 3, 0, 3.85)) for x in (f, r)] + [(3, occ.addBox(f, LOW, 0, 10, 3, 3.85))]
        cut += [(3, occ.addCone(x, LOW - ch - 0.05, 0, 0, ch + 0.05, 0, HOLE_R - 0.05, HOLE_R + ch)) for x in (f, r)]
        hold, _ = occ.cut(hold, cut)
        occ.remove(heads, recursive=True)
        steel = []
        for c, sh in zip(cx, shanks):
            steel += occ.intersect([sh], [(3, occ.addBox(c - 5, 0, 0, 10, LOW - 2 * M.PRESS, 9))])[0]
            steel += occ.intersect([(3, occ.addCylinder(c, LOW - 2 * M.PRESS, 0, 0, 2.8, 0, M.R_HEAD))], [(3, occ.addBox(c - 9, 0, 0, 18, 12, 9))])[0]
        occ.fragment(rest, steel)
        occ.synchronize()
        assert len(gmsh.model.getEntities(3)) == 9, len(gmsh.model.getEntities(3))
        return
    fill = [(3, occ.addCylinder(r, seat - 0.3, 0, 0, FACE - seat + 0.4, 0, 3.8)), (3, occ.addCylinder(f, seat - 0.3, 0, 0, FACE - seat + 0.4, 0, 3.8)),
            (3, occ.addBox(f, seat - 0.3, 0, box(hold[0])[3] - f, FACE - seat + 0.4, 3.8))]
    fill, _ = occ.intersect(fill, [(3, occ.addBox(-61, 0, 0, 61 + box(hold[0])[3], top, 9))])
    hold, _ = occ.fuse(hold, fill)
    hold, _ = occ.cut(hold, [(3, occ.addCone(x, FACE + 0.1, 0, 0, -(MOUTH_R - HOLE_R + 0.1), 0, MOUTH_R + 0.1, HOLE_R)) for x in (f, r)])      # takes the fill out of the 4.3 holes too
    occ.remove(heads, recursive=True)
    y0 = FACE - SINK - M.PRESS
    steel = []
    for c, sh in zip(cx, shanks):
        low = y0 - (HEAD_R - M.R_SHANK)
        a, _ = occ.intersect([sh], [(3, occ.addBox(c - 5, 0, 0, 10, low, 9))])
        b, _ = occ.intersect([(3, occ.addCone(c, y0, 0, 0, -(HEAD_R - M.R_SHANK), 0, HEAD_R, M.R_SHANK))], [(3, occ.addBox(c - 5, 0, 0, 10, 9, 9))])
        steel += a + b
    occ.fragment(rest, steel)
    occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 9, len(gmsh.model.getEntities(3))


def solve(a, folder=None):
    """folder: a finished solve of this same case in the cache, read again without meshing or solving (gmsh does not always give the same mesh twice)."""
    load, N, size, *low = a.split(":")
    sha = hashlib.sha256(P.step_of(PIN).read_bytes()).hexdigest()[:12]
    size, _, ball = size.partition("B")
    out = 1.0 if low in (["low1"], ["low2"]) else 0.0
    if low == ["low2"]:
        P.PINS[PIN].update(LONG_PIN)
    lc = dict(zip(("axial_N", "rear_N"), TODAY[load])) if load in TODAY else M.FT.holder_load(R.LOADS[load])
    hw, _, rim = size.partition("R")
    S.use = lambda k: P.use(k, PIN)
    c, sg = S.case("m_" + PIN, (0.0,), 0.1, lc["axial_N"], lc["rear_N"], int(hw.rstrip("L")) / 100, "RF_" + a.replace(":", "_"), light=hw.endswith("L"), rim=int(rim) / 100)
    x, half = S.DOWELS["dowel middle"], S.R_DH + 1.0
    for s in ("slave", "master"):
        b = c["contacts"][-1][s]["box"]
        b[0][0], b[1][0], b[1][2] = x - half, x + half, half
        if low == ["low2"]:
            b[1][1] = FACE + out + 0.1
    for i in (2, 4) if low else ():
        for w, s in (("slave", c["contacts"][i]["slave"]), ("master", c["contacts"][i]["master"]), ("", c["contacts"][i + 1]["slave"]), ("", c["contacts"][i + 1]["master"])):
            if w:
                s["plane"] = ["y", LOW]
            s["box"][1][1] = LOW + 0.1
        c["contacts"][i]["mu"] = 0.05
    for q in M.SCREWS.values() if low else ():
        c["fields"].append(f"{int(rim) / 100}+0.4*Max(0,Sqrt((Sqrt((x-({q}))^2+z^2)-2.25)^2+(y-{LOW - 0.1})^2)-0.35)")
    for i, q in () if low else zip((2, 4), (M.SCREWS["front"], M.SCREWS["rear"])):
        b = c["contacts"][i]["slave"]["body"]
        near = lambda hi: [[q - 4.3, FACE - MOUTH_R + HOLE_R - 0.0, 0.005], [q + 4.3, hi, 4.3]]  # noqa: E731, B023
        c["contacts"][i] = fe.contact({"box": near(FACE - SINK - 0.02), "body": b, "centroid": True}, {"box": near(FACE - 0.02), "body": 0, "centroid": True}, 0.1, M.K)
        for s, top in (("slave", FACE - MOUTH_R + HOLE_R), ("master", FACE - MOUTH_R + HOLE_R)):
            c["contacts"][i + 1][s]["box"][1][1] = top + 0.02                # the hole's wall now ends where the cone starts
        c["fields"].append(f"{int(hw.rstrip('L')) / 100 * 0.7}+0.4*Max(0,Max(Abs(Sqrt((x-({q}))^2+z^2)-3.1)-1.1,Max(6.3-y,0)))")
    if not low:
        c["fields"].append(f"{int(rim) / 100}+0.4*Max(0,Sqrt((x+49.9)^2+(y-8.3)^2+z^2)-0.9)")            # the bridge between countersink and pin hole
    c["geometry"] = {"py": "docs.screws.rear_flush:build", "args": {"gaps": list(sg), "sha": sha, **({"low": True} if low else {}), **({"out": out} if out else {}), **({"long_pin": True} if low == ["low2"] else {})}}
    if out:                                                                  # the rim behind the rear head, where a shot is worst, is now 1.0 mm further out
        c["fields"].append(f"{int(rim) / 100}+0.4*Max(0,Sqrt((x+58.35)^2+(y-{FACE + out})^2+(z/2)^2)-0.6)")
    P.loosen(c, P.PINS[PIN]["lo"], 0.0)
    if "mesh" in sys.argv:
        from tools.fe.mesh import build_mesh, faces_or_fail
        c = M.normalise({**c, "material": "steel"})
        m, _ = build_mesh(c, c["h"], [])
        M.order(m)
        return print(a, len(m.nodes), [[round(float(m.bf_area[faces_or_fail(m, k[w], w)].sum()), 2) for w in ("slave", "master")] for k in c["contacts"]])
    if low:
        M.SEATS.update({n: LOW for n in M.SEATS})
    d, inp, mesh = M.saved(folder, "RF_" + a.replace(":", "_")) if folder else M.solve(c, 0.1, M.ALPHA * float(N) / 3100, mats=[M.AL7075, M.AL7075] + [M.STEEL] * 7,
                           balls=[dict(at=[M.SCREWS["rear"] - M.R_HOLE, LOW if low else 6.45, 0.1], r=0.2, h=int(rim) / 100)]
                           + ([dict(at=[S.DOWELS["dowel middle"] + 4.08, M.JOINT + S.CH, 2.9], r=1.0, h=int(ball) / 100)] if ball else []), steps=(1.0,) if load in ("dry", "ring") else (1.0, 0.02))
    row = SR.read(d, inp, mesh, "m_" + PIN, sg, (0.0,))
    X, T, B = mesh.nodes, mesh.tets, mesh.body
    for st, q in zip(frd_steps(inp.with_suffix(".frd"), len(X)), row["steps"].values()):
        vm = ccx.von_mises(st["STRESS"])
        h = np.unique(T[B == 0])
        zone = {"holder, everywhere": np.ones(len(X), bool), "bridge between countersink and pin hole": (np.abs(X[:, 0] + 49.9) < 0.7) & (X[:, 1] > 6) & (X[:, 2] < 2)}
        for n, x in M.SCREWS.items():
            zone["pin hole"] = (np.abs(np.hypot(X[:, 0] - S.DOWELS["dowel middle"], X[:, 2]) - S.R_DH) < 0.15) & (X[:, 1] > 3.9)
            zone[n + " countersink"] = (np.hypot(X[:, 0] - x, X[:, 2]) < MOUTH_R + 0.3) & (X[:, 1] > 6.4)
        q["zones"] = {n: dict(MPa=round(float(vm[h[z[h]]].max()), 1), u=round(float(vm[h[z[h]]].max() / 460), 3), at=X[h[z[h]][np.argmax(vm[h[z[h]]])]].round(2).tolist()) for n, z in zone.items()}
        for i, n in enumerate(M.SCREWS):
            j = np.unique(T[B == 2 + 3 * i])
            j = j[(X[j, 1] > 3.9) & (X[j, 1] < 6.0)]
            q["zones"][n + " screw's shank, bending included, no twist"] = dict(MPa=round(float(vm[j].max()), 1))
    if load.startswith("shot"):                                                       # 25 000 shots, holder_pinhole/shots.py's rule for the 7075 holder (Goodman, 338 MPa for 0 -> max)
        f = [q["STRESS"] for q in frd_steps(inp.with_suffix(".frd"), len(X))]
        h = np.unique(T[B == 0])
        u = (ccx.von_mises(f[1] - f[2]) / 2 / (169.0 / (1 - 169.0 / 529.0)) + ccx.von_mises(0.5 * (f[1] + f[2])) / 529.0)[h]
        row["shots_25000"] = dict(u=round(float(u.max()), 3), at=X[h[np.argmax(u)]].round(2).tolist())
        print("SHOTS", a, row["shots_25000"])
    row["holder_step"] = sha
    ROWS.mkdir(parents=True, exist_ok=True)
    (ROWS / (a.replace(":", "_") + ".json")).write_text(json.dumps({a: row}, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n", encoding="utf-8", newline="\n")
    for n, q in row["steps"].items():
        print("DONE", a, d.name, row["nodes"], n, json.dumps(q["zones"]), {k: (round(v["shear_N"]), round(v["tension_N"])) for k, v in q["screws"].items()}, {k: round(v["carries_N"]) for k, v in q["dowels"].items()}, flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "merge":
            rows = json.loads(ALL.read_text(encoding="utf-8")) if ALL.exists() else {}
            for p in sorted(ROWS.glob("*.json")):
                rows |= json.loads(p.read_text(encoding="utf-8"))
            ALL.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8", newline="\n")
        elif a != "mesh":
            solve(*a.split("@"))                                           # <case>@HS_<key>: read only
