"""LIMBCLAMP-ONE: the limb's real end sitting in the clamp with 0.10 mm of play, in contact, today's clamp (plastic spacer) beside the one-piece one.

Built on the ahead session's psmall.py, on the corrected shape. Clamp held in its axle seat; limb stub 30 x 5 with R2.5 edges, 30 mm long, leaning
across its play as the load seats it; friction 0.15. Loads on one clamp: half the axle force F, and the sideways twist `yaw` the axle's bending puts
in the limb's end (docs/axle_bend/model.py joint(), limb taken as rigidly held in the clamp: an upper value).
Limb stub isotropic, E 37 GPa; with 12 GPa (:E12, nearer its stiffness across the fibres) the pressures on its sides do not fall. Spacer POM, E 2800 MPa, joined to the walls.

    python -m docs.limbclamp_one.pocket yaw                        -> the twist, printed and kept in pocket.json
    python -m docs.limbclamp_one.pocket new:shot old:shot new:dry old:dry [new:shot:0.7] ...     -> pocket.json     (:mesh factor)
Simulated, one density unless a mesh factor says otherwise."""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

from docs.dryfire.clamp_bore import bore as B
from docs.fe.crosscheck.fe_bow import TIP_DIRS
from docs.limbclamp_one.clamp import HERE, NOW, REPO, SPACER, R, clamp
from tools import fe
from tools.fe.memgate import wait_for_memory

PX, PY, RB, GAP, XL, PLAY = B.PX, B.PY - 0.1, B.RB, 0.002, 33.0, 0.10
STATES = {"shot": ("shot_peak_154gr", 1814.5, 229.7), "dry": ("dry_fire", 4750.0, 230.2)}
OUT = HERE / "pocket.json"
LEADS = {"lead": (15.0, 20.0)}        # the pocket opening on R20 over its last 5 mm, all round, in place of the R1.5
WHERE = os.environ.get("LC_WHERE", "winder")


def yaw(state):
    """Twist about the limb's flat normal at its clamped end, N mm, from AXLE-BEND's joint (its own source, one line added to give it out)."""
    import types
    from docs.axle_bend import model as M

    src = open(M.__file__, encoding="utf-8").read()
    mark = '        out["face_to_cam_mm"]'
    assert src.count(mark) == 1
    add = ("        F3_ = F2 * f\n        mc_ = v[0] * b + v[1] * f + np.cross((ZC - Z_LIMB) * np.array([0, 0, 1.0]), F3_)\n"
           "        out['on_limb_tn'] = [float(mc_ @ L.R0[-1][:, 0]), float(mc_ @ L.R0[-1][:, 1])]\n")
    m = types.ModuleType("axle_bend_joint")
    m.__file__ = M.__file__
    sys.modules[m.__name__] = m
    exec(compile(src.replace(mark, add + mark), M.__file__, "exec"), m.__dict__)
    st, F, a = STATES[state]
    s = json.loads((REPO / "docs/fe/limb/fe_limb_results.json").read_text(encoding="utf-8"))["states"][st]
    return m.joint(s, F, a, d=6.0, E_ax=230e3)["on_limb_tn"]


def build(gmsh, shape="new"):
    occ = gmsh.model.occ
    if shape == "old":
        occ.importShapes(str(NOW))
    else:
        clamp(occ, lead=LEADS.get(shape))
    h, w = (2 * R - PLAY) / 2, 15.0
    limb, _ = occ.fuse([(3, occ.addBox(0, -h, -(w - h), XL - 3, 2 * h, 2 * (w - h)))], [(3, occ.addCylinder(0, 0, s * (w - h), XL - 3, 0, 0, h)) for s in (-1, 1)])
    occ.synchronize()
    bb = (-0.01, -h - 0.01, -w - 0.01, 0.01, h + 0.01, w + 0.01)
    e = [t for _, t in gmsh.model.getEntitiesInBoundingBox(*bb, 1)]
    faces = [t for _, t in gmsh.model.getEntitiesInBoundingBox(*bb, 2)]
    limb = occ.chamfer([limb[0][1]], e, faces * len(e), [0.4] * len(e), removeVolume=True)
    occ.translate(limb, 3.0, 0, 0.05)
    occ.rotate(limb, 3.4, h, 0, 0, 0, 1, -math.atan2(PLAY + 2 * GAP, 12.0 if shape in LEADS else 15.1))
    occ.synchronize()
    occ.translate(limb, 3.0 - GAP - occ.getBoundingBox(*limb[0])[0], R - h + GAP, 0)
    if shape == "old":
        s = [x for x in occ.importShapes(str(SPACER)) if x[0] == 3]
        occ.rotate(s, 0, 0, 0, 0, 1, 0, math.pi / 2)
        occ.translate(s, 10, 0, 17.583)
    occ.synchronize()


def case(shape, state, mesh=1.0, twist=None, mu=0.15, E=37000.0):
    F = STATES[state][1]
    V, N, L = TIP_DIRS["brace"]
    v, n = 0.5 * V / L * F, 0.5 * N / L * F
    x1, x2, zc = 22.0, 30.0, 7.0
    b = (-PY * n - (x1 - PX) * v) / (x2 - x1)
    My = yaw(state)[1] if twist is None else twist

    def sides(box, body):
        return [{"box": box, "normal": q, "body": body, "centroid": True} for q in ([0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1])]
    end = lambda bx, nx, bd: {"box": bx, "normal": [nx, 0, 0], "body": bd, "centroid": True}  # noqa: E731
    con = [fe.contact(sides([[2.9, -3.2, -15.3], [20.0, 3.2, 15.3]], 1), sides([[3.02, -3.3, -15.2], [19.6, 3.3, 13.0 if shape == "old" else 15.3]], 0), mu=mu, k=5 * E),
           fe.contact(end([[2.8, -2.7, -15.3], [3.3, 2.7, 15.3]], -1, 1), end([[2.98, -2.7, -15.3], [3.02, 2.7, 15.3]], 1, 0), mu=mu, k=5 * E)]
    mats, allow, ties = ["7075-T6", dict(name="limb", E=E, nu=0.3, Sy=None)], [460.0, 1000.0], []
    if shape == "old":
        mats.append(dict(name="POM", E=2800.0, nu=0.35, Sy=65.0))
        allow.append(65.0)
        for s in (1, -1):
            y = s * 2.55
            ties.append(fe.tie({"box": [[-0.1, y - 0.01, 14.0], [20.1, y + 0.01, 22.7]], "body": 2}, {"box": [[-0.1, y - 0.01, 13.0], [20.1, y + 0.01, 22.7]], "normal": [0, -s, 0], "body": 0}))
        con.append(fe.contact(sides([[2.9, -3.2, 12.0], [20.0, 3.2, 15.3]], 1), {"box": [[-0.1, -2.56, 14.3], [20.1, 2.56, 17.8]], "normal": [0, 0, -1], "body": 2, "centroid": True}, mu=mu, k=5 * 2800.0))
    flat = lambda x: {"box": [[x - 1.6, -3.2, -12.4], [x + 1.6, 3.2, 12.5]], "normal": [0, 1, 0], "body": 1, "centroid": True}  # noqa: E731
    half = lambda s: end([[XL - 0.6, -3.5, -16 if s < 0 else 0.0], [XL + 0.6, 3.5, 0.0 if s < 0 else 16.0]], 1, 1)  # noqa: E731
    loads = [fe.force(flat(x1), [0, -(v - b), 0]), fe.force(flat(x2), [0, -b, 0]), fe.force(half(-1), [-n / 2 - My / (2 * zc), 0, 0]), fe.force(half(1), [-n / 2 + My / (2 * zc), 0, 0])]
    refine = [dict(at=[10, -5, -11.0], r=3, h=1.4 * mesh)] + [dict(at=[x, 0, z], r=2.0, h=0.95 * mesh) for x in (4.5, 8, 11.5, 15, 18.5) for z in (-13.2, 13.4)]
    refine += [dict(at=[18.5, -2.5, z], r=1.6, h=1.1 * mesh) for z in (-10, -6, -2, 2, 6, 10)]
    return dict(name=f"LCP_{shape}_{state}_m{int(100 * mesh)}" + ("" if twist is None else f"_y{twist:.0f}") + ("" if E == 37000.0 else f"_E{E / 1000:.0f}"), geometry=dict(py="docs.limbclamp_one.pocket:build", args=dict(shape=shape), cache_tag="lcp1"),
                material=mats, h=3.0, curvature=0, algo3d=10, refine=refine, ties=ties, contacts=con, loads=loads, first_inc=0.05, allowable=allow, clamp_skip=0.0, converge=False,
                fix=[fe.fix({**fe.cyl([PX, PY, 0], [0, 0, 1.0], RB, tol=0.05), "box": [[6.5, -7.7, -17.1], [13.5, -4.5, -8.9]]}, "xyz"), fe.stabilize([XL - 0.3, 2.4, 0.0], "y", body=1)])


def post(r):
    f = r.fields()
    X, T, o = f["nodes"], f["tets"], {}
    reg = {0: {"free end z>12.5": lambda x: (x[:, 2] > 12.5) & (x[:, 0] > 4), "cam-side end": lambda x: (x[:, 2] < -12.5) & (x[:, 0] > 4) & (x[:, 1] > -2.6),
               "far wall": lambda x: (abs(x[:, 2]) < 12.5) & (x[:, 1] > 2.5) & (x[:, 0] > 4), "axle-side wall z>-7": lambda x: (x[:, 2] > -7) & (x[:, 2] < 12.5) & (x[:, 1] < -2.5) & (x[:, 0] > 4)},
           1: {"edge at the free end": lambda x: (x[:, 2] > 12) & (x[:, 0] < 20.5), "edge at the cam side": lambda x: (x[:, 2] < -12) & (x[:, 0] < 20.5)}, 2: {"all": lambda x: x[:, 0] > -1}}
    for b, name in ((0, "clamp"), (1, "limb"), (2, "spacer")):
        i = np.unique(T[f["body"] == b])
        if not len(i):
            continue
        x, v = X[i], f["vm"][i]
        s = np.linalg.eigvalsh(np.asarray(f["stress"][i], float)[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3))
        for k, m in reg[b].items():
            m = m(x)
            j, q = np.argmax(np.where(m, v, -1)), np.argmax(np.where(m, s[:, 2], -1e9))
            o[f"{name}: {k}"] = dict(vm_MPa=round(float(v[j]), 1), at=x[j].round(1).tolist(), tension_MPa=round(float(s[q, 2]), 1), tension_at=x[q].round(1).tolist(), compression_MPa=round(float(s[m, 0].min()), 1))
    if "cpress" in f:
        i = np.unique(T[f["body"] == 1])
        x, p = X[i], np.nan_to_num(f["cpress"])[i]
        side = x[:, 0] > 3.5
        for k, m in {"free end's patch, z over 10": side & (x[:, 2] > 10), "cam-side end, z under -10": side & (x[:, 2] < -10),
                     "mouth between them": side & (abs(x[:, 2]) <= 10), "end face and its rim": ~side}.items():      # no gap: the peak sits on the line z 12.55
            j = np.argmax(np.where(m, p, -1))
            o[f"pressure on the limb: {k}"] = dict(MPa=round(float(p[j]), 1), at=x[j].round(1).tolist())

    def rigid(i):
        r_, A = X[i] - np.array([11, 0, 0]), np.zeros((3 * len(i), 6))
        for k in range(3):
            A[k::3, k] = 1
        A[0::3, 4], A[0::3, 5], A[1::3, 3], A[1::3, 5], A[2::3, 3], A[2::3, 4] = r_[:, 2], -r_[:, 1], -r_[:, 2], r_[:, 0], r_[:, 1], -r_[:, 0]
        return np.linalg.lstsq(A, f["disp"][i].ravel(), rcond=None)[0]
    a, c = np.unique(T[f["body"] == 1]), np.unique(T[f["body"] == 0])
    d = rigid(a[X[a][:, 0] < 20]) - rigid(c[(X[c][:, 1] > -5) & (X[c][:, 2] > -12)])
    o["limb against clamp"] = dict(shift_xyz_mm=d[:3].round(3).tolist(), turn_xyz_deg=np.degrees(d[3:]).round(3).tolist())
    return o


def main():
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated"}
    for a in sys.argv[1:]:
        if a == "yaw":
            d["twist_on_limb_end_Nmm"] = {s: [round(x) for x in yaw(s)] for s in STATES}
            print(d["twist_on_limb_end_Nmm"], flush=True)
        else:
            q = a.split(":")
            Es = [float(x[1:]) * 1000 for x in q[2:] if x[0] == "E"]
            c = case(q[0], q[1], next((float(x) for x in q[2:] if x[0] != "E"), 1.0), **({"E": Es[0]} if Es else {}))
            where = next((w for w in ("local", "winder") if fe.is_cached(c, where=w)), WHERE)
            if where == "local" and not fe.is_cached(c, where="local"):
                print("gate", wait_for_memory(2.5, hold_s=20), flush=True)
            r = fe.solve(c, where=where, timeout_s=5400, quiet=True)
            d = json.loads(OUT.read_text(encoding="utf-8"))          # another case may have finished meanwhile
            d[a] = dict(key=r["key"], n_nodes=r["n_nodes"], solve_s=r["solve_s"], equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"], warnings=r["warnings"], spots=post(r))
            print("DONE", a, json.dumps(d[a], default=float), flush=True)
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
