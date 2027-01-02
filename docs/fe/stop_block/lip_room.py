"""STOP-LIP-CAD: least gap of the lip to everything near it, over the twin's whole cycle (rest, crank, latch, trigger, shot, dry fire) -> lip_room.json.

Mesh set px2_2027-01-01_rear: its block, flat, sear, spacer A, spring, trigger and Tensioner files have today's SHA-256 (checked below).
Every part within 6 mm of the lip is cut at heights 0.5 mm apart along the lip and, if it moves, put in every pose of the cycle;
the sear also goes on to 48.5 deg, the end of its room. Lip swollen outward by the solve's bulge is given too.
The coming Tensioner (branch run2/TENS-TOPO, final_frame_B.step) is cut the same way; its path is the argument.
    python -m docs.fe.stop_block.lip_room scratch/stop_block/final_B.step       Labels: simulated, rigid, from the CAD's meshes."""
import hashlib
import json
import math
import sys
from argparse import Namespace
from pathlib import Path

import numpy as np
import trimesh
from shapely.affinity import rotate
from shapely.geometry import MultiLineString, Polygon

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(HERE.parents[1] / "cad/STOP-BLOCK-KEEP")]
import shape as s  # noqa: E402
from tools import twin_motion_check as tm  # noqa: E402
from tools.fe import twin  # noqa: E402

MESH, PIVOT, A, Y0 = "px2_2027-01-01_rear", np.array([-195.43273, 9.5901]), math.radians(130), 2.6      # Y0: the block's +y end (part x = 0)
LIP = Polygon([(6.20, 2.99), (6.755, 3.383), (6.061, 4.362), (5.506, 3.968)])
CAD = Path("C:/Users/gabri/OneDrive/PX2/Components")
c = s.corners()
BLOCK = Polygon([(6, 0), (9.75, 0), s.F1, s.F0])
OWN = ("StopBlock", "BackerFlat")


def frame(xz):
    """Frame B (x, z) -> the block's own (radial, push) plane, as in toe_room.py."""
    d = np.asarray(xz) - PIVOT
    return np.c_[d[:, 0] * math.cos(A) + d[:, 1] * math.sin(A), d[:, 1] * math.cos(A) - d[:, 0] * math.sin(A)]


def cuts(m, ys):
    lo, hi = m.bounds[:, 1]
    L = []
    for y in ys:
        if lo < y < hi:
            sec = m.section([0, 1, 0], [0, y, 0])
            L += [frame(np.asarray(q)[:, [0, 2]]) for q in sec.discrete] if sec is not None else []
    return MultiLineString(L) if L else None


def main(new_tens):
    rec = json.loads((REPO / "data/cad_sync/records/2027-01-01_wholebow_rear.json").read_text(encoding="utf-8"))["cad_files"]["files"]
    same = {n: hashlib.sha256((CAD / f"{n}.SLDPRT").read_bytes()).hexdigest() == rec[f"Components/{n}.SLDPRT"]["sha256"]
            for n in ("StopBlock98A", "BackerFlatHSS2x4", "Sear", "SearSpringSpacerA", "SearSpring", "Tensioner", "TriggerLeft", "TriggerRight", "NutV2")}
    assert all(same.values()), same
    P = tm._payload(Namespace(payload=None, build="p2_pick", bolt_gr=190.0, ea_kN=300.0, dry_fire=True, smooth=True))
    pm, pj = tm._mesh_files(MESH)
    rider = {n: pid for pid, p in pm["parts"].items() for n in p["nodes"]}
    ys = np.arange(Y0 - 8.1 + 0.05, Y0, 0.5)
    tri = np.array([[0, 0, 0], [1, 0, 0], [0, 0, 1.0]])
    poses = {}
    for q in P["samples"]:
        for pid, pose in (q.get("poses") or {}).items():
            if abs(pose["axis_B"][1]) > 0.9:
                x = tm._place(pose, pm["parts"][pid]["cad_pose"], tri)[:, [0, 2]]
                poses.setdefault(pid, {})[tuple(x.round(3).ravel())] = (x, pose["angle_deg"])
    out = {}
    for n in [v["node"] for v in pj["parts"]]:
        if n.startswith(OWN):
            continue
        m = twin.part_mesh(n, MESH)
        pid = rider.get(n)
        if pid is None or pid not in poses:
            lo, hi = m.bounds
            if lo[0] > -189 or hi[0] < -212 or hi[2] < 5 or lo[2] > 24:
                continue
            G = cuts(m, ys)
            if G is not None and (g := LIP.distance(G)) < 6:
                out[n] = [round(g, 2), "fixed"]
            continue
        if min(abs(m.bounds[:, 1]).min(), 9) > 5.5 and m.bounds[0, 1] * m.bounds[1, 1] > 0:
            continue
        best = (99, None)
        v0 = m.vertices.copy()
        for x, ang in poses[pid].values():
            R = np.c_[x[1] - x[0], x[2] - x[0]]
            v = v0.copy()
            v[:, [0, 2]] = v0[:, [0, 2]] @ R.T + x[0]
            b = frame(v[:, [0, 2]])
            if b[:, 0].min() > 12 or b[:, 0].max() < 0 or b[:, 1].min() > 10 or b[:, 1].max() < -2:
                continue
            G = cuts(trimesh.Trimesh(v, m.faces, process=False), ys)
            if G is not None:
                best = min(best, (round(LIP.distance(G), 2), round(float(ang), 1)))
        if n == "Sear#1":                                    # past the cycle's poses to the end of its room, as drawn = latched
            G = cuts(m, ys)
            sw = [(round(LIP.distance(rotate(G, float(t), origin=(0, 0))), 2), float(t)) for t in np.arange(-5, 48.6, 0.5)]
            out["Sear, turned -5 to 48.5 deg"] = list(min(sw))
            out["Sear, while its lug presses the block (33.5 deg on)"] = list(min(v for v in sw if v[1] >= 33.5))
        if best[0] < 6:
            out[n] = [best[0], f"at {best[1]} deg"]
    tens = {}
    for nm, m in (("saved", twin.part_mesh("Tensioner#1", MESH)), ("TENS-TOPO final", step(new_tens))):
        G = cuts(m, ys)
        tens[nm] = {"to_lip": round(LIP.distance(G), 2), "to_block_outer_side": round(BLOCK.distance(G), 2)} if G is not None else "not at these heights"
    res = {"_label": "simulated, rigid, CAD meshes " + MESH + "; mm", "cad_hash_same_as_mesh": same, "least_gap_of_the_lip": dict(sorted(out.items(), key=lambda v: v[1][0])), "tensioner": tens}
    (HERE / "lip_room.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))


def step(path):
    import gmsh
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(str(path))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", 0.8)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        idx = np.zeros(int(t.max()) + 1, int)
        idx[t.astype(int)] = np.arange(len(t))
        f = gmsh.model.mesh.getElementsByType(2)[1].astype(int)
        return trimesh.Trimesh(x.reshape(-1, 3), idx[f].reshape(-1, 3), process=True)
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    main(sys.argv[1])
