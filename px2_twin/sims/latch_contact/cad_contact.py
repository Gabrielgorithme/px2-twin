"""TRIG-INSERT: the sear-trigger contact outlines taken from the CAD export, as the one source of the latch sim.

Gabriel 12-21 ~09:10, "the trigger insert can still clip with the sear roller". Read-back (TRIG-INSERT handoff): the
sim's sear still carried TRIG-FIX's Ø6 tail roller at its old axle, while the CAD has SEAR-BEARING's Ø7 roller
(SearRoller.SLDPRT, R3.5) with its axle 0.57 mm away; and the CAD release block (TriggerReleaseBlock, face R6,
release arc R1.5, 0.1 breaks) stands up to 0.28 mm proud of the generated trigger outline at its top corner.

This module cuts, from the CAD mesh export (data/latch_export/<set>/px2.glb, frame B, the assembly's Load pose; the parts the
latch reads and no other, LATCH_NODES, built by docs/cad/CAD-RESYNC-BOW/build_latch_export.py):

- the trigger outline: the projection along y of TriggerLeft + TriggerRight + TriggerReleaseBlock, with the block's
  true arcs (R6 face, R1.5 release arc; radii read back in SolidWorks) fitted to the export's vertices and drawn
  exactly, relative to the trigger pivot at trigger angle 0 = the CAD body as exported (the twin draws the trigger
  mesh at reference angle 0, viewer.js TRIGGER_REF_DEG);
- the sear outline: the projection of Sear + the exact Ø7 roller circle (fitted to the roller's vertices), turned by
  -ref about the sear pivot. ref comes from the CAD nose dowel (sear_ref_from_nose): the one turn that puts it on the
  dowel of the sear's nut-side rings, so one sear angle holds for both contacts (TRIG-SELFHOLD, CAD-RESYNC-NEXT; the
  part map's outline fit used before was 3.08 deg off). The part map is made from this outline, so the twin draws the
  sear mesh at the same angle;
- the exact sear-trigger contact features (roller circle on the block chain face / release arc / spine), in the
  format of trigger_v3.contact_features()["sear_trigger"].

- the closer (CLOSER-IN-SIM): its pin beside the carriage's two pins, its bushing's collar, and the midarm's plate where
  it passes inside the nut's width (closer_parts).

The nut and the sear's nut-side rings (sear_vs_nut) are not touched. Geometry only: labels "measured (CAD export)".

    python -m px2_twin.sims.latch_contact.cad_contact --mesh latch_2027-01-01_rear --write data/twin/builds/p2_pick_latch_spec.json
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
MESH_SET = "latch_2027-01-01_rear"
MESH_ROOTS = ("data/latch_export", "data/meshes")
TRIGGER_NODES = ("TriggerLeft#1", "TriggerRight#1", "TriggerReleaseBlock#1")
BLOCK_NODE = "TriggerReleaseBlock#1"
SEAR_NODES = ("Sear#1",)
ROLLER_NODE = "SearRoller#1"
TRIGGER_REF_DEG = 0.0          # viewer.js TRIGGER_REF_DEG: the trigger mesh is drawn as exported at sim angle 0
# SolidWorks read-back (TRIG-INSERT, 12-21, read-only): SearRoller convex R3.5 (+ R0.3 edge fillets);
# TriggerReleaseBlock convex R4.0 (face, leaned 1.5 deg: TRIG-SELFHOLD 12-21, was R6.0), R1.5 (release arc),
# 2 x R0.1 (breaks), concave R0.55 (dowel hole)
ROLLER_R_MM = 3.5
FACE_R_MM = 4.0
NOSE_NODE = "3x10 Dowel#5"     # the sear's nose cross dowel (D3), the part that meets the nut
NOSE_R_MM = 1.5
POCKET_HALF_Y_MM = 3.5         # the block's pocket; the roller (|y| <= 3) turns between the sear arms, inside it
# The sear closes on the 0.25 pad (latch 2.8 + 2.51 deg, docs/sear_cad/design_point.py A_CLOSE). The two OPEN stops are
# read from the drawn parts (open_stops): the nut's sleeve and the sear's block (TWIN-TRUTH-FIX 12-24; the nut's was
# typed 51.6 deg, the old bare pin)
SEAR_CLOSE_DEG = 5.31
SLEEVE_NODE, SLEEVE_R_MM = "NutStopSleeve#1", 3.25
STOP_BLOCK_NODE = "StopBlock98A#1"
RELEASE_R_MM = 1.5
# the closer that pushes the nut shut, and the lever's midarm that stops the nut (closer_parts)
CLOSER_DOWEL, CLOSER_BUSH, MIDARM = "3x7.5 Dowel#1", "2x1 Oblong Slider Trimmed#1", "PlateMidarmV2#1"
CLOSER_BUSH_M = "Mirror2x1 Oblong Slider Trimmed#1"      # its mirror on the other plate, a file of its own
REAR_DOWEL, FRONT_DOWEL = "5x33 Dowel#1", "3x33 Dowel#1"
Y_BUSH = 3.0                 # the bushing's collar, the only part of it as wide as the nut reaches (nut |y| <= 3.31)
Y_MIDARM = (0.6, 1.5, 2.4)   # the midarm's plate, inside the nut's width
BUSH_TURN_DEG = 90.0         # stowed drawing to straight slot: long side along the slot, no half turn on the way
# every CAD part latch_contact takes an outline or a position from (latch_margin and mesh_clearance too): the latch export
# holds these and no other, so a part read without being here fails (test_latch_reads_only_the_parts_of_its_export)
LATCH_NODES = TRIGGER_NODES + SEAR_NODES + (
    ROLLER_NODE, NOSE_NODE, SLEEVE_NODE, STOP_BLOCK_NODE, "NutV2#1", "TriggerPivotPin#2", "TriggerPivotPin#3",
    "3x7.5 Dowel#1", "2x1 Oblong Slider Trimmed#1", "Mirror2x1 Oblong Slider Trimmed#1", "PlateMidarmV2#1", "5x33 Dowel#1", "3x33 Dowel#1")
ARC_SAG_MM = 2e-4              # sampling of the exact arcs
SIMPLIFY_MM = 2e-3             # chord tolerance of the written outlines
TOL_MM = 0.05                  # acceptance: sim outline vs CAD export


def _cross(u, v) -> float:
    return float(u[0] * v[1] - u[1] * v[0])


def glb_path(mesh_set: str) -> Path:
    """The export's file: a latch-only set (data/latch_export) or a whole mesh set of the twin (data/meshes)."""
    p = next((REPO / r / mesh_set / "px2.glb" for r in MESH_ROOTS if (REPO / r / mesh_set / "px2.glb").is_file()), None)
    if p is None:
        raise FileNotFoundError(f"no CAD export {mesh_set} in {', '.join(MESH_ROOTS)}")
    return p


def _scene(mesh_set: str):
    import trimesh

    return trimesh.load(glb_path(mesh_set), force="scene")


def _mesh(sc, node: str):
    if node not in sc.graph.nodes_geometry:
        raise KeyError(f"{node} is not in this CAD export: add it to LATCH_NODES and build the export again")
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


def _cut_y(m, y: float):
    """Section of a mesh at y (frame B x, z)."""
    from shapely.geometry import MultiLineString
    from shapely.ops import polygonize, unary_union

    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    return unary_union(list(polygonize(unary_union(MultiLineString([d[:, [0, 2]] for d in s.discrete])))))


def cheek_strip(sc):
    """What the trigger halves show in front of the block's face only outside the pocket (|y| > 3.5). The 6 mm roller
    never meets it, but a projection along y would put it on the face, and the sim would then drop the exact roller
    contact without a word and read the pull about 1.3 N too high (TRIG-SELFHOLD)."""
    from shapely.geometry import box
    from shapely.ops import unary_union

    halves = [_mesh(sc, n) for n in TRIGGER_NODES[:2]]
    y = POCKET_HALF_Y_MM - 0.05
    mid = [_cut_y(m, v) for m, v in zip(halves, (y, -y))]
    out = unary_union([_silhouette(m) for m in halves]).difference(unary_union(mid).buffer(1e-4))
    return out.intersection(box(-199.4, -1.95, -197.0, 2.2))


def sear_ref_from_nose(sc, S: np.ndarray, parameters: dict[str, Any]) -> dict[str, Any]:
    """Sear angle (deg) at which the exported body lies: the turn between the CAD nose dowel and the dowel of the sear's
    nut-side rings (generator contact_features), both about the sear pivot."""
    from px2_twin.sims.latch_contact import trigger_v3 as G

    V = np.unique(np.round(_mesh(sc, NOSE_NODE).vertices[:, [0, 2]], 6), axis=0)
    c0 = (V.min(0) + V.max(0)) / 2
    c, res = _fit_centre(V[np.abs(np.hypot(*(V - c0).T) - NOSE_R_MM) < 0.02], NOSE_R_MM)
    nose = c - S
    sim = np.asarray(G.contact_features(parameters)["nut_sear"]["dowel"]["c_rel_sear_B"], float)
    ref = math.degrees(math.atan2(nose[1], nose[0]) - math.atan2(sim[1], sim[0]))
    return {"sear_ref_deg": round((ref + 180.0) % 360.0 - 180.0, 4), "nose_c_B": c.tolist(), "fit_residual_mm": res,
            "nose_radius_cad_mm": float(np.hypot(*nose)), "nose_radius_sim_mm": float(np.hypot(*sim))}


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


def _first_touch(poly, other, origin, turn: float, lo: float, hi: float) -> float:
    """Least angle (deg, to 1e-6) in lo..hi at which ``poly``, turned by turn * angle about ``origin``, meets ``other``."""
    from shapely import affinity

    gap = lambda a: affinity.rotate(poly, turn * a, origin=tuple(origin)).distance(other)  # noqa: E731
    if gap(lo) <= 0.0:
        raise ValueError(f"already in contact at {lo} deg")
    hi = next((a for a in np.arange(lo + 0.25, hi + 0.25, 0.25) if gap(a) <= 0.0), None)
    if hi is None:
        raise ValueError("no contact in the range")
    lo = hi - 0.25
    while hi - lo > 1e-6:
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if gap(m) > 0.0 else (lo, m)
    return float(hi)


def open_stops(sc, nut_rel, N: np.ndarray, S: np.ndarray, sear_ref: float) -> dict[str, Any]:
    """Where the two parts first meet their soft open stops, in the sim's own angles (nut: 0 = the spec's outline, + =
    opening; sear: opening = - sim angle, 0 = the spec's outline), and the nut's contact arm. The nut is the sim's own
    outline on the drawn sleeve (its true circle); the sear is the drawn lug on the drawn 98A block, cut at mid block."""
    from shapely import affinity
    from shapely.geometry import Point, Polygon
    from shapely.ops import nearest_points

    V = np.unique(np.round(_mesh(sc, SLEEVE_NODE).vertices[:, [0, 2]], 6), axis=0)
    c0 = (V.min(0) + V.max(0)) / 2
    c, res = _fit_centre(V[np.abs(np.hypot(*(V - c0).T) - SLEEVE_R_MM) < 0.02], SLEEVE_R_MM)
    nut = affinity.translate(Polygon(nut_rel), *N)
    nut_open = _first_touch(nut, Point(c).buffer(SLEEVE_R_MM, 512), N, -1.0, 10.0, 70.0)
    p = np.asarray(nearest_points(affinity.rotate(nut, -(nut_open - 0.01), origin=tuple(N)), Point(c))[0].coords[0])
    arm = abs(_cross(c - N, (c - p) / np.hypot(*(c - p))))
    blk = _mesh(sc, STOP_BLOCK_NODE)
    y = float(blk.bounds[:, 1].mean())
    turn = _first_touch(_cut_y(_mesh(sc, SEAR_NODES[0]), y), _cut_y(blk, y), S, 1.0, 10.0, 60.0)
    return {"nut_open_deg": round(nut_open, 3), "nut_contact_B": p.tolist(), "nut_contact_arm_mm": arm,
            "sleeve": {"c_B": c.tolist(), "r": SLEEVE_R_MM, "fit_residual_mm": res},
            "sear_block_open_deg": round(turn + sear_ref, 3), "sear_block_turn_from_cad_pose_deg": round(turn, 3),
            "block_cut_y_B": y}


def section_centre(sc, node: str, y: float) -> np.ndarray:
    """Centre (B x, z) of a round part's section at y."""
    s = _mesh(sc, node).section(plane_origin=[0.0, y, 0.0], plane_normal=[0.0, 1.0, 0.0])
    q = np.vstack([np.asarray(e) for e in s.discrete])[:, [0, 2]]
    return (q.max(0) + q.min(0)) / 2


def midarm_joint(sc) -> np.ndarray:
    """Centre (B x, z) of the midarm's 3.1 mm hole, the lever joint, as exported."""
    s = _mesh(sc, MIDARM).section(plane_origin=[0, 1.5, 0], plane_normal=[0, 1, 0])
    q = np.vstack([np.asarray(e) for e in s.discrete if abs(np.ptp(np.asarray(e)[:, 0]) - 3.1) < 0.05])[:, [0, 2]]
    return (q.max(0) + q.min(0)) / 2


def closer_parts(sc) -> dict[str, Any]:
    """The closer and the midarm from the export (CLOSER-IN-SIM), each in the frame of the part that carries it, so the pose
    of the export (stowed) does not matter:
    - pin_rel_pins: the closer pin, origin the rear pin, x axis towards the front pin;
    - bush_rel_pin: the bushing's collar about the pin, turned to the straight slot (x along the slot);
    - midarm_rel_eye: the midarm's outline inside the nut's width, origin its eye on the rear pin, x axis towards the
      lever joint, joint_mm away."""
    from shapely import affinity
    from shapely.ops import unary_union

    r, f, c = (section_centre(sc, n, 5.0) for n in (REAR_DOWEL, FRONT_DOWEL, CLOSER_DOWEL))
    u = (f - r) / np.hypot(*(f - r))
    cut, other = _cut_y(_mesh(sc, CLOSER_BUSH), Y_BUSH), _cut_y(_mesh(sc, CLOSER_BUSH_M), -Y_BUSH)
    if cut.hausdorff_distance(other) > TOL_MM:
        raise RuntimeError("the two closer bushings do not have the same outline: solve each side")
    j = midarm_joint(sc)
    arm = unary_union([_cut_y(_mesh(sc, MIDARM), y) for y in Y_MIDARM])
    arm = affinity.rotate(arm, -math.degrees(math.atan2(j[1] - r[1], j[0] - r[0])), origin=tuple(r))
    return {"pin_rel_pins": [round(float((c - r) @ u), 5), round(_cross(u, c - r), 5)],
            "bush_rel_pin": _ring(affinity.rotate(cut, BUSH_TURN_DEG, origin=tuple(c)), c, 5e-4),
            "midarm_rel_eye": _ring(arm, r), "midarm_joint_mm": round(float(np.hypot(*(j - r))), 4)}


def extract(mesh_set: str = MESH_SET, pivots_B: dict[str, Any] | None = None) -> dict[str, Any]:
    """CAD contact outlines and features in the sim frames (relative to the spec pivots, B axes)."""
    from shapely import affinity
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union

    sc = _scene(mesh_set)
    glb = glb_path(mesh_set)
    spec = json.loads((REPO / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
    piv = pivots_B or spec["pivots_B"]
    T = np.asarray(piv["trigger"], float)
    S = np.asarray(piv["sear"], float)
    nose = sear_ref_from_nose(sc, S, spec["parameters"])
    sear_ref = nose["sear_ref_deg"]
    stops = open_stops(sc, spec["profiles_rel_B"]["nut"], np.asarray(piv["nut"], float), S, sear_ref)
    blk = block_exact(sc)
    rol = roller_exact(sc)
    trig = unary_union([_silhouette(_mesh(sc, n)) for n in TRIGGER_NODES] + [blk["polygon"]])
    trig = trig.difference(cheek_strip(sc).difference(blk["polygon"]).buffer(1e-3, join_style=2)).union(blk["polygon"])
    trig = trig.buffer(2e-3, join_style=2).buffer(-2e-3, join_style=2)      # closes the hair-thin leftovers of the cut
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
                  "sear angle 0 = CAD body turned by -sear_ref_deg (from the CAD nose dowel)",
        "stops_deg": {"sear_close": SEAR_CLOSE_DEG, "nut_open": stops["nut_open_deg"]},
        "pivots_B": {"trigger": T.tolist(), "sear": S.tolist()},
        "profiles_rel_B": {"trigger": _ring(trig, T, 5e-4), "sear": _ring(sear, S)},
        "closer": closer_parts(sc),
        "sear_trigger": {"dowel": {"c_rel_sear_B": (roller_c_sim - S).tolist(), "r": ROLLER_R_MM},
                         "blade": {"chain_rel_trigger_B": chain}},
        "readback": {"nose_dowel": nose, "open_stops": stops, "roller": rol, "block": {k: v for k, v in blk.items() if k != "polygon"},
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
