"""TENSIONER-SLOT-CONTACT: the knob joint in real contact with the Tensioner's slot, in place of the cosine bearing.

Geometry: the +y half (cut at his mirror plane y -0.05, held in y) of his CAD part of 2026-12-22 (Tensioner_2026-12-22.step),
plus the +y knob joint on its own axis K, dimensions read off the twin (CableKnob, M6 Countersunk, M6 Washer, M6 Nut):
- body 0 wing, 7075; body 1 knob, 6061; body 2 screw + nut + washer in one piece, steel.
- the knob is bonded to the screw head's cone; the smooth d 6.0 shank stands for the thread (`assumed`); the screw is
  drawn M6x20 (queued CAD change), so the nut is bonded over its full height.
Contacts, friction mu (`assumed`): knob underside on the wing top (z 18), shank on the slot wall, washer on the wing underside
(z 10.4). Preload (`assumed`): the washer is drawn `delta` mm too high, and closing that overlap stretches the screw;
the resulting screw tension is measured in the solve (`post.screw`) and set to BOW-PAPER's 4.17-5.83 kN (5.0-5.6 N.m).
Load: Ts on the cable groove (cosine bearing), brace direction, as TENSIONER-RESOLVE. Support: the same cheek clamp.
Positions: "seated" = loose knob slid to the slot's forward end F, touching along the cable direction; "b" = at (b), 0.53 mm
behind, touching the outer side wall, where the cable holds it while the screw is tightened.

    python -m docs.tens_resolve.slot_contact.cases <name> [<name> ...]     -> results.json, one line per case
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.tens_resolve import cases as old
from docs.tens_resolve.corner.cases import SAVED
from docs.tens_resolve.geom import AFFINE

HERE = Path(__file__).resolve().parent
F = np.array([-189.98, 38.38])          # slot's forward end centre (STEP, R3.05)
B = np.array([-190.496, 38.499])        # knob (b)
D = old.D
WALL_N = np.array([0.22495, 0.97437])   # outer side wall's normal, away from the slot (slot axis at 167.0 deg)
GAP = 0.05                              # 3.05 - 3.00
SY = 460.0
OLD_PEAK = [-187.61, 36.46, 16.79]     # slot-edge peak of the cosine-bearing model
KC = 3 * 71700.0                        # contact stiffness, MPa per mm
# 7075-T6 at the project's minimum yield: Ramberg-Osgood is not sourced here, so a nearly flat curve (`assumed`)
PLASTIC = [[460.0, 0.0], [530.0, 0.08]]


def axis(pos):
    return F + GAP * D if pos == "seated" else B + GAP * WALL_N


def build(gmsh, pos="seated", delta=0.001, joint=True, **_):
    occ = gmsh.model.occ
    w = occ.importShapes(str(SAVED))
    occ.affineTransform(w, AFFINE)
    box = occ.addBox(-260, old.Y_SYM, 0, 90, 60, 40)
    w, _ = occ.intersect(w, [(3, box)])
    occ.synchronize()
    if len(w) != 1:
        raise RuntimeError(f"half part has {len(w)} solids")
    tags = [w[0][1]]
    if joint:
        x, y = axis(pos)
        k = occ.addCylinder(x, y, 18.0, 0, 0, 4.0, 7.5)
        cut = [(3, occ.addCylinder(x, y, 17.0, 0, 0, 2.5, 3.2)), (3, occ.addCone(x, y, 18.9, 0, 0, 3.1, 3.2, 6.3)),
               (3, occ.addTorus(x, y, 20.0, 7.5, 1.5))]
        knob, _ = occ.cut([(3, k)], cut)
        parts = [(3, occ.addCylinder(x, y, 2.5, 0, 0, 16.2, 3.0)), (3, occ.addCone(x, y, 18.7, 0, 0, 2.95, 3.0, 5.95)),
                 (3, occ.addCylinder(x, y, 3.9, 0, 0, 5.0, 5.0))]
        wa = occ.addCylinder(x, y, 8.9, 0, 0, 1.5 + delta, 6.0)
        ho = occ.addCylinder(x, y, 8.9, 0, 0, 2.0, 3.15)
        ring, _ = occ.cut([(3, wa)], [(3, ho)])
        steel, _ = occ.fuse(parts[:1], parts[1:] + ring)
        _, fm = occ.fragment(knob, steel)
        occ.synchronize()
        a, b = [t for _, t in fm[0]], [t for _, t in fm[1]]
        if len(a) != 1 or len(b) != 1:
            raise RuntimeError(f"joint bodies {a} {b}")
        tags += [a[0], b[0]]
    if tags != sorted(tags):     # the bodies are numbered by tag: wing, knob, steel
        raise RuntimeError(f"body order {tags}")


def case(name, pos="seated", Ts=1000.0, delta=0.001, mu=0.2, h=0.25, plastic=False, joint=True, hot=None, inc=0.25):
    """hot: [x, y, z, r, h] an extra fine ball (the second density)."""
    from tools import fe
    K = axis(pos) if joint else F
    # fine shell on the slot's loaded end: grows 0.45 mm/mm into the wing, 1.2 mm/mm into the shank and behind F
    def shell(c):
        r = f"Sqrt((x-({c[0]}))^2+(y-({c[1]}))^2)"
        back = f"Max(0, -((x-({c[0]}))*{D[0]:.5f}+(y-({c[1]}))*{D[1]:.5f})-0.8)"
        return f"{h} + 0.45*Max(0, {r}-3.3) + (0.35+1.2*Max(0, 2.95-{r}))*Step(3.02-{r}) + 0.6*{back} + 1.0*Max(0, 10.4-z) + 1.0*Max(0, z-18)"
    fields = [shell(F)] + ([shell(B)] if pos == "b" and joint else [])
    balls = [dict(at=[K[0], K[1], 14.2], r=8.0, h=1.4),
             dict(at=[F[0] + 3.05 * D[0], F[1] + 3.05 * D[1], 14.0], r=0.3, h=h)]      # also lets gmsh go down to 0.7 h
    if hot:
        balls.append(dict(at=hot[:3], r=hot[3], h=hot[4]))
    wing = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": SY}
    if plastic:
        wing["plastic"] = PLASTIC
    fix = [fe.fix(fe.plane("y", old.Y_SYM, body=0), "y", label="mirror plane"),
           fe.fix({"plane": ["y", 10.5], "box": [[-251, 10.4, 13.0], [-224.5, 10.6, 23.5]], "body": 0}, label="handle clamp")]
    c = dict(name=name, fix=fix, h=2.5, curvature=0, clamp_skip=1.4, converge=False, second_order_linear=1, high_order_optimize=0, fields=fields,
             refine=balls, peak_in={"box": [[-230, 21, 10], [-175, 52, 19]], "body": 0},
             geometry={"py": "docs.tens_resolve.slot_contact.cases:build", "cache_tag": "slot_v1",
                       "args": dict(pos=pos, delta=delta, joint=joint)})
    if not joint:      # the old load model on this mesh
        ref = old.case("wing", json.loads((HERE.parent / "patches.json").read_text(encoding="utf-8")))
        s = Ts / 1000.0
        c["loads"] = [{k: ([v * s for v in q] if k in ("force", "bearing") else q) for k, q in ld.items()}
                      for ld in ref["loads"][:3]]
        c["material"] = [wing]
        return c
    c["material"] = [wing, {"name": "6061-T6", "E": 68900.0, "nu": 0.33, "Sy": 276.0},
                     {"name": "steel", "E": 210000.0, "nu": 0.30, "Sy": 940.0}]
    g = K - 6.5 * D
    c["loads"] = [fe.bearing({"box": [[-260, 0, 18.51], [-170, 60, 21.49]], "ball": [g[0], g[1], 20.0, 7.0], "body": 1,
                              "centroid": True}, [Ts * D[0], Ts * D[1], 0.0])]
    # the shank and the wall only where the cable presses them together (within 80 deg of its direction), k 3 x E: under
    # 2 um of overlap at 400 MPa against the 50 um play
    front = [K[0] + 10 * D[0], K[1] + 10 * D[1], 14.2]
    lo, hi = [K[0] - 1.0, K[1] - 4.0, 10.41], [K[0] + 4.0, K[1] + 4.0, 16.995]
    c["contacts"] = [
        fe.contact(fe.plane("z", 18.0, body=0, ball=[K[0], K[1], 18.0, 9.0]), fe.plane("z", 18.0, body=1), mu=mu, k=KC),
        fe.contact(fe.cyl([K[0], K[1], 0], [0, 0, 1], 3.0, body=2, tol=0.05, centroid=True, box=[[-260, 0, 10.3], [-170, 60, 17.2]],
                          ball=[*front, 9.9]),
                   {"box": [lo, hi], "ball": [*front, 9.9], "body": 0, "centroid": True, "tol": 0.0}, mu=mu, k=KC),
        fe.contact(fe.plane("z", 10.4, body=0, ball=[K[0], K[1], 10.4, 7.5]),
                   fe.plane("z", 10.4 + delta, body=2), mu=mu, k=KC)]
    c["first_inc"] = inc
    if mu == 0:      # nothing else resists a spin of the knob about the screw: one node on the knob's rim, square to the cable
        t = np.array([-D[1], D[0]])
        c["fix"].append(fe.fix(fe.point([K[0] + 7.5 * D[0], K[1] + 7.5 * D[1], 22.0], body=1), "y",
                               rect=[[D[0], D[1], 0.0], [t[0], t[1], 0.0]], stabilizer=True, label="no spin"))
    return c


DRY, SHOT = 3481.0, 1348.7               # the worst true peak (E 37, EA 313) and the 190 gr shot, N; 3005 / 3245 lie between
# Preload: BOW-PAPER's knob torque 5.0-5.6 N.m = 4.17-5.83 kN (docs/established/BOW-PAPER.md; K 0.16-0.20 `assumed`). The
# overlap that gives each end is checked with no cable in "preload_low" / "preload_high". The low end is the worst here.
LOW = dict(delta=0.026, mu=0.2, inc=1.0)
HIGH = dict(delta=0.036, mu=0.2, inc=1.0)
TIGHT = dict(delta=0.04, mu=0.2, inc=1.0)      # 6.5 kN: above that window, kept as a sensitivity only
HOT = [-187.65, 36.45, 16.7, 1.0, 0.15]        # second density: h 0.15 within 1 mm of the slot-edge peak
CASES = {
    "linear_h25": dict(joint=False),           # the old cosine-bearing model on this half mesh, per kN
    "preload_low": dict(Ts=1.0, h=0.6, **LOW),                     # the clamp alone (1 N of cable)
    "preload_high": dict(Ts=1.0, h=0.6, **HIGH),
    "low_shot": dict(Ts=SHOT, h=0.4, **LOW),
    "low_2700": dict(Ts=2700.0, h=0.4, **LOW),                     # elastic, below yield: brackets the onset with 3005
    "low_3005": dict(Ts=3005.0, h=0.4, **LOW),                     # dry fire EA 222.5, elastic
    "low_3245": dict(Ts=3245.0, h=0.4, **LOW),                     # dry fire EA 272, elastic, two densities
    "low_3245_fine": dict(Ts=3245.0, h=0.4, hot=HOT, **LOW),
    "low_3481": dict(Ts=DRY, h=0.4, plastic=True, **LOW),          # dry fire EA 313, elastic-plastic
    "high_shot": dict(Ts=SHOT, h=0.4, **HIGH),
    "high_3005": dict(Ts=3005.0, h=0.4, **HIGH),
    "high_3245": dict(Ts=3245.0, h=0.4, **HIGH),
    "high_3481": dict(Ts=DRY, h=0.4, plastic=True, **HIGH),
    # above the specified preload, sensitivity only
    "preload_only": dict(Ts=1.0, h=0.6, **TIGHT),                  # the clamp alone (1 N of cable)
    "tight_shot": dict(Ts=SHOT, **TIGHT),
    "tight_3245": dict(Ts=3245.0, h=0.4, **TIGHT),                 # dry fire EA 272, elastic, two densities
    "tight_3245_fine": dict(Ts=3245.0, h=0.4, hot=HOT, **TIGHT),
    "tight_dry_h40": dict(Ts=DRY, h=0.4, plastic=True, **TIGHT),   # dry fire EA 313, elastic-plastic
    # finger-loose screw, no friction: the bound where the slot wall takes all of the cable's pull; first increment = shot
    "loose_h40": dict(Ts=DRY, mu=0.0, inc=SHOT / DRY, h=0.4, plastic=True),
}


def increments(r):
    """[(load fraction, fields)] of every converged increment kept in the .frd (tools/fe reads only the last). Loads and
    overlap ramp together from 0, so each increment is the solution at that fraction of Ts."""
    import tempfile
    from tools.fe import ccx
    f = r.fields()
    blocks, cur, t = {}, None, None
    for ln in (Path(r["dir"]) / f"{r['name']}.frd").read_bytes().split(b"\n"):
        if ln.startswith(b"  100CL"):
            t = float(ln[12:24])
            cur = blocks.setdefault(t, [])
        elif cur is not None:
            cur.append(ln)
    out = []
    with tempfile.TemporaryDirectory() as td:
        for t, L in sorted(blocks.items()):
            p = Path(td) / "inc.frd"
            p.write_bytes(b"\n".join(L))
            d = ccx.read_frd(p, len(f["nodes"]))
            g = dict(nodes=f["nodes"], tets=f["tets"], body=f["body"], disp=d["DISP"], stress=d["STRESS"], vm=ccx.von_mises(d["STRESS"]))
            if "CONTACT" in d:
                g["cpress"] = d["CONTACT"][:, 3]
            pe = d.get("PEEQ", d.get("PE"))
            if pe is not None:
                g["peeq"] = pe[:, 0]
            out.append((t, g))
    return out


def post(f, c):
    """Highest von Mises in the wing: slot wall and its rims, contact faces, the old wing region; screw tension; pressures."""
    X, T, body, vm = f["nodes"], f["tets"], f["body"], f["vm"]
    n0 = np.unique(T[body == 0])
    x = X[n0]
    rF, rB = np.hypot(*(x[:, :2] - F).T), np.hypot(*(x[:, :2] - B).T)
    u = np.array([-0.97437, 0.22495])
    s = np.clip((x[:, :2] - F) @ u, 0, 7.158)
    dw = np.hypot(*(x[:, :2] - F - s[:, None] * u).T)      # distance to the slot's centre line
    wall = (dw < 3.08) & (x[:, 2] < 17.01)
    reg = {"slot wall": wall & (x[:, 2] > 10.45), "slot bottom rim": wall & (x[:, 2] <= 10.45),
           "slot chamfer": (dw < 4.2) & (x[:, 2] > 17.01), "within 4.5 mm": np.minimum(rF, rB) < 4.5,
           "wing outside 4.5 mm (old mask)": (rB >= 4.5) & (x[:, 1] >= 21), "top face": x[:, 2] > 17.99,
           "bottom face": x[:, 2] < 10.41}
    out = {}
    for k, m in reg.items():
        m = m & (x[:, 1] >= 21)
        i = n0[np.flatnonzero(m)[np.argmax(vm[n0[m]])]]
        out[k] = [round(float(vm[i]), 1), X[i].round(2).tolist()]
    # where the old model peaked (side of the slot end), and the highest tension (largest principal stress) on the slot edge
    near = n0[np.linalg.norm(x - OLD_PEAK, axis=1) < 0.6]
    out["at the old peak"] = [round(float(vm[near].max()), 1), OLD_PEAK]
    e = n0[(dw < 4.2) & (x[:, 1] >= 21)]
    S = f["stress"][e]
    s1 = np.linalg.eigvalsh(S[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3).astype(float))[:, 2]
    out["slot edge, highest tension (s1)"] = [round(float(s1.max()), 1), X[e[np.argmax(s1)]].round(2).tolist()]
    d = dict(spots=out, n_nodes=len(X))
    P = X[T[:, :4]]
    vol = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6
    q = P.mean(1)
    sig = f["stress"][T[:, :4]].mean(1)
    tv = vm[T[:, :4]].mean(1)
    d["wing_volume_over_460_mm3"] = round(float(vol[(body == 0) & (tv > SY) & (q[:, 1] > 21)].sum()), 4)
    if "peeq" in f:
        pe = np.nan_to_num(f["peeq"])
        w = (body == 0)
        d["max_plastic_strain"] = round(float(pe[n0].max()), 6)
        d["at_plastic"] = X[n0[np.argmax(pe[n0])]].round(2).tolist()
        d["yielded_mm3"] = round(float(vol[w & (pe[T[:, :4]].mean(1) > 1e-6)].sum()), 4)
        y = X[n0[pe[n0] > 1e-6]]
        d["yielded_box"] = [y.min(0).round(2).tolist(), y.max(0).round(2).tolist()] if len(y) else None
    if "cpress" in f:
        cp = np.nan_to_num(f["cpress"])
        sh = np.unique(T[body == 2])
        K = np.array(c["contacts"][0]["slave"]["ball"][:2])
        for k, ids in (("shank on slot wall", sh), ("knob on top", n0[x[:, 2] > 17.9]), ("washer under", n0[x[:, 2] < 10.5])):
            i = ids[np.argmax(cp[ids])]
            d.setdefault("pressure_MPa", {})[k] = [round(float(cp[i]), 1), X[i].round(2).tolist()]
        m = (body == 2) & (q[:, 2] > 12.5) & (q[:, 2] < 16.5) & (np.hypot(*(q[:, :2] - K).T) < 3.0)
        A = np.pi * 9
        v = vol[m] / vol[m].sum()
        d["screw"] = dict(tension_N=round(float(v @ sig[m, 2] * A)), shear_N=round(float(np.hypot(v @ sig[m, 4], v @ sig[m, 5]) * A)))
        k = T[body == 1].ravel()
        d["knob_shift_mm"] = f["disp"][np.unique(k)].mean(0).round(4).tolist()
    return d


def main():
    from tools import fe
    out = HERE / "results.json"
    for n in sys.argv[1:]:
        kw = CASES[n]
        c = case(f"TSLOT_{n}", **kw)
        r = fe.solve(c)
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        inc = increments(r) if c.get("contacts") else [(1.0, r.fields())]
        ts = kw.get("Ts", 1000.0)
        d[n] = dict(case=kw, key=r["key"], eq_ok=r["reaction_audit"]["equilibrium_ok"], warnings=r["warnings"], solve_s=r["solve_s"],
                    increments=[dict(Ts_N=round(t * ts, 1), **post(g, c)) for t, g in inc])
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, d[n]["key"], round(r["solve_s"]), "s", flush=True)
        for g in d[n]["increments"]:
            print("  ", json.dumps(g, default=float), flush=True)


if __name__ == "__main__":
    main()
