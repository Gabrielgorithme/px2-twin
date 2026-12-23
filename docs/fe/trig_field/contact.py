"""TRIGGER-FIELD: contact pressure of the sear roller (steel, r 3.5) on the release block's R4 face, latched at 600 N.

A 0.1 mm slice in plane strain, cut from the saved block (frame turned so its back is x = const, docs/fe/trig_cheek/
cheek_fe.py), real frictionless contact against half a roller. The roller's flat is pushed by a set travel; the pressure is read
at the force that comes out and scaled to N_st 420.4 N on 5.4 mm by the square root of the load (line contact).
Two densities at the contact, then compared with the hand value (Hertz, TRIG-SELFHOLD: 890 MPa, u 0.84 on 1063 MPa).
    python docs/fe/trig_field/contact.py          -> contact.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from docs.fe.trig_cheek import cheek_fe as C  # noqa: E402
from px2_twin.core.allowables import SY_7075_MPA as SY  # noqa: E402
from tools import fe  # noqa: E402

BLOCK = "docs/cad/TRIG-SELFHOLD/TriggerReleaseBlock_saved.step"
T, R = 0.1, 3.5
Q600 = 420.4 / 5.4                                      # N per mm of roller
LIMIT = 2.31 * SY                                       # shakedown limit of a line contact (TRIG-NOBLOCK)
N = np.array(C.LATCH_N) / np.hypot(*C.LATCH_N)
P = np.array(C.LATCH_P)


def geo(gmsh, step=BLOCK):
    occ = gmsh.model.occ
    b = occ.importShapes(str(ROOT / step))
    occ.rotate(b, 0, 0, 0, 0, 0, 1, C.A)
    occ.intersect(b, [(3, occ.addBox(5, -10, 0, 30, 30, T))])
    o = P - R * N
    d = occ.addCylinder(float(o[0]), float(o[1]), 0, 0, 0, T, R)
    occ.intersect([(3, d)], [(3, occ.addBox(float(o[0]), float(o[1]) - 5, 0, 5, 10, T))])
    occ.synchronize()


def case(h, travel):
    o = P - R * N
    near = [[float(P[0]) - 0.3, float(P[1]) - 0.35, -0.01], [float(P[0]) + 0.3, float(P[1]) + 0.35, T + 0.01]]
    d = f"Sqrt(Max(0,Abs(x-({P[0]:.4f}))-0.03)^2+Max(0,Abs(y-({P[1]:.4f}))-0.09)^2)"
    roller = {**fe.cyl([float(o[0]), float(o[1]), 0], [0, 0, 1], R, tol=0.01), "box": near, "body": 1}
    return dict(name=f"trigfield_contact_h{round(h * 1e4)}_t{round(travel * 1e5)}",
                geometry={"py": "docs.fe.trig_field.contact:geo", "cache_tag": "c1"},
                material=[{"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": SY}, {"name": "roller", "E": 210000.0, "nu": 0.30, "Sy": 2000.0}],
                h=0.5, curvature=0, fields=[f"Min(0.5, {h}+0.3*{d})"], second_order_linear=1, high_order_optimize=0,
                refine=[{"at": [float(P[0]), float(P[1]), T / 2], "r": 0.05, "h": h}],
                fix=[fe.fix({"plane": ["x", C.X_BACK], "tol": 2e-3, "body": 0}, "xy", label="back"),
                     fe.fix([fe.plane("z", 0.0), fe.plane("z", T)], "z", label="plane strain"),
                     fe.fix({"plane": ["x", float(o[0])], "tol": 1e-3, "body": 1}, "x", value=float(travel), label="push"),
                     fe.fix({"plane": ["x", float(o[0])], "tol": 1e-3, "body": 1}, "y", label="roller guide")],
                contacts=[fe.contact(roller, {"box": near, "body": 0, "normal": [-1, 0, 0]}, k=1.5e7)],
                peak_in={"box": near, "body": 0}, clamp_skip=0.0, converge=False)


def main():
    rows, travel = [], 0.0055
    for h in (0.012, 0.012, 0.008):
        r = fe.solve(case(h, travel), timeout_s=2400)
        f = r.fields()
        F = float(np.hypot(*np.array(r["reactions"]["FIX0"], float)[:2]))
        q = F / T
        ids = np.unique(f["tets"][f["body"] == 1])
        cp, X = np.asarray(f["cpress"]).ravel()[ids], f["nodes"][ids]
        i = int(np.argmax(cp))
        s = cp > 0.02 * cp.max()
        k = math.sqrt(Q600 / q)
        rows.append({"key": r["key"], "nodes": int(r["n_nodes"]), "h_mm": h, "travel_mm": travel, "N_per_mm": round(q, 2),
                     "cpress_MPa": round(float(cp[i]), 1), "at": np.round(X[i], 3).tolist(),
                     "half_width_mm": round(float(np.ptp(X[s][:, 1]) / 2), 4), "p0_at_420.4N_MPa": round(float(cp[i]) * k, 1),
                     "u_shakedown": round(float(cp[i]) * k / LIMIT, 3), "block_vm_MPa": round(r.peak_vm * k, 1), "scale": round(k, 4),
                     "penetration_mm": r.get("max_penetration")})
        print(rows[-1], flush=True)
        travel = round(travel * (Q600 / q) ** 0.95, 5)
    out = {"labels": "simulated, contact, plane strain, elastic; limit 2.31 x 460 MPa (assumed, hand rule)", "limit_MPa": round(LIMIT, 1),
           "hertz_hand_MPa": round(math.sqrt(Q600 * 59660.0 / (math.pi * (4 * R / (4 + R)))), 1),
           "change_pct_coarse_to_fine": round(100 * (rows[2]["p0_at_420.4N_MPa"] / rows[1]["p0_at_420.4N_MPa"] - 1), 2), "rows": rows}
    Path(__file__).with_name("contact.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print({k: v for k, v in out.items() if k != "rows"})


if __name__ == "__main__":
    main()
