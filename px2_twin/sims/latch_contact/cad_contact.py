"""TRIG-INSERT: the sear-trigger contact outlines taken from the CAD export, as the one source of the latch sim.

Gabriel 12-21 ~09:10, "the trigger insert can still clip with the sear roller". Read-back (TRIG-INSERT handoff): the
sim's sear still carried TRIG-FIX's Ø6 tail roller at its old axle, while the CAD has SEAR-BEARING's Ø7 roller
(SearRoller.SLDPRT, R3.5) with its axle 0.57 mm away; and the CAD release block (TriggerReleaseBlock, face R6,
release arc R1.5, 0.1 breaks) stands up to 0.28 mm proud of the generated trigger outline at its top corner.

This module cuts, from the CAD mesh export (data/meshes/<set>/px2.glb, frame B, the assembly's Load pose):

- the trigger outline: the projection along y of TriggerLeft + TriggerRight + TriggerReleaseBlock, with the block's
  true arcs (R6 face, R1.5 release arc; radii read back in SolidWorks) fitted to the export's vertices and drawn
  exactly, relative to the trigger pivot at trigger angle 0 = the CAD body as exported (the twin draws the trigger
  mesh at reference angle 0, viewer.js TRIGGER_REF_DEG);
- the sear outline: the projection of Sear + the exact Ø7 roller circle (fitted to the roller's vertices), turned by
  -ref about the sear pivot, ref = the part map's fitted angle (cad_pose.angle_deg) at which the twin draws the sear
  mesh; so the sim's outlines are the drawn meshes at every sim angle;
- the exact sear-trigger contact features (roller circle on the block chain face / release arc / spine), in the
  format of trigger_v3.contact_features()["sear_trigger"].

The nut and the sear's nut-side rings (sear_vs_nut) are not touched. Geometry only: labels "measured (CAD export)".

    python -m px2_twin.sims.latch_contact.cad_contact --mesh px2_2026-12-21 --write data/twin/builds/p2_pick_latch_spec.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[3]
MESH_SET = "px2_2026-12-21"
TRIGGER_NODES = ("TriggerLeft#1", "TriggerRight#1", "TriggerReleaseBlock#1")
BLOCK_NODE = "TriggerReleaseBlock#1"
SEAR_NODES = ("Sear#1",)
ROLLER_NODE = "SearRoller#1"
TRIGGER_REF_DEG = 0.0          # viewer.js TRIGGER_REF_DEG: the trigger mesh is drawn as exported at sim angle 0
# SolidWorks read-back (TRIG-INSERT, 12-21, read-only): SearRoller convex R3.5 (+ R0.3 edge fillets);
# TriggerReleaseBlock convex R6.0 (face), R1.5 (release arc), 2 x R0.1 (breaks), concave R0.55 (dowel hole)
ROLLER_R_MM = 3.5
FACE_R_MM = 6.0
RELEASE_R_MM = 1.5
ARC_SAG_MM = 2e-4              # sampling of the exact arcs
SIMPLIFY_MM = 2e-3             # chord tolerance of the written outlines
TOL_MM = 0.05                  # acceptance: sim outline vs CAD export


def _cross(u, v) -> float:
    return float(u[0] * v[1] - u[1] * v[0])


def _scene(mesh_set: str):
    import trimesh

    return trimesh.load(REPO / "data" / "meshes" / mesh_set / "px2.glb", force="scene")


def _mesh(sc, node: str):
    T, g = sc.graph[node]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    return m


def _silhouette(m):
    """Projection along y of a mesh's triangles (frame B x, z): the outline the 2D sim sees."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    tri = m.vertices[m.faces][:, :, [0, 2]]
    polys = [Polygon(t) for t in tri if abs(_cross(t[1] - t[0], t[2] - t[0])) > 1e-10]
    return unary_union(polys).buffer(0)


def _largest(g):
    return max(g.geoms, key=lambda q: q.area) if hasattr(g, "geoms") else g


def _fit_centre(P: np.ndarray, r: float) -> tuple[np.ndarray, float]:
    """Least-squares centre of a circle of known radius through points P; returns (centre, worst |residual|)."""
    A = np.c_[2 * P, np.ones(len(P))]
    sol = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
    c = sol[:2]
    for _ in range(50):                                   # Gauss-Newton on |P - c| = r
        d = P - c
        n = np.hypot(d[:, 0], d[:, 1])
        J = -d / n[:, None]
        step = np.linalg.lstsq(J, -(n - r), rcond=None)[0]
        c = c + step
        if np.hypot(*step) < 1e-12:
            break
    res = np.hypot(*(P - c).T) - r
    return c, float(np.max(np.abs(res)))


def _arc_pts(c, r, a0, a1, sag=ARC_SAG_MM):
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    n = max(2, int(math.ceil(abs(da) / (2 * math.acos(1 - sag / r)))) + 1)
    th = a0 + np.linspace(0.0, da, n)
    return np.c_[c[0] + r * np.cos(th), c[1] + r * np.sin(th)]


def _groups(H: np.ndarray, r: float, tol: float) -> list[list[int]]:
    """Runs of consecutive hull vertices whose local circumradius is r (+-tol)."""
    n = len(H)
    ok = []
    for i in range(n):
        a, b, c = H[i - 1], H[i], H[(i + 1) % n]
        A = abs(_cross(b - a, c - a)) / 2
        R = np.inf if A < 1e-12 else np.linalg.norm(b - a) * np.linalg.norm(c - b) * np.linalg.norm(c - a) / (4 * A)
        ok.append(abs(R - r) < tol)
    runs, cur = [], []
    for i in range(2 * n):
        if ok[i % n]:
            cur.append(i % n)
        else:
            if cur:
                runs.append(cur)
            cur = []
    runs = [r_ for r_ in runs if len(r_) >= 1]
    best = max(runs, key=len)
    idx = sorted(set([(best[0] - 1) % n] + best + [(best[-1] + 1) % n]), key=lambda k: (k - best[0] + 1) % n)
    return idx


def block_exact(sc) -> dict[str, Any]:
    """The release block's outline with its true arcs, frame B (CAD pose)."""
    from shapely.geometry import MultiPoint

    m = _mesh(sc, BLOCK_NODE)
    V = np.unique(np.round(m.vertices[:, [0, 2]], 6), axis=0)
    hull = MultiPoint([tuple(v) for v in V]).convex_hull
    H = np.asarray(hull.exterior.coords)[:-1]
    if not hull.exterior.is_ccw:
        H = H[::-1]
    out = {}
    pts = [H]
    for name, r in (("face", FACE_R_MM), ("release", RELEASE_R_MM)):
        idx = _groups(H, r, 0.25 * r)
        P = H[idx]
        c, res = _fit_centre(P, r)
        a = [math.atan2(*(p - c)[::-1]) for p in (P[0], P[-1])]
        # the hull runs ccw (spine up, release arc, face down); the contact chain runs the other way, the way the
        # roller leaves the block: face (bottom -> top), release arc, spine
        out[name] = {"c_B": c.tolist(), "r": r, "p0_B": P[-1].tolist(), "p1_B": P[0].tolist(), "n_vertices": len(P),
                     "fit_residual_mm": res}
        pts.append(_arc_pts(c, r, a[0], a[1]))
    poly = MultiPoint([tuple(p) for p in np.vstack(pts)]).convex_hull
    # spine: the straight top edge after the release arc, up to the previous hull vertex (the R0.1 break start)
    j = int(np.argmin(np.hypot(*(H - np.asarray(out["release"]["p1_B"])).T)))
    out["spine"] = {"p0_B": H[j].tolist(), "p1_B": H[(j - 1) % len(H)].tolist()}
    out["polygon"] = poly
    out["volume_mm3"] = float(m.volume)
    return out


def roller_exact(sc) -> dict[str, Any]:
    m = _mesh(sc, ROLLER_NODE)
    V = np.unique(np.round(m.vertices[:, [0, 2]], 6), axis=0)
    c0 = V.mean(0)
    rr = np.hypot(*(V - c0).T)
    P = V[np.abs(rr - ROLLER_R_MM) < 0.02]
    c, res = _fit_centre(P, ROLLER_R_MM)
    return {"c_B": c.tolist(), "r": ROLLER_R_MM, "n_vertices": int(len(P)), "fit_residual_mm": res,
            "y_span_B": [float(m.bounds[0][1]), float(m.bounds[1][1])]}


def _rot(P, origin, deg):
    a = math.radians(deg)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return (np.asarray(P, float) - origin) @ R.T + origin


def _ring(g, origin, simplify=SIMPLIFY_MM) -> list[list[float]]:
    from shapely.geometry import Polygon

    g = Polygon(_largest(g).exterior).simplify(simplify, preserve_topology=True)
    xy = np.asarray(g.exterior.coords)[:-1]
    if not Polygon(xy).exterior.is_ccw:
        xy = xy[::-1]
    return [[round(float(x - origin[0]), 5), round(float(z - origin[1]), 5)] for x, z in xy]


def extract(mesh_set: str = MESH_SET, pivots_B: dict[str, Any] | None = None) -> dict[str, Any]:
    """CAD contact outlines and features in the sim frames (relative to the spec pivots, B axes)."""
    from shapely import affinity
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union

    sc = _scene(mesh_set)
    glb = REPO / "data" / "meshes" / mesh_set / "px2.glb"
    pm = json.loads((REPO / "px2_twin" / "web" / "3d" / "twin" / f"partmap_{mesh_set}.json").read_text(encoding="utf-8"))
    sear_ref = float(pm["parts"]["sear"]["cad_pose"]["angle_deg"])
    piv = pivots_B or json.loads((REPO / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))["pivots_B"]
    T = np.asarray(piv["trigger"], float)
    S = np.asarray(piv["sear"], float)
    blk = block_exact(sc)
    rol = roller_exact(sc)
    trig = unary_union([_silhouette(_mesh(sc, n)) for n in TRIGGER_NODES] + [blk["polygon"]])
    trig = affinity.rotate(trig, -TRIGGER_REF_DEG, origin=tuple(T))
    nr = int(math.ceil(2 * math.pi / (2 * math.acos(1 - ARC_SAG_MM / ROLLER_R_MM))))
    th = np.linspace(0.0, 2 * math.pi, nr, endpoint=False)
    roller = Polygon(np.c_[rol["c_B"][0] + ROLLER_R_MM * np.cos(th), rol["c_B"][1] + ROLLER_R_MM * np.sin(th)])
    sear = unary_union([_silhouette(_mesh(sc, n)) for n in SEAR_NODES] + [roller])
    sear = affinity.rotate(sear, -sear_ref, origin=tuple(S))
    rT = lambda p: (_rot([p], T, -TRIGGER_REF_DEG)[0] - T).tolist()
    roller_c_sim = _rot([rol["c_B"]], S, -sear_ref)[0]
    f, r_, sp = blk["face"], blk["release"], blk["spine"]
    # the chain starts 0.6 mm (arc length) above the face's lower end, clear of its R0.1 break, as trigger_v3 does
    cf = np.asarray(f["c_B"])
    a0 = math.atan2(*(np.asarray(f["p0_B"]) - cf)[::-1]) + math.copysign(0.6 / FACE_R_MM, _sweep(f))
    face0 = cf + FACE_R_MM * np.array([math.cos(a0), math.sin(a0)])
    chain = [
        {"type": "arc", "name": "face", "c": rT(f["c_B"]), "r": FACE_R_MM, "p0": rT(face0), "p1": rT(f["p1_B"])},
        {"type": "arc", "name": "release_edge_break", "c": rT(r_["c_B"]), "r": RELEASE_R_MM, "p0": rT(r_["p0_B"]),
         "p1": rT(r_["p1_B"])},
        {"type": "line", "name": "spine", "p0": rT(sp["p0_B"]), "p1": rT(sp["p1_B"])},
    ]
    sha = hashlib.sha256(glb.read_bytes()).hexdigest()
    return {
        "_label": "measured (CAD export): projections of the CAD meshes along y, true arcs fitted to the export's "
                  "vertices with the radii read back in SolidWorks (TRIG-INSERT 12-21)",
        "tool": "px2_twin/sims/latch_contact/cad_contact.py",
        "mesh_set": mesh_set, "glb_sha256": sha,
        "trigger_ref_deg": TRIGGER_REF_DEG, "sear_ref_deg": sear_ref,
        "frames": "relative to the spec pivots_B, B axes; trigger angle 0 = CAD body as exported (twin reference 0); "
                  "sear angle 0 = CAD body turned by -sear_ref_deg (the part map's angle the twin draws it at)",
        "pivots_B": {"trigger": T.tolist(), "sear": S.tolist()},
        "profiles_rel_B": {"trigger": _ring(trig, T), "sear": _ring(sear, S)},
        "sear_trigger": {"dowel": {"c_rel_sear_B": (roller_c_sim - S).tolist(), "r": ROLLER_R_MM},
                         "blade": {"chain_rel_trigger_B": chain}},
        "readback": {"roller": rol, "block": {k: v for k, v in blk.items() if k != "polygon"},
                     "trigger_pivot_pin_B": _pin_centre(sc, "TriggerPivotPin#3"),
                     "sear_pivot_pin_B": _pin_centre(sc, "TriggerPivotPin#2")},
    }


def _sweep(arc: dict[str, Any]) -> float:
    c = np.asarray(arc["c_B"])
    a0 = math.atan2(*(np.asarray(arc["p0_B"]) - c)[::-1])
    a1 = math.atan2(*(np.asarray(arc["p1_B"]) - c)[::-1])
    return (a1 - a0 + math.pi) % (2 * math.pi) - math.pi


def _pin_centre(sc, node: str) -> list[float]:
    b = _mesh(sc, node).bounds
    return [round(float((b[0][0] + b[1][0]) / 2), 4), round(float((b[0][2] + b[1][2]) / 2), 4)]


def outline_deviation(committed: list[list[float]], fresh: list[list[float]]) -> float:
    """Symmetric Hausdorff distance between two closed outlines (mm)."""
    from shapely.geometry import Polygon

    a, b = Polygon(committed), Polygon(fresh)
    return float(a.exterior.hausdorff_distance(b.exterior))


def write_into_spec(spec_path: Path, got: dict[str, Any]) -> dict[str, Any]:
    """Puts the CAD trigger and sear outlines in the spec's profiles_rel_B (the sim's mechanics read them there) and
    the whole extraction under "cad_contact" (the sim's exact sear-trigger features come from it)."""
    raw = json.loads(spec_path.read_text(encoding="utf-8"))
    before = {k: raw["profiles_rel_B"][k] for k in ("trigger", "sear")}
    raw["profiles_rel_B"]["trigger"] = got["profiles_rel_B"]["trigger"]
    raw["profiles_rel_B"]["sear"] = got["profiles_rel_B"]["sear"]
    raw["cad_contact"] = {k: v for k, v in got.items() if k != "profiles_rel_B"}
    spec_path.write_text(json.dumps(raw, indent=1) + "\n", encoding="utf-8", newline="\n")
    return before


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", default=MESH_SET)
    ap.add_argument("--write", default=None, help="spec file to write the outlines into")
    a = ap.parse_args(argv)
    got = extract(a.mesh)
    rb = got["readback"]
    print(json.dumps({"roller": rb["roller"], "block": {k: rb["block"][k] for k in ("face", "release", "spine")},
                      "pins": [rb["trigger_pivot_pin_B"], rb["sear_pivot_pin_B"]], "sear_ref": got["sear_ref_deg"],
                      "n": {k: len(v) for k, v in got["profiles_rel_B"].items()}}, indent=1))
    if a.write:
        write_into_spec(REPO / a.write, got)
        print("written", a.write)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
