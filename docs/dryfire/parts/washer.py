"""HOLDER-PINHOLE: does an ordinary 200 HV large washer (ISO 7093-1, 24 x 2) hold under the cable knob's M8 nut in a dry fire?

    python -m docs.dryfire.parts.washer      -> washer.json
A quarter of nut, washer and arm (7075, the hole's 10.1 mm with a 0.3 mm edge), real contact, friction 0.15 assumed. The screw pulls 13 650 N, the highest tension in takeup.json (hole_big, 9.2 kN
of clamp, over the 7.8 kN the torque gives: safe side). Washer at its thinnest, 1.8 mm. Nut: ISO 4032, seat 8.75 to 11.63 mm across (its smallest). 453 MPa was read where the nut and the washer
are one piece in the old model: a sharp inside corner, not a contact. Washer's curve assumed: 200 HV is about 640 MPa of tensile strength (ISO 18265); first yield taken low, 0.6 of it."""
import json
from pathlib import Path

import numpy as np

from tools import fe

N, T, OUT = 13650.0, 1.8, Path(__file__).with_name("washer.json")
CURVE = {"200HV": [[384.0, 0.0], [640.0, 0.08], [660.0, 0.5]]}


def build(gmsh, t=T):
    occ = gmsh.model.occ
    q = lambda z, h: (3, occ.addBox(0, 0, z, 20, 20, h))  # noqa: E731

    def ring(ri, ro, z, h, cones=()):
        a, _ = occ.cut([(3, occ.addCylinder(0, 0, z, 0, 0, h, ro))], [(3, occ.addCylinder(0, 0, z - 1, 0, 0, h + 2, ri))] + list(cones))
        return occ.intersect(a, [q(z - 1, h + 2)])[0]
    ring(5.05, 14.0, -10.0, 10.0, [(3, occ.addCone(0, 0, -0.3, 0, 0, 0.5, 5.05, 5.55))])
    ring(4.2, 12.0, 0.0, t)
    ring(3.4, 5.815, t, 6.8, [(3, occ.addCone(0, 0, t - 0.2, 0, 0, 1.175, 4.575, 3.4))])
    occ.synchronize()


def case(hv, h, edge=0.0):
    steel = {"E": 206000.0, "nu": 0.3, "Sy": CURVE[hv][0][0], "plastic": CURVE[hv]}
    return dict(name=f"HP_washer_{hv}_{int(h * 100)}" + (f"_e{int(edge * 100)}" if edge else ""), geometry={"py": "docs.dryfire.parts.washer:build", "args": {"t": T}},
                material=["7075-T6", steel, {"E": 206000.0, "nu": 0.3, "Sy": 640.0}], h=1.2, refine=[dict(at=[0, 0, T / 2], r=6.6, h=h)] + ([dict(at=[5.35 * 0.7071, 5.35 * 0.7071, 0.0], r=0.8, h=edge)] if edge else []), converge=False, first_inc=0.1,
                fix=[fe.fix(fe.plane("x", 0.0), "x"), fe.fix(fe.plane("y", 0.0), "y"), fe.fix(fe.plane("z", -10.0), "z")],
                loads=[fe.force(fe.cyl([0, 0, 0], [0, 0, 1], 3.4, body=2, tol=0.02), [0, 0, -N / 4])],
                contacts=[fe.contact(fe.plane("z", 0.0, body=1), fe.plane("z", 0.0, body=0), mu=0.15, k=2e5), fe.contact(fe.plane("z", T, body=2), fe.plane("z", T, body=1), mu=0.15, k=2e5)])


def main():
    out = {}
    for hv, h, edge in (("200HV", 0.45, 0.0), ("200HV", 0.32, 0.0), ("200HV", 0.45, 0.2), ("200HV", 0.45, 0.13)):      # edge: finer at one place of the arm's edge under the washer
        r = fe.solve(case(hv, h, edge), where="local", quiet=True)
        f = r.fields()
        X, tt, b, vm, u = f["nodes"], f["tets"], f["body"], f["vm"], f["disp"]
        on = [np.isin(np.arange(len(X)), np.unique(tt[b == i])) for i in range(3)]
        rr = np.hypot(X[:, 0], X[:, 1])
        near = np.linalg.norm(X - [5.35 * 0.7071, 5.35 * 0.7071, 0.0], axis=1) < 0.7
        top = lambda m: dict(MPa=float(vm[m].max()), at_r_z=[float(rr[m][vm[m].argmax()]), float(X[m][vm[m].argmax(), 2])])  # noqa: E731
        row = dict(label="simulated", key=r["key"], nodes=len(X), reactions=r["reactions"], warnings=r["warnings"], washer=top(on[1]), arm=top(on[0]), arm_edge_at_45_deg=top(on[0] & near), nut_seat=top(on[2] & (X[:, 2] < T + 1.5)),
                   washer_under_nut_down_mm=float(-u[on[1] & (np.abs(X[:, 2] - T) < 1e-3) & (rr < 5.8), 2].mean()), washer_rim_up_mm=float(u[on[1] & (rr > 11.9), 2].mean()),
                   fields=sorted(f.files if hasattr(f, "files") else f))
        for k in f:
            if "peeq" in k.lower():
                p = np.asarray(f[k])
                row["washer_plastic_strain_pct"] = float(100 * p[on[1]].max()) if len(p) == len(X) else None
                P = X[tt[:, :4]]
                vol = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6
                row["washer_share_over_0.2pct"] = float(vol[(b == 1) & (p[tt].mean(1) > 0.002)].sum() / vol[b == 1].sum())
        out[f"{hv} h{h}" + (f" edge {edge}" if edge else "")] = row
        print(hv, h, json.dumps(row, default=str), flush=True)
        OUT.write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
