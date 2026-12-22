"""SEAR-STOP-RESOLVE step 3: would the smallest extra metal bring the over-target spots under u 0.85? (No CAD edit.)
stop.py's 408 N stage B on the rounded CAD solid with two additions on the -Y cheek (y -5.25..-3.5):
  - the nose-arm corner R0.75 -> R1.5, tangent to the same flank line and to the R3.3 nose lug;
  - the axle lug's outer radius 2.0 -> 2.2 mm.
The 600 N value is the 408 N one times the force ratio 1140.9 / 866.1 (linear model, same direction).
    python -m docs.fe.sear_stop.proposal   -> docs/fe/sear_stop/proposal.json   (checkpoint scratch/fe_sear_prop_ckpt.json)
Labels: geometry simulated (CAD STEP plus the proposed metal); stresses simulated, one density (CalculiX, tools/fe)."""
import json
import math

import numpy as np

from docs.fe.sear_stop import stop as S

R_NEW, R_LUG = 1.5, 2.2
Q1, Q2 = np.array([-193.6072, 19.0648]), np.array([-192.9738, 18.4784])   # the flank line (read-back outline)


def corner():
    """(tangent point on the flank, fillet centre, tangent point on the R3.3 lug)"""
    t = (Q2 - Q1) / np.linalg.norm(Q2 - Q1)
    n = np.array([-t[1], t[0]])                    # out of the metal (+x, +z)
    nose = np.array(S.NOSE)
    d0 = Q1 + R_NEW * n - nose                     # |d0 + s t| = 3.3 + R
    b = float(d0 @ t)
    s = [-b + q * math.sqrt(b * b - float(d0 @ d0) + (3.3 + R_NEW) ** 2) for q in (-1, 1)]
    s = min(s, key=lambda v: abs(v - np.linalg.norm(Q2 - Q1)))
    c = Q1 + s * t + R_NEW * n
    return Q1 + s * t, c, nose + (c - nose) * 3.3 / (3.3 + R_NEW)


def geo(gmsh):
    S.geo(gmsh, "rounded")
    occ = gmsh.model.occ
    body = gmsh.model.getEntities(3)
    p1, c, p2 = corner()
    deep = 0.5 * (p1 + p2) - 0.9 * (c - 0.5 * (p1 + p2)) / np.linalg.norm(c - 0.5 * (p1 + p2))
    a, m, b, d = (occ.addPoint(q[0], -5.25, q[1]) for q in (p1, c, p2, deep))
    f = occ.addPlaneSurface([occ.addCurveLoop([occ.addCircleArc(a, m, b), occ.addLine(b, d), occ.addLine(d, a)])])
    wedge = [e for e in occ.extrude([(2, f)], 0, 1.75, 0) if e[0] == 3]
    ax = (S.AXLE[0], -5.25, S.AXLE[1], 0, 1.75, 0)
    ring, _ = occ.cut([(3, occ.addCylinder(*ax, R_LUG))], [(3, occ.addCylinder(*ax, 1.4))])
    occ.fuse(body, wedge + ring)
    occ.synchronize()


def main():
    A = S.fe.load(json.loads(S.OUT.read_text())["runs"]["rounded_408_A"]["key"])
    at = [s["at_B"] for k, s in S.post(A)["spots"].items() if k in ("face foot R1.5", "nose-dowel bore")]
    p1, c, p2 = corner()
    mid = c + (0.5 * (p1 + p2) - c) / np.linalg.norm(0.5 * (p1 + p2) - c) * R_NEW
    at += [[float(q[0]), -3.6, float(q[1])] for q in (p1, mid, p2)] + [[-201.282, y, 1.103] for y in (-3.97, -4.97)]
    _, case = S.case("408", "B", "rounded", at)
    case["name"] = "sear_stop_proposal_408_B"
    case["geometry"] = {"py": "docs.fe.sear_stop.proposal:geo", "args": {}, "cache_tag": f"searprop1_{R_NEW}_{R_LUG}"}
    r = S.fe.checkpoint_solve(S.ROOT / "scratch" / "fe_sear_prop_ckpt.json", "p", case, where="winder", timeout_s=3600.0)
    p = S.post(r, mask=True)
    assert min(p["bore_share_selected"].values()) > 0.99
    k = 1140.9 / 866.1
    rows = {q: {**v, "u_408": round(v["vm_MPa"] / S.LIM["408"], 3), "vm_600_scaled": round(v["vm_MPa"] * k, 1),
                "u_600": round(v["vm_MPa"] * k / 460.0, 3)} for q, v in p["spots"].items()}
    out = {"_labels": " ".join(__doc__.split("Labels: ")[1].split()), "corner_R_mm": R_NEW, "axle_lug_R_mm": R_LUG,
           "corner_points_xz": [np.round(q, 4).tolist() for q in (p1, c, p2)], "spots": rows, "run": p}
    (S.HERE / "proposal.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(p["key"], json.dumps(rows), p["local_peaks"][:5])


if __name__ == "__main__":
    main()
