"""TWIN-UI2: does a drawn string go into a part? Every string and cable shape of a twin answer, drawn as the viewer draws
it (a tube of the string's diameter on the payload polyline), against every CAD part posed as the viewer poses it
(rigid parts: T = pose(u) o cad_pose^-1, px2_twin/web/3d/animate.js; static parts at their CAD pose; the bent limbs,
the hidden CAD string bodies and the hidden CAD bolt are left out).

For each sample, shape and part the depth is how far the tube's surface goes into the part:
    depth = r - d     when the polyline (the drawn centreline) is outside the part, d its distance to the surface;
    depth = r + d     when the polyline itself is inside the part (the path is wrong there, not only the radius).
A depth above r means the drawn centreline is inside the part: the payload path, not the drawing, is wrong there.

The cable is taken as the page draws it at the knob (animate.js knobThroat / knobEye): its eye round the groove's floor at the
groove's height and its leg from the eye's throat, not the contract's line to the knob's centre, which put 2.36 mm of a cable
nobody draws inside the knob (CAD-RESYNC-KNOB; the page itself is measured by checks/knob_cable.py).

Inside is the winding number of the merged mesh (`closed_mesh`, `worst_depth`). Until DRYFIRE-RING and
TEST-TRUTH (12-22) the raw GLB mesh had to be watertight; no GLB node is (each face carries its own vertices), so every
depth was capped at r.

The answer asked from the server is the one the 3D view plays (smooth, with the ring-down; cycle.js). The raw answer (--raw)
draws the string while the nut takes over on other lines, up to 1.9 mm inside the slider plates, that nobody sees (STRING-RUB).
A contact that is meant to be there is listed with its reason (WANTED), only as deep as that reason explains.

    python -m px2_twin.web.3d.checks.string_clearance --payload scratch/payload.json --out audit_out/string_clearance.json
    python -m px2_twin.web.3d.checks.string_clearance --url http://127.0.0.1:8794   (asks the server for the answer)

The radius comes from the same reader as the viewer's (px2_twin.twin.string_spec: data/string_spec.json, else the
marked Ø2.0 placeholder). `--d-mm` overrides it (for example the CAD cord 2.993 mm, the drawing before TWIN-UI2).
Pure geometry on the payload and the CAD mesh: no physics.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
from px2_twin.twin.string_spec import string_spec  # noqa: E402  the one reader (the viewer reads it through the API)


def pose_matrix(p: dict) -> np.ndarray:
    import trimesh

    m = trimesh.transformations.rotation_matrix(math.radians(p["angle_deg"]), np.asarray(p["axis_B"], float))
    m[:3, 3] = p["origin_B"]
    return m


def densify(pts: np.ndarray, step: float) -> np.ndarray:
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        for k in range(1, n + 1):
            out.append(a + (b - a) * k / n)
    return np.asarray(out)


def _closest_on_triangles(p: np.ndarray, A: np.ndarray, B: np.ndarray, C: np.ndarray) -> np.ndarray:
    """Distance from point p to each triangle (A, B, C arrays (n, 3)): Ericson's closest-point regions, vectorised."""
    ab, ac, ap = B - A, C - A, p - A
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - B
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - C
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    den = va + vb + vc
    den = np.where(np.abs(den) < 1e-30, 1e-30, den)
    v = vb / den
    w = vc / den
    Q = A + ab * v[:, None] + ac * w[:, None]  # interior
    # edges and vertices (later assignments win in the right regions)
    m_ab = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t_ab = np.where(m_ab, d1 / np.where(d1 - d3 == 0, 1e-30, d1 - d3), 0)
    Q = np.where(m_ab[:, None], A + ab * t_ab[:, None], Q)
    m_ac = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t_ac = np.where(m_ac, d2 / np.where(d2 - d6 == 0, 1e-30, d2 - d6), 0)
    Q = np.where(m_ac[:, None], A + ac * t_ac[:, None], Q)
    m_bc = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    den_bc = (d4 - d3) + (d5 - d6)
    t_bc = np.where(m_bc, (d4 - d3) / np.where(den_bc == 0, 1e-30, den_bc), 0)
    Q = np.where(m_bc[:, None], B + (C - B) * t_bc[:, None], Q)
    Q = np.where(((d1 <= 0) & (d2 <= 0))[:, None], A, Q)
    Q = np.where(((d3 >= 0) & (d4 <= d3))[:, None], B, Q)
    Q = np.where(((d6 >= 0) & (d5 <= d6))[:, None], C, Q)
    return np.linalg.norm(p - Q, axis=1)


CAD_BOLT = re.compile(r"Bolt_B\d+|BoltFletch")  # the CAD's own bolt: the viewer hides it (animate.js hideCadBolt), shot.js draws the bolt
# Contacts that belong there: (role, part node, deepest the reason explains in mm, reason). Deeper, or with the cord's centre
# inside the part, the group stays unexplained. The list hides nothing and does not touch --tol (STRING-RUB).
WANTED = [
    ("cable_secondary", re.compile(r"(Mirror)?LeftCam#"), 0.03,
     "the cable lies on its groove's floor; the mesh's flats across the R1.5 groove stand up to 0.029 mm proud of the round"),
]
OPEN_TOL = 0.05  # how far from a whole number the winding number may be before "inside" is called unknown


def closed_mesh(m) -> tuple[np.ndarray, bool]:
    """Triangles of the mesh with its duplicate vertices merged, and whether it is then watertight. A GLB splits the
    vertices at every face border (own normals), so an unmerged CAD solid never tests watertight."""
    m = m.copy()
    m.merge_vertices(merge_tex=True, merge_norm=True)
    return np.asarray(m.triangles), bool(m.is_watertight)


def winding(tri: np.ndarray, p: np.ndarray) -> float:
    """Generalised winding number of the triangles (n, 3, 3) about point p: 0 outside, +-1 inside a closed solid."""
    a, b, c = tri[:, 0] - p, tri[:, 1] - p, tri[:, 2] - p
    la, lb, lc = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1), np.linalg.norm(c, axis=1)
    num = (a * np.cross(b, c)).sum(1)
    den = la * lb * lc + (a * b).sum(1) * lc + (b * c).sum(1) * la + (c * a).sum(1) * lb
    return float(np.arctan2(num, den).sum() / (2 * np.pi))


def distance_winding(tri: np.ndarray, pts: np.ndarray, reach: float) -> tuple[np.ndarray, np.ndarray]:
    """Unsigned distance of each point to the triangle soup tri (n, 3, 3) (capped at reach + 1) and its winding number.
    A point with no triangle within reach, less than reach from a previous such point, has the same winding number (no
    surface between them): it is carried over, not computed again."""
    A, B, C = tri[:, 0], tri[:, 1], tri[:, 2]
    lo, hi = tri.min(1), tri.max(1)
    dist = np.full(len(pts), reach + 1.0)
    w = np.zeros(len(pts))
    far = None  # index of the previous point when it had no triangle within reach
    for k, p in enumerate(pts):
        near = np.all((lo <= p + reach) & (hi >= p - reach), axis=1)
        if near.any():
            dist[k] = _closest_on_triangles(p, A[near], B[near], C[near]).min()
            w[k], far = winding(tri, p), None
        else:
            w[k] = w[far] if far is not None and np.linalg.norm(p - pts[far]) < reach else winding(tri, p)
            far = k
    return dist, w


def distance_inside(tri: np.ndarray, pts: np.ndarray, reach: float) -> tuple[np.ndarray, np.ndarray]:
    """distance_winding's distance, and whether each point is inside (winding number > 0.5: a closed solid)."""
    dist, w = distance_winding(tri, pts, reach)
    return dist, np.abs(w) > 0.5


def worst_depth(tri: np.ndarray, watertight: bool, pts: np.ndarray, r: float) -> tuple[np.ndarray, int, bool | None]:
    """Depth of a tube of radius r about each point into the part, the deepest point's index and whether its centre is
    inside. On a mesh still open after merging (hairline slits at a few edges) the winding number answers where it is
    a whole number within OPEN_TOL; None where it is not: the depth is then a lower bound."""
    d, w = distance_winding(tri, pts, r)
    known = np.full(len(pts), True) if watertight else np.abs(w - np.round(w)) <= OPEN_TOL
    inside = known & (np.abs(w) > 0.5)
    for k in np.flatnonzero(inside & (d > r)):  # beyond its reach the distance is capped or too large
        d[k] = _closest_on_triangles(pts[k], tri[:, 0], tri[:, 1], tri[:, 2]).min()
    depth = np.where(inside, r + d, r - d)
    k = int(np.argmax(depth))
    return depth, k, (bool(inside[k]) if known[k] else None)


def drawn_cable(pts: np.ndarray, K: np.ndarray, eye: dict, n: int = 90) -> np.ndarray:
    """The cable as animate.js draws it: round the eye (knobEye), then from the eye's throat to the cam (knobThroat).
    pts: the contract's cable, knob first; K: the middle of the drawn knob; eye: the server's knob_eye."""
    T = np.asarray(pts[-1], float)
    d, r = eye["throat_mm"], eye["r_mm"]
    u = (T[:2] - K[:2]) / np.linalg.norm(T[:2] - K[:2])
    F = np.r_[K[:2] + d * u, eye["z_mm"]]
    a = math.atan2(u[1], u[0]) + math.acos(min(1.0, r / d)) + (2 * math.pi - 2 * math.acos(min(1.0, r / d))) * np.linspace(0, 1, n)
    ring = np.c_[K[0] + r * np.cos(a), K[1] + r * np.sin(a), np.full(n, eye["z_mm"])]
    return np.vstack([F, ring, F, np.asarray(pts, float)[1:]])


def wanted(role: str, node: str, depth: float, centre_inside: bool | None) -> str | None:
    """The reason a contact is meant to be there, or None."""
    return next((why for ro, nd, top, why in WANTED if ro == role and nd.match(node) and depth <= top and centre_inside is False), None)


def fetch(url: str, build: str = "p2_pick", raw: bool = False) -> dict:
    """The timeline answer the 3D view plays; raw: without its display layer and ring-down."""
    body = json.dumps({"build": build, "n": 241, "include_shapes": True, "smooth": not raw, "ringdown": not raw}).encode()
    for _ in range(200):
        r = urllib.request.urlopen(urllib.request.Request(f"{url}/api/twin/timeline", data=body, headers={"Content-Type": "application/json"}), timeout=600)
        if r.status == 202:
            time.sleep(3)
            continue
        return json.loads(r.read())
    raise RuntimeError("server still warming")


def main(argv=None) -> int:
    import trimesh

    ap = argparse.ArgumentParser()
    ap.add_argument("--payload")
    ap.add_argument("--url")
    ap.add_argument("--raw", action="store_true", help="ask for the raw answer, not the one the 3D view plays")
    ap.add_argument("--build", default="p2_pick", help="the answer asked from the server, and whose cable eye is drawn")
    ap.add_argument("--mesh", default=None, help="mesh set (default: the one the build is shown with)")
    ap.add_argument("--d-mm", type=float, default=None, help="draw every string at this diameter (default: string_spec)")
    ap.add_argument("--step", type=float, default=0.25)
    ap.add_argument("--tol", type=float, default=0.02, help="depth below this is a touch, not a clash (mm)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    P = json.loads(Path(a.payload).read_text()) if a.payload else fetch(a.url, a.build, a.raw)
    index = json.loads((REPO / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))
    a.mesh = a.mesh or index["builds"].get(a.build, index["default"])
    spec = string_spec()
    pm = json.loads((REPO / "px2_twin" / "web" / "3d" / "twin" / f"partmap_{a.mesh}.json").read_text())
    sc = trimesh.load(REPO / "data" / "meshes" / a.mesh / "px2.glb", force="scene")
    string_nodes = {b["node"] for b in pm["string"]["bodies"] if b.get("node")}
    limb_nodes = set(pm["limbs"]["nodes"])
    node_part = {n: pid for pid, p in pm["parts"].items() if p.get("animated") for n in p["nodes"]}
    meshes = {}
    for n in sc.graph.nodes_geometry:
        if n in string_nodes or n in limb_nodes or CAD_BOLT.match(n):
            continue
        T, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        tri, wt = closed_mesh(m)
        meshes[n] = (tri, m.bounds, wt)
    from px2_twin.api.server import knob_eye_for
    eye = knob_eye_for(a.build)
    knob = {"left" if (b[0][1] + b[1][1]) > 0 else "right": (b[0] + b[1]) / 2 for n, (_, b, _) in meshes.items() if n.startswith("CableKnob")}
    cad_inv = {pid: np.linalg.inv(pose_matrix(p["cad_pose"])) for pid, p in pm["parts"].items() if p.get("animated")}
    role_of = {sid: b["role"] for b in pm["string"]["bodies"] for sid in b["contract_shapes"]}
    hits = []
    for i, s in enumerate(P["samples"]):
        poses = s.get("poses") or {}
        Minv = {}
        for pid in cad_inv:
            if pid in poses:  # point in B at u -> point in the CAD Load pose of the part: (pose(u) o cad^-1)^-1
                Minv[pid] = np.linalg.inv(pose_matrix(poses[pid]) @ cad_inv[pid])
        for sid, sh in (s.get("shapes") or {}).items():
            role = role_of.get(sid)
            if not role or len(sh.get("points_B") or []) < 2:
                continue
            r = (a.d_mm if a.d_mm else spec["runs"][role]["d_mm"]) / 2
            pts = np.asarray(sh["points_B"], float)
            K = knob.get(sid.rsplit("_", 1)[-1]) if role == "cable_secondary" else None
            X = densify(pts if K is None else drawn_cable(pts, K, eye), a.step)
            for n, (m, bb, solid) in meshes.items():
                pid = node_part.get(n)
                if pid and pid not in Minv:
                    continue  # no pose at this sample: the viewer holds or shows the CAD pose; not checked
                Y = X if not pid else (np.c_[X, np.ones(len(X))] @ Minv[pid].T)[:, :3]
                inb = np.all((Y >= bb[0] - r) & (Y <= bb[1] + r), axis=1)
                if not inb.any():
                    continue
                Yc = Y[inb]
                depth, k, centre_in = worst_depth(m, solid, Yc, r)
                if depth[k] > a.tol:
                    hits.append({"i": i, "phase": s["phase"], "segment": s.get("segment"), "shape": sid, "node": n, "part": pid or "static",
                                 "depth_mm": round(float(depth[k]), 3), "r_mm": r, "centre_inside": centre_in, "mesh_closed": solid,
                                 "at_B": [round(float(v), 2) for v in X[inb][k]], "n_pts": int((depth > a.tol).sum()), "basis": sh.get("basis")})
    # one line per (shape, node, segment): the worst sample
    groups = {}
    for h in hits:
        key = (h["shape"].replace("_right", "_left"), h["node"].replace("Mirror", ""), h["segment"])
        g = groups.setdefault(key, {**h, "samples": []})
        g["samples"].append(h["i"])
        if h["depth_mm"] > g["depth_mm"]:
            g.update({k: v for k, v in h.items() if k != "samples"})
    rows = sorted(groups.values(), key=lambda g: (-g["depth_mm"], g["shape"]))
    for g in rows:
        g["wanted"] = wanted(role_of[g["shape"]], g["node"], g["depth_mm"], g["centre_inside"])
        g["samples"] = f"{min(g['samples'])}-{max(g['samples'])} ({len(g['samples'])})"
    res = {"spec": spec, "d_override_mm": a.d_mm, "tol_mm": a.tol, "n_samples": len(P["samples"]), "n_hits": len(hits), "groups": rows}
    txt = json.dumps(res, indent=1)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(txt, encoding="utf-8", newline="\n")
    for g in rows:
        print(f"{g['shape']:24s} {g['node']:30s} {g['segment']:14s} depth {g['depth_mm']:6.3f} (r {g['r_mm']:.3f}) centre_inside {g['centre_inside']!s:5s} mesh_closed {g['mesh_closed']!s:5s} at {g['at_B']} samples {g['samples']}"
              + (f"  [wanted: {g['wanted']}]" if g["wanted"] else ""))
    print(f"{len(rows)} groups, {sum(not g['wanted'] for g in rows)} not wanted, {len(hits)} sample hits; spec: {spec['source']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
