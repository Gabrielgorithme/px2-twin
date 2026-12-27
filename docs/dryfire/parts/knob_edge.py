"""KNOB-EDGE: the lower edge of the cable knob's hole under the washer, with his CAD's edge and the highest clamp 10 N.m gives (7.8 kN).

    python -m docs.dryfire.parts.knob_edge solve <case> ...   -> knob_edge.json
    python -m docs.dryfire.parts.knob_edge shots              -> knob_edge.json "shots": 25 000 shots
    python -m docs.dryfire.parts.knob_edge cad                -> knob_edge.json "cad": the hole read off the solved STEP, his file's hash

takeup.py's arm end (Tensioner_hole.step, held at y 24), knob and shoulder screw in contact; new here: nut, washer and arm are separate parts.
Nut as washer.py (ISO 4032, seat 8.75 to 11.63 mm across, the smallest), one piece with the thread; washer 24 x 1.8, bore 8.4, 200 HV, elastic here.
The clamp is an overlap `delta`; the clamp it gives is read with 1 N of cable (`clamp*`). Loads and overlap ramp together.
h_ring: size all round the edge. spot: [angle in deg about the hole, size], finer within 0.7 mm there (or the third number). edge: ["r", R] a round, ["c", c] a larger 45 deg edge."""
from __future__ import annotations

import hashlib
import json
import sys

import numpy as np

from docs.dryfire.parts import drawn as DR
from docs.dryfire.parts import geom as G
from docs.dryfire.parts import takeup as TU
from docs.dryfire.parts import tens as T

OUT = DR.HERE / "knob_edge.json"
ZB, RH, CH, TW = 9.0, 5.05, 0.5, 1.8                     # arm's underside, hole's radius, his 0.5 x 45 deg edge, washer's thinnest
C0 = DR.ENDS["hole"]
CAD = "C:/Users/gabri/OneDrive/PX2/Components/Tensioner.SLDPRT"
DELTA = 0.0415                                           # 7.8 kN of clamp, from the clamp cases
B = dict(TU.HT, **TU.BIG, delta=DELTA, mu=0.2, h=0.6, hk=1.4, h_ring=0.3)
CASES = {"clamp06": dict(B, delta=0.06, Ts=1.0), "dry_06": dict(B, delta=0.06), "clamp": dict(B, Ts=1.0), "dry": B,
         "dry_s15": dict(B, spot=[41.0, 0.15]), "dry_s07": dict(B, spot=[41.0, 0.07])}


def build(gmsh, delta=0.0, edge=(), sha="", **p):
    occ = gmsh.model.occ
    with TU.part(TU.HOLE):
        w = DR.wing(gmsh)
    w, _ = occ.intersect(w, [(3, occ.addBox(-260, T.TIP, 0, 90, 60, 40))])
    if edge:
        kind, R = edge
        x, y = C0
        if kind == "c":
            cut = [(3, occ.addCone(x, y, ZB - 0.2, 0, 0, R + 0.2, RH + R + 0.2, RH))]
        else:                                            # a ring less a torus: the round runs smoothly into the wall and the underside
            cut, _ = occ.cut([(3, occ.addCylinder(x, y, ZB - 0.2, 0, 0, R + 0.2, RH + R))], [(3, occ.addTorus(x, y, ZB + R, RH + R, R))])
        w, _ = occ.cut(w, cut)
    with DR.at("hole"):
        knob, old = T.joint(gmsh, p["zt"], ZB, 0.0, zs=19.0, **{k: p[k] for k in ("knob_r", "bore", "kc", "ls", "zg", "m8", "kr", "foot_r", "wash")})
        occ.remove(old, recursive=True)
        s = G.F + T.GAP * T.D
        knob = DR.edges03(gmsh, knob, s, p["zt"], 19.0, p["knob_r"], p["foot_r"], p["bore"])
    RS, RC, DK, K_HEAD = T.M8.values()
    x, y = s
    zt, ze, zn = p["zt"], p["zt"] - p["ls"], ZB + delta - TW                      # zn: the nut's seat
    nut, _ = occ.cut([(3, occ.addCylinder(x, y, zn - 6.8, 0, 0, 6.8, 5.815))], [(3, occ.addCone(x, y, zn - 1.345, 0, 0, 1.345, RC, 4.575))])
    steel, _ = occ.fuse([(3, occ.addCylinder(x, y, ze, 0, 0, p["ls"], RS))], [(3, occ.addCylinder(x, y, zt, 0, 0, K_HEAD, DK)), (3, occ.addCylinder(x, y, zn - 6.8, 0, 0, ze - zn + 6.8, RC))] + nut)
    ring, _ = occ.cut([(3, occ.addCylinder(x, y, zn, 0, 0, TW, 12.0))], [(3, occ.addCylinder(x, y, zn - 1, 0, 0, TW + 2, 4.2))])
    occ.synchronize()
    if [len(q) for q in (w, knob, steel, ring)] != [1, 1, 1, 1]:
        raise RuntimeError(f"bodies {w} {knob} {steel} {ring}")
    old = w + knob + steel + ring                        # bodies are numbered by tag: copies, in order
    new = [occ.copy([q])[0] for q in old]
    occ.remove(old, recursive=True)
    occ.synchronize()
    G.tidy(gmsh, new)
    if [t for _, t in new] != sorted(t for _, t in new) or len(gmsh.model.getEntities(3)) != 4:
        raise RuntimeError(f"body order {new}")


def rim(edge):
    """Radius where the washer stops touching the arm: the edge that is loaded."""
    return RH + (edge[1] if edge else CH)


def case(name, h_ring=0.3, spot=None, edge=(), ep=False, **kw):
    from tools import fe
    with TU.part(TU.HOLE):
        c = DR.case("KE_" + name, ep=ep, **kw)
    a = {k: kw[k] for k in ("zt", "ls", "knob_r", "bore", "kc", "zg", "m8", "kr", "foot_r", "wash", "delta")}
    c["geometry"] = {"py": "docs.dryfire.parts.knob_edge:build", "cache_tag": "k1", "args": dict(a, edge=list(edge), sha=hashlib.sha256(TU.HOLE.read_bytes()).hexdigest()[:16])}
    c["material"].append({"name": "washer steel", "E": 206000.0, "nu": 0.30, "Sy": 384.0})
    r0 = rim(edge)
    r = f"Sqrt((x-({C0[0]}))^2+(y-({C0[1]}))^2)"
    c["fields"].append(f"{h_ring} + 0.35*Max(0, Sqrt(({r}-{r0 - 0.1})^2+(z-{ZB})^2)-0.45)")
    c["refine"] = [b for b in c["refine"] if b["at"][1] > 24.0]
    if spot:
        t = np.radians(spot[0])
        c["refine"].append(dict(at=[C0[0] + r0 * np.cos(t), C0[1] + r0 * np.sin(t), ZB], r=spot[2] if len(spot) > 2 else 0.7, h=spot[1]))
    mu = kw["mu"]
    c["contacts"][2] = fe.contact(c["contacts"][2]["slave"], fe.plane("z", ZB + kw["delta"], body=3), mu=mu, k=T.sc.KC)
    c["contacts"].append(fe.contact(fe.plane("z", ZB + kw["delta"] - TW, body=2), fe.plane("z", ZB + kw["delta"] - TW, body=3), mu=mu, k=T.sc.KC))
    c["first_inc"] = 0.5 if ep else 1.0
    return c


SUB = np.array([[0, 4, 6, 7], [4, 1, 5, 8], [6, 5, 2, 9], [7, 8, 9, 3], [4, 8, 6, 7], [4, 8, 5, 6], [9, 8, 6, 7], [9, 8, 5, 6]])     # C3D10 in 8, equal volumes


def post(g, kw):
    X, tt, b, vm = g["nodes"], g["tets"], g["body"], g["vm"]
    r0, d = rim(kw.get("edge", ())), X[:, :2] - C0
    rr, ang = np.hypot(*d.T), np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    arm = np.isin(np.arange(len(X)), np.unique(tt[b == 0]))
    low = arm & (rr < r0 + 1.5) & (X[:, 2] < ZB + 2.5)
    i = np.flatnonzero(low)[np.argsort(-vm[low])]
    p = i[0]
    ring = low & (abs(rr - r0) < 0.02) & (X[:, 2] < ZB + 0.01)
    o = dict(n_nodes=len(X), edge_peak_MPa=float(vm[p]), at_r_deg_depth=[float(rr[p]), float(ang[p]), float(X[p, 2] - ZB)], next_nodes_MPa=[float(q) for q in vm[i[1:6]]],
             edge_mean_MPa=float(vm[ring].mean()), edge_by_30_deg_MPa={int(a): float(vm[ring & (abs((ang - a + 180) % 360 - 180) < 15)].max()) for a in range(-180, 180, 30)})
    away = arm & (X[:, 1] > 26.0)
    o["arm_anywhere_MPa"] = T.top(X, vm, away, 4)
    # below the edge: the highest value at each depth in the metal, from the loaded corner
    dep = np.hypot(np.maximum(0, abs(rr - r0)), X[:, 2] - ZB)
    o["highest_by_distance_from_the_edge_MPa"] = {f"{a} to {q} mm": float(vm[low & (dep >= a) & (dep < q)].max()) for a, q in ((0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 0.8), (0.8, 1.2))}
    st = tt[b == 0][:, SUB].reshape(-1, 4)
    P = X[st]
    vol = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6
    q, v = P.mean(1), vm[st].mean(1)
    near = (np.hypot(*(q[:, :2] - C0).T) < r0 + 1.5) & (q[:, 2] < ZB + 2.5)
    for lim in (391.0, 460.0):
        m = near & (v > lim)
        o[f"over_{int(lim)}"] = dict(mm3=float(vol[m].sum()), depth_mm=float((P[m][:, :, 2] - ZB).max()) if m.any() else 0.0,
                                     r_mm=[float(np.hypot(*(P[m][:, :, k] - C0[k] for k in (0, 1))).min()), float(np.hypot(*(P[m][:, :, k] - C0[k] for k in (0, 1))).max())] if m.any() else None)
    if "cpress" in g:
        cp = np.nan_to_num(g["cpress"])
        o["pressure_edge_MPa"] = float(cp[low & (X[:, 2] < ZB + 0.01)].max())
    if "peeq" in g:
        o["edge_plastic_strain_pct"] = float(100 * np.nan_to_num(g["peeq"])[low].max())
    # the washer's and the screw's pull
    mid, sig = X[tt[:, :4]].mean(1), g["stress"][tt[:, :4]].mean(1)
    ve = np.abs(np.linalg.det(X[tt[:, 1:4]] - X[tt[:, :1]])) / 6
    S = C0 + T.GAP * T.D
    for k, z0, z1, rad in (("screw_pull_shoulder_N", 12.5, 16.5, 5.0), ("screw_pull_thread_N", 7.6, 11.5, T.M8["RC"])):
        m = (b == 2) & (mid[:, 2] > z0) & (mid[:, 2] < z1) & (np.hypot(*(mid[:, :2] - S).T) < rad)
        o[k] = float(ve[m] @ sig[m, 2] / ve[m].sum() * np.pi * rad**2)
    o["knob_shift_mm"] = g["disp"][np.unique(tt[b == 1])].mean(0).tolist()
    return o


def load():
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


def save(k, v):
    d = load()
    d[k] = v
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def solve(names):
    from tools import fe
    for n in names:
        r = fe.solve(case(n, **CASES[n]), timeout_s=7200, quiet=True)
        t, g = T.sc.increments(r)[-1]
        p = post(g, CASES[n])
        save(n, dict(case=CASES[n], key=r["key"], label="simulated", load_fraction=t, reactions=r["reactions"], equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), warnings=r["warnings"], solve_s=r["solve_s"], **p))
        print("DONE", n, r["key"], round(r["solve_s"]), "s", json.dumps(p, default=float), r["warnings"], flush=True)


def shots():
    """25 000 shots at the edge, no solve of its own: the swing from the clamp alone (0 N) to the whole dry-fire pull (5050 N) stands for every shot, which swings to 1520 N (SHOT-CORD):
    safe side, the edge moves less at less pull. Also given with the swing scaled by 1520 / 5050. Two meshes of one shape: the clamp's stresses are interpolated.
    Goodman as holder_pinhole/shots.py: amplitude = half the von Mises of the tensors' difference, mean = von Mises of their half sum, 338 MPa 0 -> max (rule 24), 529 MPa tensile."""
    from scipy.interpolate import LinearNDInterpolator

    from docs.dryfire.parts.drawn_sub import CACHE
    from tools.fe import ccx
    f, X = {}, {}
    for n in ("clamp", "dry"):
        z = np.load(CACHE / load()[n]["key"] / "fields.npz")
        i = np.unique(z["tets"][z["body"] == 0])
        q = z["nodes"][i]
        m = (np.hypot(*(q[:, :2] - C0).T) < RH + CH + 1.5) & (q[:, 2] < ZB + 2.5)
        X[n], f[n] = q[m], z["stress"][i[m]].astype(float)
    a = LinearNDInterpolator(X["clamp"], f["clamp"])(X["dry"])
    ok = np.isfinite(a).all(1)
    a, b, x = a[ok], f["dry"][ok], X["dry"][ok]
    s0, su, o = 338.0, 529.0, {"label": "simulated, one density", "nodes": int(ok.sum()), "nodes_left_out": int((~ok).sum())}
    for k, w in (("whole 5050 N each shot (bound)", 1.0), ("scaled to 1520 N", 1520.0 / 5050.0)):
        e = a + w * (b - a)
        amp, mean = ccx.von_mises(e - a) / 2, ccx.von_mises((a + e) / 2)
        u = amp / ((s0 / 2) / (1 - s0 / 2 / su)) + mean / su
        i = int(np.argmax(u))
        o[k] = dict(u=float(u[i]), at=x[i].round(2).tolist(), amplitude_MPa=float(amp[i]), mean_MPa=float(mean[i]), largest_amplitude_MPa=float(amp.max()), highest_vm_MPa=float(ccx.von_mises(e).max()))
    save("shots", o)
    print(json.dumps(load()["shots"], indent=1))


def cad():
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    w = occ.importShapes(str(TU.HOLE))
    occ.affineTransform(w, G.AFFINE)
    occ.synchronize()
    f = []
    for d, t in gmsh.model.getEntities(2):
        q = gmsh.model.getBoundingBox(d, t)
        if q[0] > -197 and q[3] < -184 and q[1] > 32 and q[4] < 45:
            f.append([round(v, 3) for v in q])
    gmsh.finalize()
    sha = hashlib.sha256(open(CAD, "rb").read()).hexdigest()
    rec = json.loads((G.REPO / "data/cad_snapshots/2026-12-26_MOUNT-TAKEUP.json").read_text(encoding="utf-8"))["changed_files"]["Components/Tensioner.SLDPRT"]["after"]
    save("cad", dict(label="measured in CAD: file hash; hole faces read off the STEP, frame B, boxes", part_sha256=sha, equals_record_of_12_26=sha == rec, hole_faces=f))
    print(load()["cad"])


if __name__ == "__main__":
    {"cad": cad, "shots": shots, "solve": lambda: solve(sys.argv[2:])}[sys.argv[1]]()
