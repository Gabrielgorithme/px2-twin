"""KNOB-B-MESH: is the glued thread a safe stand-in for the real one? A 5 degree slice of knob and screw under the screw's pull alone: real M6 x 1 profile in contact on its flanks, beside the same slice glued at D5.06.

    python -m docs.dryfire.knob_mesh.realthread      -> realthread.json
Rings instead of a helix. Knob: root at D6.0, its corners rounded R0.05 or R0.10 (a tap's root is not specified), D5.0 tap hole, thread from z 15. Screw: root R0.125 (ISO 898-1 least for 1 mm pitch), crest D5.9.
The knob is whole (spigot, foot, closed top; rope groove left out) and stands on its foot at z 19 as on the arm, pulled down by 4200 N at z 13.25. Axis at the origin, heights of frame B. Simulated, assumed friction 0.2."""
import json
import sys
from pathlib import Path

import numpy as np

OUT, PULL, RI, RC, Z0, Z1, ZT, ZE, BL = Path(__file__).with_suffix(".json"), 4200.0, 0.5, 8.8, 13.25, 23.5, 15.0, 18.25, 22.2
BODY = [(3.2, 13.6, 0), (5.8, 13.6, 0), (6.5, 14.3, 0), (6.5, 19.0, 0.4), (RC, 19.0, 0), (RC, Z1, 0), (RI, Z1, 0), (RI, BL, 0)]
ANG, TAN, GAP = np.radians(5.0), np.tan(np.radians(30)), 0.02
CASES = {"glued": dict(glued=True), "real, root R0.05": dict(R=0.05), "real, root R0.10": dict(R=0.10), "real, root R0.05, thread 0.3 later": dict(R=0.05, first=15.7),
         "real, root R0.05, screw's bevelled end": dict(R=0.05, point=True), "real, root R0.10, screw's bevelled end": dict(R=0.10, point=True)}      # the partly formed tooth in the screw's last pitch (ISO 4753 bevel, 45 degrees from D5.9 at z 18.25), left out of the others


def rounded(P):
    """[(r, z, radius), ...] -> curve pieces: ('l', a, b) and ('a', a, centre, b)."""
    n, q, out = len(P), [], []
    for i, (x, z, rad) in enumerate(P):
        p, a, b = np.array([x, z]), np.array(P[i - 1][:2]), np.array(P[(i + 1) % n][:2])
        u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
        if not rad:
            q.append((p, None, p))
            continue
        half = np.arccos(np.clip(u @ v, -1, 1)) / 2
        w = (u + v) / np.linalg.norm(u + v)
        q.append((p + u * rad / np.tan(half), p + w * rad / np.sin(half), p + v * rad / np.tan(half)))
    for i, (s, c, e) in enumerate(q):
        if c is not None:
            out.append(("a", s, c, e))
        t = q[(i + 1) % n][0]
        if np.linalg.norm(t - e) > 1e-9:
            out.append(("l", e, t))
    return out


def turn(gmsh, P):
    occ = gmsh.model.occ
    pts = {}

    def pt(p):
        k = tuple(np.round(p, 7))
        if k not in pts:
            pts[k] = occ.addPoint(k[0], 0, k[1])
        return pts[k]
    c = [occ.addLine(pt(s[1]), pt(s[2])) if s[0] == "l" else occ.addCircleArc(pt(s[1]), pt(s[2]), pt(s[3])) for s in rounded(P)]
    f = occ.addPlaneSurface([occ.addCurveLoop(c)])
    return [q for q in occ.revolve([(2, f)], 0, 0, 0, 0, 0, 1, ANG) if q[0] == 3]


def centres(first):
    return [first + k for k in range(-2, 4) if first + k + 0.42 < ZE + 0.2 and first + k - 0.42 > Z0]


def build(gmsh, glued=False, R=0.05, first=15.4, point=False):
    occ = gmsh.model.occ
    if glued:
        k = turn(gmsh, BODY + [(2.53, BL, 0), (2.53, ZT, 0), (3.2, ZT, 0)])
        s = turn(gmsh, [(RI, Z0, 0), (2.53, Z0, 0), (2.53, ZE, 0), (RI, ZE, 0)])
        occ.fragment(k, s)
    else:
        w = lambda r: 0.0625 + (3.0 - r) * TAN  # noqa: E731    half width of the screw's tooth at radius r
        inner = [(2.5, ZT, 0)]
        for c in centres(first) + ([first + 3.0] if point else []):
            if c - w(2.5) > ZT:
                inner += [(2.5, c - w(2.5), 0), (3.0, c - w(3.0), R), (3.0, c + w(3.0) + GAP, R), (2.5, c + w(2.5) + GAP, 0)]
        k = turn(gmsh, BODY + [(2.5, BL, 0)] + inner[::-1] + [(3.2, ZT, 0)])
        outer = [(2.387, Z0, 0)]
        for c in centres(first):
            outer += [(2.387, c - w(2.387), 0.125 if c > Z0 + 0.9 else 0), (2.95, c - w(2.95), 0), (2.95, c + w(2.95), 0), (2.387, c + w(2.387), 0.125 if c + 1 < ZE else 0)]
        end = [(2.387, ZE + 0.2, 0), (RI, ZE + 0.2, 0)]
        if point:                                                # lower flank whole up to the bevel, then down the bevel
            c = first + 3.0
            # lower flank z = c - w(r) meets the bevel z = ZE + 2.95 - r
            rb = (ZE + 2.95 - c + 0.0625 + 3.0 * TAN) / (1 + TAN)
            end = [(2.387, c - w(2.387), 0), (rb, c - w(rb), 0), (2.2, ZE + 0.75, 0), (RI, ZE + 0.75, 0)]
        s = turn(gmsh, outer + end + [(RI, Z0, 0)])
    occ.synchronize()
    v = sorted(t for _, t in gmsh.model.getEntities(3))
    if len(v) != 2 or gmsh.model.getBoundingBox(3, v[0])[3] < 5:
        raise RuntimeError(f"bodies {v}")


def first_groove(kw):
    return next(c for c in centres(kw.get("first", 15.4)) if c - 0.351 > ZT)


def case(name, h):
    from tools import fe
    kw = CASES[name]
    al, st = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}, {"name": "steel 10.9", "E": 210000.0, "nu": 0.30, "Sy": 940.0}
    rr = "Sqrt(x^2+y^2)"
    spots = [(2.53, ZT), (2.53, ZE)] if kw.get("glued") else [(3.0, c) for c in centres(kw.get("first", 15.4)) if c - 0.351 > ZT]
    f = [f"{h if (kw.get('glued') or i == 0) else 2 * h} + 0.25*Max(0, Sqrt(({rr}-{r})^2+(z-{z})^2)-{0 if kw.get('glued') else 0.16})" for i, (r, z) in enumerate(spots)]
    if not kw.get("glued"):
        f.append(f"0.08 + 0.4*Max(0, Abs({rr}-2.7)-0.35) + 0.4*Max(0, {ZT - 0.3}-z) + 0.4*Max(0, z-{ZE + 0.2})")
    n = [float(-np.sin(ANG)), float(np.cos(ANG)), 0.0]
    side = {"plane": ["y", 0.0]}
    far = {"box": [[0, 0, Z0 - 1], [RC + 1, 1, Z1 + 1]], "normal": n, "centroid": True}
    ar = ANG / 2 * ((2.53 if kw.get("glued") else 2.387)**2 - RI**2)
    ax = [[0, 0, 0], [0, 0, 1]]
    c = dict(name="KBM_slice2_" + "".join(q if q.isalnum() else "_" for q in name) + f"_{int(h * 1000)}", h=0.5, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, fields=f, material=[al, st], refine=[dict(at=[spots[0][0], 0.0, spots[0][1]], r=0.0, h=h)],
             geometry={"py": "docs.dryfire.knob_mesh.realthread:build", "cache_tag": "s2", "args": kw},
             fix=[fe.fix(side, "y", cyl=ax), fe.fix(far, "y", cyl=ax), fe.fix(fe.plane("z", 19.0, body=0, box=[[7.1, -1, 18.9], [9, 2, 19.1]]), "z")],
             loads=[fe.pressure(fe.plane("z", Z0, body=1), -PULL * ANG / 2 / np.pi / ar)], first_inc=0.25)
    if not kw.get("glued"):
        box = [[0, -1, ZT + 0.01], [2.98, 1, ZE + (0.6 if kw.get("point") else 0.2)]]
        flank = lambda b: {"box": box, "normal": None, "body": b, "centroid": True}  # noqa: E731
        c["contacts"] = [fe.contact({**{k: v for k, v in flank(1).items() if v is not None}}, {**{k: v for k, v in flank(0).items() if v is not None}}, mu=0.2, k=20 * 71700.0)]
    return c


def read(name, r):
    from docs.dryfire.knob_b import model as B
    from tools.fe import ccx
    from tools.fe.twin import interpolate
    kw = CASES[name]
    f = B.T.sc.increments(r)[-1][1] if not kw.get("glued") else r.fields()
    X, vm, half = f["nodes"], f["vm"], ANG / 2
    kn = np.zeros(len(X), bool)
    kn[np.unique(f["tets"][f["body"] == 0])] = True
    rr = np.hypot(X[:, 0], X[:, 1])
    T4 = f["tets"][f["body"] == 0][:, :4]
    tri = np.sort(np.concatenate([T4[:, c] for c in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))]), axis=1)
    tri, n_ = np.unique(tri, axis=0, return_counts=True)
    m3 = X[tri[n_ == 1]]
    ang = np.arctan2(m3[..., 1], m3[..., 0])
    m3 = m3[~((ang < 1e-4).all(1) | (ang > ANG - 1e-4).all(1))]  # free and pressed faces, not the slice's two sides
    skin = np.concatenate([np.einsum("k,nkj->nj", q, m3) for q in ([1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3] * 3, [.5, .5, 0], [.5, 0, .5], [0, .5, .5])])
    skin = np.stack([np.hypot(skin[:, 0], skin[:, 1]), skin[:, 2]], 1)

    def depth(P, d=0.0):                                         # highest vM at points (r, z), on the middle of the slice; d: only where no other face is nearer than that (another notch's metal)
        P = [p for p in P if not d or np.linalg.norm(skin - p, axis=1).min() > 0.9 * d]
        v, off = interpolate(f["nodes"], f["tets"][f["body"] == 0], f["stress"].astype(float), np.array([[a * np.cos(half), a * np.sin(half), z] for a, z in P]))
        return round(float(ccx.von_mises(v)[off < 0.02].max()), 1)
    def corner():                                                # the free bore's square floor corner, r 3.2 at z 15: a notch of its own
        return {f"at {d} mm": depth([(3.2 + d * np.cos(q), ZT + d * np.sin(q)) for q in np.radians(np.linspace(-80, 100, 13))]) for d in (0.41, 0.13)}
    o = {}
    if kw.get("glued"):
        o["bore's corner, D6.4"] = corner()
        for n, z0, t in (("first", ZT, np.linspace(8, 82, 9)), ("last", ZE, np.linspace(-82, 82, 17))):
            m = kn & (np.hypot(rr - 2.53, X[:, 2] - z0) < 0.3)
            o[n] = dict(peak=round(float(vm[m].max()), 1), **{f"at {d} mm": depth([(2.53 + d * np.cos(q), z0 + d * np.sin(q)) for q in np.radians(t)]) for d in (0.41, 0.13, 0.065)})
        return o
    o["bore's corner, D6.4"] = corner()
    R = kw["R"]
    for i, c in enumerate(q for q in centres(kw.get("first", 15.4)) + ([18.4] if kw.get("point") else []) if q - 0.351 > ZT):
        m = kn & (np.hypot(rr - 3.0, X[:, 2] - c) < 0.16)
        # the root's two rounded corners and its flat, and the metal behind them
        half_w = 0.0625
        C = [(3.0 - R, c - half_w + R * np.tan(np.radians(30)), np.linspace(-60, 0, 7)), (3.0 - R, c + half_w + GAP - R * np.tan(np.radians(30)), np.linspace(0, 60, 7))]
        o[f"thread {i + 1}"] = dict(peak=round(float(vm[m].max()), 1), **{f"at {d} mm": depth([(a + (R + d) * np.cos(q), z + (R + d) * np.sin(q)) for a, z, t in C for q in np.radians(t)], d) for d in (0.41, 0.13, 0.065)})
    return o


def main(names, hs):
    from tools import fe
    for n in names:
        for h in hs:
            r = fe.solve(case(n, h), where="local", timeout_s=1500, quiet=True)
            o = dict(key=r["key"], n_nodes=r["n_nodes"], solve_s=r["solve_s"], warnings=r["warnings"], reactions=r["reactions"], **read(n, r))
            d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated, slice under the screw's pull alone; vM MPa in the knob"}
            d.setdefault(n, {})[f"{h:g} mm"] = o
            OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print("DONE", n, h, o, flush=True)


if __name__ == "__main__":
    main([list(CASES)[int(k)] for k in sys.argv[1].split(",")], [float(q) for q in sys.argv[2:]])
