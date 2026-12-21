"""TRIG-SELFHOLD step 6: stress in the release block (7075-T6) at the wall between dowel hole and roller face, 600 N case.

A 0.5 mm thick slice of the block in plane strain (both cuts held in z), cut from its SolidWorks STEP and turned so its
back is a plane x = const. Back and foot rest on the pocket (normal held, no friction). The roller load per mm, N_st / 5.4
(selfhold.json, 600 N mu 0.30, the roller's flat), goes along the contact normal on a 0.2 mm wide strip, at the latched
contact, half way and at the junction with the release arc. Cautious: the block is 7 mm long and carries 5.4 mm of load. The contact stress itself is the Hertz row, not this model.
    python docs/trig_selfhold/fe_block.py <N_old> <N_new> [h_hole] [positions]   -> docs/trig_selfhold/fe_block.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
from tools import fe  # noqa: E402

D = ROOT / "docs/cad/TRIG-SELFHOLD"
STEPS = {"old": D / "TriggerReleaseBlock_before.step", "new": D / "TriggerReleaseBlock_copy.step"}
BACK = (0.95625, 0.29255)                               # outward normal of the back face, part frame (sketch Line1)
A = -math.atan2(BACK[1], BACK[0])
T = 0.5                                                 # slice thickness, mm


def geo(gmsh, step):
    ents = gmsh.model.occ.importShapes(str(ROOT / step))
    gmsh.model.occ.rotate(ents, 0, 0, 0, 0, 0, 1, A)
    b = gmsh.model.occ.addBox(5, -10, 0, 30, 30, T)
    gmsh.model.occ.intersect(ents, [(3, b)])
    gmsh.model.occ.synchronize()


def to_part():
    import cad_shape as K
    t = K._find(json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8")), "TriggerReleaseBlock")
    t = t["instances"][0]["transform"]
    R, o = np.reshape(t[:9], (3, 3)).T, np.asarray(t[9:])
    c, s = math.cos(A), math.sin(A)
    Q = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return lambda p: Q @ R.T @ (np.asarray(p, float) - o), lambda v: Q @ R.T @ np.asarray(v, float)


def contacts(which):
    """Contact points on the face (frame B, trigger at the CAD pose): latched, half way, at the junction."""
    import cad_shape as K
    got = K.extract(STEPS[which], 6.0 if which == "old" else 4.0)
    f, ro = got["readback"]["block"]["face"], got["readback"]["roller"]["c_B"]
    C, j = np.asarray(f["c_B"]), np.asarray(f["p1_B"])
    a0 = math.atan2(*(np.asarray(ro) - C)[::-1])
    a1 = math.atan2(*(j - C)[::-1])
    d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    out = {}
    for n, k in (("latched", 0.0), ("half", 0.5), ("junction", 0.95)):
        u = np.array([math.cos(a0 + k * d), math.sin(a0 + k * d)])
        out[n] = (C + f["r"] * u, -u)                   # point, force direction
    return out


def case(which, pos, N, h):
    P, V = to_part()
    p, n = contacts(which)[pos]
    c, v = P([p[0], 0, p[1]]), V([n[0], 0, n[1]])
    hole = P([-197.98184, 0, -0.60651])
    tag = STEPS[which].relative_to(ROOT).as_posix()
    import cad_shape as K
    V0 = np.array([P(q) for q in K.mesh_B(STEPS[which], 1e-3).vertices])
    xb, yf = V0[:, 0].max(), V0[:, 1].max()
    lo, hi = c - [0.12, 0.10, 0.01], c + [0.12, 0.10, T + 0.01]
    dist = f"Sqrt((x-({hole[0]:.4f}))^2+(y-({hole[1]:.4f}))^2)"
    dc = f"Sqrt((x-({c[0]:.4f}))^2+(y-({c[1]:.4f}))^2)"
    return dict(name=f"selfhold_block_{which}_{pos}", geometry={"py": "docs.trig_selfhold.fe_block:geo", "args": {"step": tag}},
                material={"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}, h=0.4, curvature=0,
                fields=[f"Min(0.4, {h} + 0.35*Max(0, {dist}-0.65))", f"Min(0.4, 0.06 + 0.35*Max(0, {dc}-0.12))"],
                fix=[fe.fix(fe.plane("x", float(xb), tol=0.005), "x", label="back"),
                     fe.fix(fe.plane("y", float(yf), tol=0.005), "y", label="foot"),
                     fe.fix([fe.plane("z", 0.0), fe.plane("z", T)], "z", label="plane strain")],
                loads=[fe.force({"box": [lo.tolist(), hi.tolist()], "centroid": True}, (N * T / 5.4 * v).tolist())],
                peak_in={"box": [(hole - [0.6, 0.6, 0.1]).tolist(), (hole + [0.6, 0.6, T + 0.1]).tolist()]}, clamp_skip=0.0,
                converge=False)


def main(N_old, N_new, h=0.06, only="latched,half,junction"):
    out = {"labels": "simulated (block alone, frictionless rigid pocket), one density unless two h are listed", "rows": []}
    f = Path(__file__).with_name("fe_block.json")
    if f.exists():
        out = json.loads(f.read_text(encoding="utf-8"))
    for which, N in (("old", float(N_old)), ("new", float(N_new))):
        for pos in only.split(","):
            r = fe.solve(case(which, pos, N, float(h)))
            row = {"block": which, "contact": pos, "N_st_N": N, "h_hole_mm": float(h), "vm_hole_MPa": round(r.peak_vm, 1),
                   "at": np.round(r.peak_at, 3).tolist(), "u_static_460": round(r.peak_vm / 460, 3),
                   "u_fatigue_338": round(r.peak_vm / 338, 3), "reactions": r.reaction_audit, "warnings": r.warnings}
            out["rows"] = [q for q in out["rows"] if (q["block"], q["contact"], q["h_hole_mm"]) != (which, pos, float(h))] + [row]
            print({k: v for k, v in row.items() if k != "reactions"}, r.reaction_audit, flush=True)
            f.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
