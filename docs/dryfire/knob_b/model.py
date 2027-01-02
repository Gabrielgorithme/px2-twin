"""KNOB-B-CHECK: Gabriel's knob B with a real ISO 10642 M6 x 10 screw and a blind thread that lets it clamp. Contact solve as docs/dryfire/knob_look/model.py (`knob`), whose bar, loads, hold and reader it uses.

What differs from KNOB-LOOK's B5: seat D13.6 at the arm's underside (a real M6 head's gauge diameter is 13.44: in the 12.8 drawn there it would stand 0.3 below the arm), head with its cylindrical edge,
hole `deep` in step with the lower seat, screw 10 long whose last 1.0 mm (incomplete thread, point) holds nothing, thread's hole flat at z `blind`.
Half bar, frame B, mm, N, MPa. Bodies 0 bar, 1 knob, 2 screw. Simulated on assumed loads.

    python -m docs.dryfire.knob_b.model <case> ...    -> results.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.knob_look import model as M

HERE = Path(__file__).resolve().parent
OUT = HERE / "results.json"
S, T, Z0, Z1 = M.S, M.T, M.Z0, M.Z1
TOP, ZG = 23.5, 21.0
PICK = dict(floor=16.6, spig=6.5, deep=5.6, gap=0.01, neck=15.0, seat=13.6, face=9.25, long=10.0, blind=22.2, delta=0.03, brk=0.3)


def knob(gmsh, floor, spig, deep, gap, neck, seat, face, long, blind, delta, brk, zg=ZG, lead=0.0, root=0.4, tall=0.0, sha=""):
    """floor: groove floor's diameter; spig: spigot's radius; deep: its hole's depth from the arm's top; gap: radial play; neck: bored D6.4 below this height, threaded above; seat: 90 degree seat's diameter at the underside;
    face: height of the screw head's face; long: screw's length; blind: flat floor of the thread's hole; delta: the screw's cone drawn this much too high = its pull; brk: edge break on the knob's top; zg: height of the groove's middle; root: round where the spigot meets the foot (KNOB-ON-FLARE: 0.4 is too sharp); tall: a wider arc of this radius runs from the spigot into that round, its width over the spigot then root + 0.1; lead: the thread starts with a 45 degree bevel instead of a square step (tried: worse, a feather edge)."""
    occ = gmsh.model.occ
    cyl = lambda z0, z1, r: (3, occ.addCylinder(*S, z0, 0, 0, z1 - z0, r))  # noqa: E731
    cone = lambda z0, z1, r0, r1: (3, occ.addCone(*S, z0, 0, 0, z1 - z0, r0, r1))  # noqa: E731
    w = M.bar(gmsh)
    zh, apex = Z1 - deep, Z0 + seat / 2                          # seat: r = apex - z
    w, _ = occ.fuse(w, [cyl(Z0, Z1, 5.9)])
    rh = spig + gap
    tool, _ = occ.fuse([cyl(zh, Z1 + 1, rh)], [cyl(Z0 - 1, zh + 1, 3.2), cone(Z0 - 0.5, apex - 3.2, apex - Z0 + 0.5, 3.2), cone(Z1 - 0.6, Z1 + 0.5, rh, rh + 1.1)])
    tool, _ = occ.fuse(tool, [cone(apex - 3.6, apex - 2.64, 3.6, 3.2)])       # the seat's sharp upper edge taken off
    corner, _ = occ.cut([cyl(zh, zh + 0.5, rh + 0.5)], [cyl(zh - 1, zh + 2, rh - 0.5), (3, occ.addTorus(*S, zh + 0.5, rh - 0.5, 0.5))])
    corner, _ = occ.intersect(corner, [cyl(zh, zh + 0.5, rh)])
    tool, _ = occ.cut(tool, corner)                              # the end mill's R0.5 in the hole's floor corner
    w, _ = occ.cut(w, tool)
    M.one(w, "bar")
    r, rf, zs = floor / 2 + 1.5, floor / 2 + 0.5, zh + 0.2       # the spigot stops 0.2 above the hole's floor, so the foot sits
    k, _ = occ.fuse([cyl(Z1, TOP, r)], [cyl(zs, Z1 + 1, spig)])
    if tall:
        c = (tall - root - 0.1) / (tall - root)                  # cosine of the wide arc's sweep
        n, w1 = np.sqrt(1 - c * c), root + 0.1
        z1 = Z1 - root
        zt = z1 - (tall - root) * n                              # where it leaves the spigot
        px = lambda q, z: occ.addPoint(S[0] + q, S[1], z)  # noqa: E731
        pt = [px(spig - 0.3, zt), px(spig, zt), px(spig + tall * (1 - c), zt + tall * n), px(spig + w1, Z1), px(spig + w1, Z1 + 0.5), px(spig - 0.3, Z1 + 0.5)]
        ln = [occ.addLine(pt[0], pt[1]), occ.addCircleArc(pt[1], px(spig + tall, zt), pt[2]), occ.addCircleArc(pt[2], px(spig + w1, z1), pt[3]), occ.addLine(pt[3], pt[4]), occ.addLine(pt[4], pt[5]), occ.addLine(pt[5], pt[0])]
        q = occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(ln)]))], *S, 0, 0, 0, 1, np.pi)
        half = [e for e in q if e[0] == 3]
        other = occ.copy(half)
        occ.rotate(other, *S, 0, 0, 0, 1, np.pi)
        fil = half + other
    else:
        fil, _ = occ.cut([cyl(Z1 - root, Z1 + 0.5, spig + root)], [(3, occ.addTorus(*S, Z1 - root, spig + root, root)), cyl(Z1 - 2, Z1 + 2, spig - 0.3)])
    k, _ = occ.fuse(k, fil)
    b = T.band(r, rf)
    for z0, z1 in ((-b, b), (b, 2.0), (-2.0, -b)):               # in bands: the rope's pressure stops on an edge of the mesh
        t, _ = occ.intersect([(3, occ.addTorus(*S, zg, r, 1.5))], [cyl(zg + z0, zg + z1, r + 3)])
        k, _ = occ.cut(k, t)
    ring, _ = occ.cut([cyl(TOP - brk, TOP + 0.5, r + 1)], [cone(TOP - brk, TOP + 0.5, r, r - brk - 0.5)])
    rim, _ = occ.cut([cyl(Z1 - 0.5, zg, r + 1)], [cyl(Z1 - 1, zg + 1, rf)])
    end, _ = occ.cut([cyl(zs - 0.5, zs + 0.7, spig + 1)], [cone(zs - 0.5, zs + 0.7, spig - 1.2, spig)])
    mouth = [cyl(zs - 1, neck - lead, 3.2), cone(neck - lead, neck, 3.2, 3.2 - lead)] if lead else [cyl(zs - 1, neck, 3.2)]
    k, _ = occ.cut(k, ring + rim + end + [cyl(zs - 1, blind, M.CORE)] + mouth)
    M.one(k, "knob")
    grip = face + long - 1.0                                     # the last pitch of a screw is its point
    a = apex + delta                                             # cone r = a - z against the seat's r = apex - z
    s, _ = occ.fuse([cyl(face, a - 5.8, 5.8), cone(a - 5.8, a - 3.0, 5.8, 3.0)], [cyl(face, grip, M.CORE)])
    M.one(s, "screw")
    occ.synchronize()
    ks, m = occ.fragment(k, s)                                   # thread: knob and screw share their nodes there
    k, s = m[0], [q for q in m[1] if q not in m[0]]
    old = w + M.one(k, "knob") + M.one(s, "screw")
    occ.synchronize()
    if [t for _, t in old] != sorted(t for _, t in old) or len(gmsh.model.getEntities(3)) != 3:
        raise RuntimeError(f"bodies {old} {gmsh.model.getEntities(3)}")


C0, F0 = dict(h=3.0, hk=0.8, hs=1.1), dict(h=3.0, hk=0.6, hs=0.8, front=0.3)
CASES = {"P": dict(C0, geo={}), "P_neck155": dict(C0, geo=dict(neck=15.5)), "P_deep6": dict(C0, geo=dict(deep=6.0)), "P_clamp": dict(C0, geo={}, Ts=1.0), "P_big": dict(C0, geo=dict(floor=19.0)),
         "P_fine": dict(F0, geo={}), "P_big_fine": dict(F0, geo=dict(floor=19.0)), "P_low": dict(C0, geo=dict(delta=0.024)), "P_high": dict(C0, geo=dict(delta=0.037)), "P_5350": dict(C0, geo={}, Ts=5350.0), "P_loose": dict(C0, geo=dict(gap=0.03)),
         "L_loose": dict(C0, geo=dict(lead=0.6, gap=0.03)), "L_fit04": dict(C0, geo=dict(lead=0.6, gap=0.02)), "L": dict(C0, geo=dict(lead=0.6)), "L_high": dict(C0, geo=dict(lead=0.6, delta=0.037)),
         "P_fit03": dict(C0, geo=dict(gap=0.015)), "P_4Nm_low": dict(C0, geo=dict(gap=0.015, delta=0.0105)), "P_fit03_fine": dict(F0, geo=dict(gap=0.015)),
         # the bore deepened to its stated maximum, 1.9 from the spigot's end, for a bought screw whose thread stops short of its head
         "P_neck155_fine": dict(F0, geo=dict(neck=15.5)), "P_neck155_fit03": dict(C0, geo=dict(neck=15.5, gap=0.015)), "P_neck155_fit03_fine": dict(F0, geo=dict(neck=15.5, gap=0.015)), "P_neck155_big": dict(C0, geo=dict(neck=15.5, floor=19.0)),
         "P_neck155_big_fit03": dict(C0, geo=dict(neck=15.5, floor=19.0, gap=0.015)), "P_big_fit03": dict(C0, geo=dict(floor=19.0, gap=0.015)), "P_big_fit03_fine": dict(F0, geo=dict(floor=19.0, gap=0.015))}


def geo(name):
    return dict(PICK, **CASES[name]["geo"])


def case(name):
    from tools import fe
    kw, g = CASES[name], geo(name)
    # KNOB-LOOK's own case, with this geometry and the contact faces of this seat
    M.CASES[name] = dict(kind="B", h=kw["h"], hk=kw["hk"], hs=kw["hs"], Ts=kw.get("Ts", 5050.0), geo={k: g[k] for k in ("floor", "spig", "deep", "gap", "delta", "zg") if k in g} | dict(ease=True), **({"front": kw["front"]} if "front" in kw else {}))
    c = M.case(name)
    c["name"] = "KBC_" + name
    c["geometry"] = {"py": "docs.dryfire.knob_b.model:knob", "cache_tag": "b1", "args": dict(g, sha=c["geometry"]["args"]["sha"])}
    apex = Z0 + g["seat"] / 2
    c["contacts"][2] = fe.contact({"box": [[-260, 0, apex - 5.8 + 0.05], [-170, 60, apex - 3.05]], "ball": [*S, 10.8, 6.6], "body": 2, "centroid": True},
                                  {"box": [[-260, 0, Z0 + 0.02], [-170, 60, apex - 3.61]], "ball": [*S, 10.8, 7.4], "body": 0, "centroid": True}, mu=0.2, k=T.sc.KC)
    return c


def edge(f, body, lim):
    """The highest element average round the knob, and mm3 whose average is over the limit."""
    X, t, b = f["nodes"], f["tets"], f["body"]
    q, mean = X[t[:, :4]].mean(1), f["vm"][t].mean(1)
    P = X[t[:, :4]]
    vol = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6
    on = (b == body) & (np.linalg.norm(q[:, :2] - S, axis=1) < 13)
    return dict(highest_element_mean=round(float(mean[on].max()), 1), mm3_over_limit=round(float(vol[on & (mean > lim)].sum()), 3))


def main(names):
    from tools import fe
    for n in names:
        c = case(n)
        r = fe.solve(c, where="winder", timeout_s=5400, quiet=True)
        row = M.read(n, r)
        f = T.sc.increments(r)[-1][1]
        row["case"] = dict(CASES[n], geo=geo(n))
        row["edges"] = {k: edge(f, b, lim) for b, k, lim in ((0, "arm round the knob", 460), (1, "knob", 460), (2, "screw", 940))}
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        d[n] = row
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, row["key"], row["n_nodes"], round(row["solve_s"]), "s", row["load_fraction"], row["equilibrium_error_pct"], row["warnings"], row["post_tip_mm"], row["screw_section"], row["edges"])
        for k, v in row["spots_MPa"].items():
            print("   ", k, v)
        sys.stdout.flush()


if __name__ == "__main__":
    main(sys.argv[1:])
