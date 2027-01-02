"""PX2 twin part map: every CAD mesh node mapped to a cycle-contract body, with each moving part's pose in the mesh.

    python -m tools.twin_partmap --mesh px2_2026-11-15                 # write the map
    python -m tools.twin_partmap --mesh px2_2026-11-15 --check         # exit 1 if the committed map is stale
    python -m tools.twin_partmap --mesh <id> --preset <preset>         # another export / preset
    python -m tools.twin_partmap --mesh px2_2026-12-04 --build p2_pick # an export of a twin build (TWIN-13):
                                                                       # design and snapshot from the build

Output: ``px2_twin/web/3d/twin/partmap_<mesh id>.json`` (TWIN-3; TWIN-7 applies it in the viewer).

The mesh (``data/meshes/<id>/px2.glb`` + ``parts.json``, written by ``tools/mesh_pipeline.py``) is baked at
the CAD Load pose, one node per CAD occurrence, frame B mm. For each rigid contract part the map stores
``cad_pose``: that part's contract pose (origin_B, axis_B, angle_deg, same conventions as
``px2_twin/core/cycle.py`` RigidPose) *in this mesh*. At a cycle sample the viewer moves the part's nodes by

    T(u) = pose(u) o cad_pose^-1,   pose = translate(origin_B) . rotate(axis_B, angle_deg)

``cad_pose`` is found from mesh features only (pin axes, hole circles, outlines, the limb's straight tip
segment) and the contract's own reference geometry (the same preset and CAD snapshot fields that
``CycleModel.parts()`` publishes). Each part's reference points, placed with ``cad_pose``, are compared with
the mesh features; a part whose worst point is off by more than ``TOL_MM`` comes out ``animated: false``. Every rigid
part must move, so the tool then ends with an error that names the part and its residual, and writes no map
(TWIN-CAM-STILL: both cams stood still on the page after a map made with an old cam's holes). To keep a part still on
purpose: ``--allow-still <part> "<reason>"``; the reason is written into the map (``still_allowed``).

A twin build's map (``--build``) also gets the carriage's plastic sliders as three parts of their own, turned along
their slots (``tools/twin_cushions.py``; CUSHIONS-BACK).

Name rules: ``NAME_TABLE`` below is the only place where CAD names appear. A new export with renamed parts
needs an edit of that table and nothing else (``tests/test_twin_partmap.py`` shows it on a renamed copy).

Provenance: every number here is derived from the CAD (mesh export and snapshot); nothing is simulated.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Iterable

import numpy as np

REPO = Path(__file__).resolve().parent.parent
MESH_DIR = REPO / "data" / "meshes"
OUT_DIR = REPO / "px2_twin" / "web" / "3d" / "twin"
# The cam's current export: bearing bore and one post hole. tests/test_twin_partmap.py holds its holes to the last accepted
# CAD read (data/cad_sync/reference.json), so a cam whose holes move in the CAD asks for a new export here.
CAM_FACES_DEFAULT = REPO / "data" / "cad_exports" / "2026-12-04_TWIN-13_raw" / "twin13_cams_allfaces.json"
# The cam of 1 December, two post holes: only for a preset's map without --build (the 2026-11-15 set of cad_baseline).
CAM_FACES_PRESET = REPO / "data" / "cad_exports" / "2026-12-01_CAD-11_raw" / "cad11_cams_allfaces.json"

TOOL_VERSION = "1.0.0"
TOL_MM = 0.5            # acceptance: reference points land on mesh features within 0.5 mm
CHECK_ABS = 2e-3        # --check: numbers equal to 2 micrometres / 0.002 deg (float noise across machines)
AXIS_XZ = (0.0, -1.0, 0.0)   # px2_twin/core/cycle.py
AXIS_XY = (0.0, 0.0, 1.0)

# ---------------------------------------------------------------------------------------------------------
# THE NAME TABLE. One row per rule: (assembly regex, product regex, group, feature role).
# A node takes the FIRST row whose two regexes match its ``assembly`` and ``product`` (parts.json).
# group: a contract part id (lever, midarm, carriage, nut, sear, trigger, cam_left, cam_right,
#        limb_tip_left, limb_tip_right), "limbs", "string", "static" or "unassigned".
# role:  the mesh feature the pose finder reads from that node (None = the node only rides along).
# A node that matches no row is static. Rows sending a whole moving sub-assembly to "unassigned" come last:
# an unknown node inside a moving sub-assembly stays static and is reported.
# ---------------------------------------------------------------------------------------------------------
NAME_TABLE: list[tuple[str, str, str, str | None]] = [
    # strings and cables: CAD bodies hidden, tubes drawn along the sims' polylines
    (r".", r"^LoadPrimaryString\^", "string", "string_primary"),
    (r".", r"^LoadSecondarySpring\^", "string", "cable_secondary"),
    (r".", r"^LoadSecondaryString\^", "string", "cable_secondary"),          # name since CAD-A (2026-12-04 export)
    (r".", r"^LoadPrimaryString_ext$", "string", "string_primary"),
    (r".", r"^LoadCable[PM]_ext$", "string", "cable_secondary"),
    # limbs (deformed mesh, matched to their shape id by side and height)
    (r".", r"^25mm Limb$", "limbs", "limb"),
    # cams and the limb-tip groups (everything clamped on the tips rides the tip pose)
    (r"^A\. Cam$", r"^LeftCam$", "cam_left", "cam"),
    (r"^A\. Cam$", r"^6X25$", "limb_tip_left", "axle_pin"),
    (r"^A\. Cam$", r".", "limb_tip_left", None),
    (r"^MirrorA\. Cam$", r"^MirrorLeftCam$", "cam_right", "cam"),
    (r"^MirrorA\. Cam$", r"^Mirror6X25$", "limb_tip_right", "axle_pin"),
    (r"^MirrorA\. Cam$", r".", "limb_tip_right", None),
    # cocking lever and midarm
    # the pivot pin is 31.4 long since BOW-EDITS-CAD (12-28), 33 before
    (r"^A\. Arm$", r"^(3x33 Dowel|3x31\.4 Dowel)$", "static", "lever_pivot_pin"),
    (r"^A\. Arm$", r"^(PlateArm|PlateArm_ ?M|ArmSpacer|M3x25|Magnet 6x2 N52)$", "lever", None),   # the magnet sits in the hand bar
    (r"^A\. Arm$", r"^3x27 Dowel$", "midarm", "joint_pin"),
    (r"^A\. Arm$", r"^(PlateMidarmV2|PlateMidarmV2_M|Tilt1|Tilt2|M3x8|3x10|3X11\.9)$", "midarm", None),
    # carriage
    (r"^A\. Slider$", r"^3x27 Dowel$", "carriage", "carriage_pin"),
    # 2026-12-04 export: front pin 3x33 (2026-11-29), rear pin 5x33 (CAD-C), the sliders, spacers and closer-rod
    # dowels on them (CAD-C, CAD-09)
    (r"^A\. Slider$", r"^(3x33 Dowel|5x33 Dowel)$", "carriage", "carriage_pin"),
    (r"^A\. Slider$", r"^(2x2 Oblong Slider_RearPin_D5|4\.3x0 Oblong Slider|Mirror2x1 Oblong Slider Trimmed|"
                      r"3x7\.5 Dowel|M3 4mm Thick Spacer|M5 4mm Thick Spacer)$", "carriage", None),
    (r"^A\. Slider$", r"^M3x20 Countersunk$", "carriage", "carriage_top_screw"),
    (r"^A\. Slider$", r"^M2\.5x16$", "carriage", None),
    (r"^A\. Slider$", r"^(PlateSliderV3|PlateSliderV3_M|SliderSpacer|2x2 Oblong Slider|2x1 Oblong Slider"
                      r"( Trimmed)?)$", "carriage", None),
    # trigger group
    (r"^A\. Slider$", r"^NutV2$", "nut", "latch_outline"),
    (r"^A\. Slider$", r"^Sear$", "sear", "latch_outline"),
    (r"^A\. Slider$", r"^(TriggerLeft|TriggerRight)$", "trigger", "latch_outline"),
    (r"^A\. Slider$", r"^(M3x6|M3x4)$", "trigger", None),
    (r"^A\. Slider$", r"^M3x35-23$", "static", "latch_pivot_pin"),
    # 2026-12-04 export: the final trigger (CAD-D1..D5). Pivot pins; the sear's roller set (CAD-D2); the release
    # block, its dowel, the plunger and the trigger spring sit in the trigger halves (CAD-D3, CAD-D5); stop pins,
    # cross-bolt safety, its bushes, the detent wire and the sear spring are body-fixed (the spring is not drawn
    # deforming)
    (r"^A\. Slider$", r"^TriggerPivotPin$", "static", "latch_pivot_pin"),
    (r"^A\. Slider$", r"^SearRoller$", "sear", "latch_outline"),        # the sim's sear outline runs over its rim
    (r"^A\. Slider$", r"^(SearRollerAxle|SearNeedle|3x10 Dowel)$", "sear", None),
    # Gabriel 12-20 ("a grey washer looking object which looks out of place"): the two M2 washers either side of the
    # sear roller ride on its axle (12-20 mesh: centred on the roller axis); unassigned they stayed at the CAD pose
    # while the sear turned. The sear spring's spacers sit on its body-fixed pin D, with the spring
    (r"^A\. Slider$", r"^M2 Washer$", "sear", None),
    (r"^A\. Slider$", r"^(SearSpringSpacerA|SearSpringSpacerB)$", "static", None),
    (r"^A\. Slider$", r"^TriggerReleaseBlock$", "trigger", "latch_outline"),
    (r"^A\. Slider$", r"^(TriggerBlockDowel|TriggerPlunger|TriggerSpring)$", "trigger", None),
    (r"^A\. Slider$", r"^(StopPin2x24|SafetyStopBolt|SafetyBolt|SafetyDetentWire|EccentricBush|DetentWire|SearSpring)$", "static", None),
    # body-fixed parts of the moving sub-assemblies
    (r"^A\. Slider$", r"^(SliderBody_MidPlate2|SliderBody_MidPlateV2|SliderBody_OutPlateV2|"
                      r"MirrorSliderBody_MidPlateV2|MirrorSliderBody_OutPlateV2|FrontSpacer|BoltGuide|FrontLock|"
                      r"Magnet 6x2 N52|Magnet 10x3x2 N52|M3x25|M3x25 Countersunk|M3 Nut|TriggerSpringSupport|IgliCoating)$", "static", None),
    # anything else inside a moving sub-assembly: reported, stays static
    (r"^(A\. Arm|A\. Cam|MirrorA\. Cam|A\. Slider)$", r".", "unassigned", None),
]

RIGID_XZ = ("lever", "midarm", "carriage", "nut", "sear", "trigger")
RIGID_XY = ("cam_left", "cam_right", "limb_tip_left", "limb_tip_right")
RIGID_PARTS = RIGID_XZ + RIGID_XY   # every one of them must move on the page (still_parts)
GROUPS = RIGID_PARTS + ("limbs", "string", "static", "unassigned")
STRING_SHAPES = {"string_primary": ["string_primary_left", "string_primary_right"],
                 "cable_secondary": ["cable_secondary_left", "cable_secondary_right"]}


# ---------------------------------------------------------------------------------------------------------
# Name table
# ---------------------------------------------------------------------------------------------------------
def classify(parts: list[dict], table: list[tuple[str, str, str, str | None]] = NAME_TABLE) -> dict[str, dict]:
    """node -> {group, role, rule}: first matching row of the table; no row = static."""
    rows = [(re.compile(a), re.compile(p), g, r) for a, p, g, r in table]
    for _a, _p, g, _r in table:
        if g not in GROUPS:
            raise ValueError(f"name table: unknown group {g!r}")
    out: dict[str, dict] = {}
    for p in parts:
        node, asm, prod = p["node"], p.get("assembly", ""), p["product"]
        if node in out:
            raise ValueError(f"duplicate node {node!r} in the manifest")
        hit = {"group": "static", "role": None, "rule": None}
        for i, (ra, rp, g, r) in enumerate(rows):
            if ra.search(asm) and rp.search(prod):
                hit = {"group": g, "role": r, "rule": i}
                break
        out[node] = hit
    return out


# ---------------------------------------------------------------------------------------------------------
# Geometry helpers (pure numpy)
# ---------------------------------------------------------------------------------------------------------
def _r(x: float, nd: int = 4) -> float:
    return float(round(float(x), nd)) + 0.0


def _rv(v: Iterable[float], nd: int = 4) -> list[float]:
    return [_r(x, nd) for x in v]


def kasa(p: np.ndarray) -> tuple[np.ndarray, float, float]:
    """Algebraic circle fit: centre, radius, max radial residual."""
    a = np.c_[2.0 * p, np.ones(len(p))]
    b = (p ** 2).sum(1)
    c = np.linalg.lstsq(a, b, rcond=None)[0]
    r = math.sqrt(max(0.0, c[2] + c[0] ** 2 + c[1] ** 2))
    res = float(np.abs(np.linalg.norm(p - c[:2], axis=1) - r).max())
    return c[:2], r, res


def rot2(theta_deg: float) -> np.ndarray:
    """Rotation from +first axis toward +second axis (x->z for XZ parts, x->y for XY parts)."""
    t = math.radians(theta_deg)
    return np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])


def place(local: np.ndarray, origin: np.ndarray, theta_deg: float) -> np.ndarray:
    return np.asarray(local, float) @ rot2(theta_deg).T + np.asarray(origin, float)


def procrustes(local: np.ndarray, meas: np.ndarray) -> tuple[np.ndarray, float]:
    """Rigid 2-D fit meas ~ R(theta) local + t (no scale). Returns (t, theta_deg)."""
    p, q = np.asarray(local, float), np.asarray(meas, float)
    pc, qc = p.mean(0), q.mean(0)
    h = (p - pc).T @ (q - qc)
    theta = math.atan2(h[0, 1] - h[1, 0], h[0, 0] + h[1, 1])
    t = qc - rot2(math.degrees(theta)) @ pc
    return t, math.degrees(theta)


def seg_dist(pts: np.ndarray, segs: np.ndarray) -> np.ndarray:
    """Distance from each point to the nearest of the segments (n, 2, 2)."""
    a, b = segs[:, 0], segs[:, 1]
    ab = b - a
    ll = (ab ** 2).sum(1) + 1e-12
    out = np.empty(len(pts))
    for i, q in enumerate(pts):
        t = np.clip(((q - a) * ab).sum(1) / ll, 0.0, 1.0)
        out[i] = np.linalg.norm(a + t[:, None] * ab - q, axis=1).min()
    return out


def pin_axis(vertices: np.ndarray, axis: int) -> dict:
    """Axis of a pin (dowel, screw, bushing) along coordinate ``axis``: median centre of every ring of vertices
    that is a circle to 0.01 mm. Rings of a non-round head or a flat are rejected, so the result is the axis of
    the round part (a bounding-box centre is not: the 3x27 dowel's head is off-centre by 0.13 mm)."""
    others = [i for i in range(3) if i != axis]
    v = np.asarray(vertices, float)
    lv = np.round(v[:, axis], 3)
    centres, radii = [], []
    for level in np.unique(lv):
        ring = np.unique(np.round(v[lv == level][:, others], 5), axis=0)
        if len(ring) < 8:
            continue
        c, r, res = kasa(ring)
        groups = [ring] if res <= 0.01 else []
        if res > 0.01:   # concentric rings at one level (chamfer, shoulder): split by radius
            rr = np.linalg.norm(ring - c, axis=1)
            order = np.argsort(rr)
            cut = np.where(np.diff(rr[order]) > 0.05)[0]
            groups = [ring[idx] for idx in np.split(order, cut + 1)]
        for g in groups:
            if len(g) < 8:
                continue
            c, r, res = kasa(g)
            if res <= 0.01 and r > 0.2:
                centres.append(c)
                radii.append(r)
    if not centres:
        return {"ok": False, "reason": "no round ring of vertices found"}
    cs = np.array(centres)
    med = np.median(cs, axis=0)
    spread = float(np.linalg.norm(cs - med, axis=1).max())
    return {"ok": True, "centre": med, "spread_mm": spread, "n_rings": len(cs), "r_min": min(radii),
            "r_max": max(radii)}


def long_axis(bounds: np.ndarray) -> int:
    return int(np.argmax(bounds[1] - bounds[0]))


# ---------------------------------------------------------------------------------------------------------
# Mesh access
# ---------------------------------------------------------------------------------------------------------
class Mesh:
    def __init__(self, mesh_dir: Path):
        import trimesh  # noqa: PLC0415  (heavy import only when a mesh is read)

        self.dir = Path(mesh_dir)
        self.manifest_path = self.dir / "parts.json"
        self.glb_path = self.dir / "px2.glb"
        self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.scene = trimesh.load(str(self.glb_path), force="scene", process=False)
        self._cache: dict[str, Any] = {}
        missing = [p["node"] for p in self.manifest["parts"] if p["node"] not in self.scene.graph.nodes_geometry]
        if missing:
            raise ValueError(f"nodes of parts.json missing in the GLB: {missing[:5]}")

    def mesh(self, node: str):
        if node not in self._cache:
            import trimesh  # noqa: PLC0415

            tf, gname = self.scene.graph[node]
            m = self.scene.geometry[gname].copy()
            m.apply_transform(tf)
            self._cache[node] = m
        return self._cache[node]

    def section_loops(self, node: str, normal: int, level: float) -> list[np.ndarray]:
        """Closed loops of the mesh cut by the plane coordinate[normal] = level, in the other two coordinates."""
        n = [0.0, 0.0, 0.0]
        n[normal] = 1.0
        o = [0.0, 0.0, 0.0]
        o[normal] = float(level)
        s = self.mesh(node).section(plane_origin=o, plane_normal=n)
        if s is None:
            return []
        others = [i for i in range(3) if i != normal]
        return [np.asarray(e)[:, others] for e in s.discrete]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------------------
# Contract reference geometry (the same fields CycleModel.parts() publishes)
# ---------------------------------------------------------------------------------------------------------
def reference_geometry(preset: str, snapshot: str, cam_faces: Path = CAM_FACES_DEFAULT, design=None) -> dict:
    """``design``: a DesignSpec to use instead of ``load_preset(preset)`` (a twin build's design, TWIN-13)."""
    from px2_twin.core.cad_import import load_snapshot  # noqa: PLC0415
    from px2_twin.core.engine import load_preset  # noqa: PLC0415
    from px2_twin.sims.latch_contact.sim import _resolve_latch_geometry  # noqa: PLC0415
    from px2_twin.sims.draw_force.sim import limb_frame_cad  # noqa: PLC0415

    dsg = design if design is not None else load_preset(preset)
    cad = load_snapshot(snapshot)
    sear_piv, trig_piv, nut_poly, sear_poly, trig_poly = _resolve_latch_geometry(dsg, cad)
    cg = dsg.carriage
    holes = []
    for ring in cad.plate_holes_C:
        c, r, _res = kasa(np.asarray(ring, float))
        holes.append((c, r))
    # carriage plate holes in C: rear pin hole at the origin, front pin hole, top spacer hole
    spacer = max(holes, key=lambda h: h[0][1])
    ref = {
        "preset": preset, "snapshot": snapshot,
        "lever": {"pivot_B": tuple(dsg.lever.pivot_B), "crank_radius_mm": float(dsg.lever.crank_radius_mm)},
        "midarm": {"length_mm": float(dsg.lever.midarm_length_mm)},
        "carriage": {"front_pin_C": (float(cg.dx), float(cg.zF - cg.zR)),
                     "spacer_hole_C": tuple(float(x) for x in spacer[0]), "spacer_hole_r_mm": float(spacer[1]),
                     "spacer_source": f"{snapshot}.json plate_holes_C (circle fit of the top hole ring)"},
        "nut": {"pivot_B": tuple(dsg.latch.nut_pivot_B), "poly_rel_B": [list(p) for p in nut_poly]},
        "sear": {"pivot_B": tuple(sear_piv), "poly_rel_B": [list(p) for p in sear_poly]},
        "trigger": {"pivot_B": tuple(trig_piv), "poly_rel_B": [list(p) for p in trig_poly]},
        "cam": {"axle_B": tuple(cad.load_pose.axle_B), "phi_deg": float(cad.load_pose.phi_deg),
                "axle_z_B": float(cad.cam.axle_z_B)},
        # LIMB-TWIN: the tip frame of the limb draw_force solves for this design (TipGrip on root_model 'crown_tpu')
        "limb": {"axle_offset_local": tuple(limb_frame_cad(dsg, cad).limb.axle_offset_local),
                 "z_centres_B": list(cad.limb.z_centres_B), "thickness_mm": float(cad.limb.base_thickness_mm)},
    }
    # Cam: through holes of the LeftCam part (bearing bore r 5.0, the two Ø7 post holes r 3.5), part frame =
    # the twin's cam frame (CAD-11, analytic faces read from the part document).
    faces = json.loads(Path(cam_faces).read_text(encoding="utf-8"))["LeftCam"]["faces"]
    boxes: dict[tuple[float, float, float], list[float]] = {}
    for f in faces:
        if f.get("k") == "cyl" and abs(abs(f["ax"][2]) - 1.0) < 1e-6 and any(abs(f["r"] - r) < 0.02 for r in (5.0, 3.5)):
            key = (round(f["o"][0], 4), round(f["o"][1], 4), round(f["r"], 4))
            b = f["box"]
            u = boxes.setdefault(key, [b[0], b[1], b[3], b[4]])
            boxes[key] = [min(u[0], b[0]), min(u[1], b[1]), max(u[2], b[3]), max(u[3], b[4])]
    # a hole is a full circle: its faces together span 2r in x and in y (an outline arc of the same radius does not)
    ref["cam"]["holes_local"] = [[x, y, r] for (x, y, r), u in sorted(boxes.items())
                                 if u[2] - u[0] > 2 * r - 0.01 and u[3] - u[1] > 2 * r - 0.01]
    cf = Path(cam_faces).resolve()
    cf_name = cf.relative_to(REPO).as_posix() if cf.is_relative_to(REPO) else cf.as_posix()
    ref["cam"]["holes_source"] = (f"{cf_name}: LeftCam z-axis cylinders "
                                  "r 5.0 (bearing bore) and r 3.5 (post through holes)")
    return ref


# ---------------------------------------------------------------------------------------------------------
# Pose finders
# ---------------------------------------------------------------------------------------------------------
def _pins(mesh: Mesh, nodes: list[str], axis: int) -> list[tuple[str, np.ndarray, dict]]:
    out = []
    for n in nodes:
        fit = pin_axis(mesh.mesh(n).vertices, axis)
        if fit["ok"]:
            out.append((n, fit["centre"], fit))
    return out


def _point_rows(names: list[str], local: np.ndarray, meas: np.ndarray, origin: np.ndarray, theta: float,
                features: list[str]) -> list[dict]:
    placed = place(local, origin, theta)
    return [{"point": nm, "feature": ft, "placed": _rv(p), "mesh": _rv(q), "residual_mm": _r(np.linalg.norm(p - q))}
            for nm, ft, p, q in zip(names, features, placed, meas)]


def _finish(part: str, nodes: list[str], plane: str, origin2: np.ndarray, theta: float, rows: list[dict],
            method: str, third: float, extra: dict | None = None) -> dict:
    if plane == "xz":
        origin = [origin2[0], 0.0, origin2[1]]
        axis = AXIS_XZ
    else:
        origin = [origin2[0], origin2[1], third]
        axis = AXIS_XY
    res = max(r["residual_mm"] for r in rows) if rows else float("nan")
    ok = bool(rows) and res <= TOL_MM
    d = {"nodes": sorted(nodes), "n_nodes": len(nodes),
         "cad_pose": {"origin_B": _rv(origin), "axis_B": list(axis), "angle_deg": _r(theta)},
         "method": method, "reference_points": rows, "residual_mm": _r(res), "animated": ok,
         "reason": None if ok else f"worst reference point {res:.3f} mm off the mesh feature (> {TOL_MM} mm)"}
    if extra:
        d.update(extra)
    return d


def _fail(part: str, nodes: list[str], reason: str) -> dict:
    return {"nodes": sorted(nodes), "n_nodes": len(nodes), "cad_pose": None, "method": None,
            "reference_points": [], "residual_mm": None, "animated": False, "reason": reason}


def _role_nodes(cls: dict[str, dict], role: str, group: str | None = None) -> list[str]:
    return sorted(n for n, c in cls.items() if c["role"] == role and (group is None or c["group"] == group))


def pose_lever_midarm(mesh: Mesh, cls: dict, ref: dict, members: dict[str, list[str]]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    piv = _pins(mesh, _role_nodes(cls, "lever_pivot_pin"), 1)
    jnt = _pins(mesh, _role_nodes(cls, "joint_pin"), 1)
    rear = _carriage_pins(mesh, cls)
    lv = ref["lever"]
    if len(piv) != 1 or len(jnt) != 1:
        out["lever"] = _fail("lever", members["lever"], f"need one lever pivot pin and one joint pin, found "
                             f"{len(piv)} and {len(jnt)}")
    else:
        local = np.array([[0.0, 0.0], [lv["crank_radius_mm"], 0.0]])
        meas = np.array([piv[0][1], jnt[0][1]])
        t, th = procrustes(local, meas)
        rows = _point_rows(["pivot", "midarm joint (crank radius)"], local, meas, t, th, [piv[0][0], jnt[0][0]])
        rows.append({"point": "pivot_B of the preset (the contract's lever origin)", "feature": piv[0][0],
                     "placed": _rv(lv["pivot_B"]), "mesh": _rv(piv[0][1]),
                     "residual_mm": _r(np.linalg.norm(np.asarray(lv["pivot_B"]) - piv[0][1]))})
        out["lever"] = _finish("lever", members["lever"], "xz", t, th, rows,
                               "rigid fit of pivot (0,0) and joint (crank radius, 0) to the pivot and joint pin axes "
                               "(rings of vertices); angle = direction pivot -> joint", 0.0)
    if len(jnt) != 1 or rear is None:
        out["midarm"] = _fail("midarm", members["midarm"], "need the joint pin and the carriage rear pin")
    else:
        local = np.array([[0.0, 0.0], [ref["midarm"]["length_mm"], 0.0]])
        meas = np.array([jnt[0][1], rear[0][1]])
        t, th = procrustes(local, meas)
        rows = _point_rows(["joint", "rear pin (midarm length)"], local, meas, t, th, [jnt[0][0], rear[0][0]])
        out["midarm"] = _finish("midarm", members["midarm"], "xz", t, th, rows,
                                "rigid fit of joint (0,0) and rear pin (midarm length, 0) to the joint pin and "
                                "carriage rear pin axes; angle = direction joint -> rear pin", 0.0)
    return out


def _carriage_pins(mesh: Mesh, cls: dict) -> tuple | None:
    pins = _pins(mesh, _role_nodes(cls, "carriage_pin"), 1)
    if len(pins) != 2:
        return None
    # rear pin = the one further back (smaller x_B). Before TWIN-13 the rule was "the lower one (zR < zF)", true
    # near the latch (2026-11-15 export) but not at stow, where the front pin is down on the path's arc
    # (2026-12-04 export); both exports give the same pair with the x rule.
    pins.sort(key=lambda p: p[1][0])
    return pins[0], pins[1]


def pose_carriage(mesh: Mesh, cls: dict, ref: dict, members: dict[str, list[str]]) -> dict:
    pins = _carriage_pins(mesh, cls)
    if pins is None:
        return _fail("carriage", members["carriage"], "need two carriage pins (rear, front)")
    rear, front = pins
    c = ref["carriage"]
    names = ["rear pin (origin)", "front pin"]
    local = [[0.0, 0.0], list(c["front_pin_C"])]
    meas = [rear[1], front[1]]
    feats = [rear[0], front[0]]
    sp = _pins(mesh, _role_nodes(cls, "carriage_top_screw"), 1)
    if len(sp) == 1:
        names.append("top spacer hole (M3 screw axis)")
        local.append(list(c["spacer_hole_C"]))
        meas.append(sp[0][1])
        feats.append(sp[0][0])
    local, meas = np.array(local), np.array(meas)
    t, th = procrustes(local, meas)
    rows = _point_rows(names, local, meas, t, th, feats)
    return _finish("carriage", members["carriage"], "xz", t, th, rows,
                   "rigid fit of the carriage frame C points (rear pin, front pin from the preset dx, zF - zR; top "
                   "spacer hole from the snapshot plate holes) to the pin axes; angle = carriage tilt (C -> B, "
                   "frames.c_to_b)", 0.0)


def pose_latch(mesh: Mesh, cls: dict, ref: dict, members: dict[str, list[str]]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    pins = _pins(mesh, _role_nodes(cls, "latch_pivot_pin"), 1)
    for part in ("nut", "sear", "trigger"):
        nodes = members[part]
        outl = [n for n in nodes if cls[n]["role"] == "latch_outline"]
        r = ref[part]
        if not pins or not outl:
            out[part] = _fail(part, nodes, "no pivot pin or no outline node")
            continue
        piv_ref = np.asarray(r["pivot_B"], float)
        pin = min(pins, key=lambda p: np.linalg.norm(p[1] - piv_ref))
        segs = []
        for n in outl:
            b = mesh.mesh(n).bounds
            for y in np.linspace(b[0][1] + 0.2, b[1][1] - 0.2, 7):
                for loop in mesh.section_loops(n, 1, y):
                    segs.append(np.stack([loop[:-1], loop[1:]], 1))
        if not segs:
            out[part] = _fail(part, nodes, "outline node has no section")
            continue
        segs_a = np.concatenate(segs)
        poly = np.asarray(r["poly_rel_B"], float)
        origin = pin[1]

        def rms(a: float) -> float:
            return float(np.sqrt((seg_dist(place(poly, origin, a), segs_a) ** 2).mean()))

        grid = np.arange(-90.0, 90.0001, 1.0)
        a0 = float(grid[int(np.argmin([rms(a) for a in grid]))])
        lo, hi = a0 - 1.0, a0 + 1.0          # golden-section refine
        g = (math.sqrt(5) - 1) / 2
        x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
        f1, f2 = rms(x1), rms(x2)
        for _ in range(40):
            if f1 < f2:
                hi, x2, f2 = x2, x1, f1
                x1 = hi - g * (hi - lo)
                f1 = rms(x1)
            else:
                lo, x1, f1 = x1, x2, f2
                x2 = lo + g * (hi - lo)
                f2 = rms(x2)
        th = 0.5 * (lo + hi)
        d = seg_dist(place(poly, origin, th), segs_a)
        rows = [{"point": "pivot_B of the preset (the contract's origin)", "feature": pin[0], "placed": _rv(piv_ref),
                 "mesh": _rv(origin), "residual_mm": _r(np.linalg.norm(piv_ref - origin))},
                {"point": f"outline poly_rel_B ({len(poly)} vertices), worst vertex", "feature": "+".join(outl),
                 "placed": None, "mesh": None, "residual_mm": _r(d.max()),
                 "rms_mm": _r(float(np.sqrt((d ** 2).mean())))}]
        out[part] = _finish(part, nodes, "xz", origin, th, rows,
                            "origin = pivot pin axis; angle = rotation of the contract outline poly_rel_B about it "
                            "that best fits the mesh sections (7 cuts across the part thickness)", 0.0)
    return out


def _axle(mesh: Mesh, cls: dict, group: str) -> tuple | None:
    pins = _pins(mesh, _role_nodes(cls, "axle_pin", group), 2)
    return pins[0] if len(pins) == 1 else None


def pose_cams(mesh: Mesh, cls: dict, ref: dict, members: dict[str, list[str]]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    cr = ref["cam"]
    holes = np.asarray(cr["holes_local"], float)
    for part, tip, sgn in (("cam_left", "limb_tip_left", 1.0), ("cam_right", "limb_tip_right", -1.0)):
        nodes = members[part]
        cams = [n for n in nodes if cls[n]["role"] == "cam"]
        axle = _axle(mesh, cls, tip)
        if len(cams) != 1 or axle is None:
            out[part] = _fail(part, nodes, "need one cam body and one axle pin")
            continue
        circles = []
        for loop in mesh.section_loops(cams[0], 2, cr["axle_z_B"]):
            c, r, res = kasa(loop)
            if res < 0.02:
                circles.append((c, r))
        local = holes[:, :2] * np.array([1.0, sgn])    # the -Y cam is the mirror: local y -> -y (contract)
        guess = place(local, axle[1], sgn * cr["phi_deg"])
        meas, names, free = [], [], list(range(len(circles)))   # a circle takes one hole only
        for (x, y, r), g in zip(holes, guess):
            cand = [i for i in free if abs(circles[i][1] - r) < 0.1]
            if not cand:
                break
            best = min(cand, key=lambda i: np.linalg.norm(circles[i][0] - g))
            free.remove(best)
            meas.append(circles[best][0])
            names.append(f"{'bearing bore' if r > 4 else 'post hole'} r {r:g} at local ({x:g}, {y:g})")
        if len(meas) != len(holes):
            out[part] = _fail(part, nodes, f"the cam faces' hole r {r:g} at ({x:g}, {y:g}) has no circle of its own in the "
                              f"mesh section ({len(holes)} holes, circles r {sorted(_r(c[1], 2) for c in circles)}): "
                              "are the cam faces (--cam-faces) those of this mesh's cam?")
            continue
        meas = np.array(meas)
        t, th = procrustes(local, meas)
        rows = _point_rows(names, local, meas, t, th, [cams[0]] * len(names))
        rows.append({"point": "axle pin axis (the contract's cam origin)", "feature": axle[0], "placed": _rv(t),
                     "mesh": _rv(axle[1]), "residual_mm": _r(np.linalg.norm(t - axle[1]))})
        snap_phi = sgn * cr["phi_deg"]
        out[part] = _finish(part, nodes, "xy", t, th, rows,
                            "rigid fit of the cam's through holes (CAD-11 part-frame centres) to the hole circles of "
                            "the mesh section at the axle z; angle = cam phi", cr["axle_z_B"],
                            {"snapshot_phi_deg": _r(snap_phi), "phi_minus_snapshot_deg": _r(th - snap_phi)})
    return out


def limb_tip_segment(loop: np.ndarray, axle: np.ndarray, thickness: float) -> dict | None:
    """The straight tip segment of a limb section loop: the two long antiparallel edges nearest the axle, one
    limb thickness apart. Returns its mid-thickness start (root side) and end (tip side)."""
    # merge consecutive collinear edges (a planar face may be tessellated in several edges)
    pts = [loop[0]]
    for q in loop[1:]:
        if np.linalg.norm(q - pts[-1]) < 1e-9:
            continue
        if len(pts) >= 2:
            u, v = pts[-1] - pts[-2], q - pts[-1]
            if abs(u[0] * v[1] - u[1] * v[0]) < 1e-4 * np.linalg.norm(u) * np.linalg.norm(v) and float(u @ v) > 0:
                pts[-1] = q
                continue
        pts.append(q)
    loop = np.array(pts)
    e0, e1 = loop[:-1], loop[1:]
    ln = np.linalg.norm(e1 - e0, axis=1)
    # LIMB-TWIN: an edge longer than 1.2 limb thicknesses (the 5 mm end face is not one). LIMB-PATH's CAD limb is held
    # straight over its last 8.4 mm only (the CAD tip grip, axle 10 mm from the straight's start): the old 10 mm floor
    # skipped it and took the root's straight, 240 mm away
    min_len = 1.2 * float(thickness)
    idx = [i for i in np.argsort(np.linalg.norm((e0 + e1) / 2 - axle, axis=1)) if ln[i] >= min_len][:2]
    if len(idx) != 2:
        return None
    a0, a1, b0, b1 = e0[idx[0]], e1[idx[0]], e0[idx[1]], e1[idx[1]]
    ua, ub = (a1 - a0) / ln[idx[0]], (b1 - b0) / ln[idx[1]]
    if float(ua @ ub) > -math.cos(math.radians(0.5)):
        return None
    w = b0 - a0
    gap = abs(float(ua[0] * w[1] - ua[1] * w[0]))
    near_a, far_a = (a0, a1) if np.linalg.norm(a0 - axle) < np.linalg.norm(a1 - axle) else (a1, a0)
    near_b, far_b = (b0, b1) if np.linalg.norm(b0 - axle) < np.linalg.norm(b1 - axle) else (b1, b0)
    start, end = (far_a + far_b) / 2, (near_a + near_b) / 2
    return {"start": start, "end": end, "theta_deg": math.degrees(math.atan2(*(end - start)[::-1])),
            "gap_mm": gap, "length_mm": float(np.linalg.norm(end - start)), "thickness_ok": abs(gap - thickness) < 0.2}


def pose_limb_tips(mesh: Mesh, cls: dict, ref: dict, members: dict[str, list[str]],
                   limb_shapes: dict[str, str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    lr = ref["limb"]
    for part, side, sgn in (("limb_tip_left", "left", 1.0), ("limb_tip_right", "right", -1.0)):
        nodes = members[part]
        axle = _axle(mesh, cls, part)
        limbs = sorted((sid, n) for sid, n in limb_shapes.items() if sid.startswith(f"limb_{side}_"))
        if axle is None or not limbs:
            out[part] = _fail(part, nodes, "need the axle pin and the limbs of this side")
            continue
        off = np.array([lr["axle_offset_local"][0], sgn * lr["axle_offset_local"][1]])
        segs = []
        for sid, n in limbs:
            b = mesh.mesh(n).bounds
            loops = mesh.section_loops(n, 2, 0.5 * (b[0][2] + b[1][2]))
            seg = limb_tip_segment(max(loops, key=len), axle[1], lr["thickness_mm"]) if loops else None
            if seg is None or not seg["thickness_ok"]:
                break
            segs.append((sid, n, seg))
        if len(segs) != len(limbs):
            out[part] = _fail(part, nodes, "no straight tip segment of limb thickness found on a limb section")
            continue
        th = float(np.mean([s[2]["theta_deg"] for s in segs]))
        origin = axle[1] - rot2(th) @ off
        rows = [{"point": f"origin (axle pin - R(angle) axle_offset_local) vs start of the straight tip segment "
                          f"of {sid}", "feature": f"{axle[0]} + {n}", "placed": _rv(origin), "mesh": _rv(s["start"]),
                 "residual_mm": _r(np.linalg.norm(origin - s["start"]))} for sid, n, s in segs]
        rows += [{"point": f"tip direction of {sid} vs the mean of the side", "feature": n, "placed": None,
                  "mesh": None, "angle_off_deg": _r(s["theta_deg"] - th),
                  "residual_mm": _r(abs(math.radians(s["theta_deg"] - th)) * s["length_mm"])} for sid, n, s in segs]
        out[part] = _finish(part, nodes, "xy", origin, th, rows,
                            "angle = direction of the limbs' straight tip segment (mesh section at each limb's "
                            "mid-height, mean of the side's limbs); origin = axle pin axis - R(angle) "
                            "axle_offset_local; checked against the segment's start (end of the elastica free "
                            "length)", ref["cam"]["axle_z_B"],
                            {"straight_tip_segment_mm": _r(float(np.mean([s[2]["length_mm"] for s in segs])))})
    return out


# ---------------------------------------------------------------------------------------------------------
# Limbs and strings
# ---------------------------------------------------------------------------------------------------------
def match_limbs(parts_by_node: dict[str, dict], nodes: list[str], z_centres: list[float]) -> tuple[dict, list]:
    """shape id -> node, by side (bbox centre y: + = left) and height (nearest limb z centre)."""
    names = ["upper", "lower"] if len(z_centres) == 2 else [f"z{i}" for i in range(len(z_centres))]
    shapes: dict[str, str] = {}
    rows = []
    for n in sorted(nodes):
        b = np.asarray(parts_by_node[n]["bbox_B"], float)
        c = b.mean(0)
        side = "left" if c[1] > 0 else "right"
        k = int(np.argmin([abs(c[2] - z) for z in z_centres]))
        sid = f"limb_{side}_{names[k]}"
        rows.append({"node": n, "shape_id": sid, "bbox_centre_B": _rv(c, 3),
                     "z_off_mm": _r(c[2] - z_centres[k], 3)})
        if sid in shapes:
            raise ValueError(f"two limb nodes map to {sid}: {shapes[sid]}, {n}")
        shapes[sid] = n
    return shapes, rows


def string_diameter(mesh: Mesh, node: str) -> dict:
    """Cord diameter: minor extent (PCA) of the cord's cross-section loops cut by planes x = const (an oblique
    cut of a round cord is an ellipse whose minor axis is the diameter); median over 9 cuts."""
    b = mesh.mesh(node).bounds
    ds = []
    for x in np.linspace(b[0][0], b[1][0], 11)[1:-1]:
        for loop in mesh.section_loops(node, 0, x):
            p = loop - loop.mean(0)
            if len(p) < 8:
                continue
            w, v = np.linalg.eigh(p.T @ p)
            minor = p @ v[:, 0]
            ds.append(float(minor.max() - minor.min()))
    if not ds:
        return {"diameter_mm": None, "method": "no section"}
    return {"diameter_mm": _r(float(np.median(ds)), 3), "min_mm": _r(min(ds), 3), "max_mm": _r(max(ds), 3),
            "n_cuts": len(ds),
            "method": "minor extent of the cross-section loops at 9 planes x = const (median)"}


# ---------------------------------------------------------------------------------------------------------
# Build the map
# ---------------------------------------------------------------------------------------------------------
def build_map(mesh_id: str, preset: str = "cad_baseline", table=NAME_TABLE, mesh_root: Path = MESH_DIR,
              cam_faces: Path | None = None, build: str | None = None, allow_still: dict[str, str] | None = None) -> dict:
    """``build``: a twin build (data/twin/builds/<name>.json). The reference geometry is then the build's own:
    its design (``px2_twin.twin.build.build_design``: the preset with the final trigger) and its CAD snapshot,
    the ones ``run_build`` simulates; the map's preset reads ``build:<name>`` like the build's run (TWIN-13).
    Without it: the preset and the snapshot of the mesh's frame check (the behaviour before TWIN-13).
    ``cam_faces``: default the cam's current export for a build, the cam of 1 December for a preset.
    ``allow_still``: part -> why it may stand still, written into the map; :func:`still_parts` lists the others."""
    cam_faces = cam_faces or (CAM_FACES_DEFAULT if build else CAM_FACES_PRESET)
    mesh = Mesh(Path(mesh_root) / mesh_id)
    man = mesh.manifest
    parts = man["parts"]
    by_node = {p["node"]: p for p in parts}
    cls = classify(parts, table)
    design = None
    if build:
        from px2_twin.twin.build import build_design, load_definition  # noqa: PLC0415

        defn = load_definition(build)
        design = build_design(defn)
        preset = f"build:{build}"
        snapshot = Path(str(defn["cad_snapshot"]["value"])).stem
    else:
        snapshot = Path(man.get("frame_check", {}).get("snapshot", "2026-11-29_baseline.json")).stem
    ref = reference_geometry(preset, snapshot, cam_faces, design)
    members: dict[str, list[str]] = {g: [] for g in GROUPS}
    for n, c in cls.items():
        members[c["group"]].append(n)

    limb_shapes, limb_rows = match_limbs(by_node, members["limbs"], ref["limb"]["z_centres_B"])
    poses: dict[str, dict] = {}
    poses.update(pose_lever_midarm(mesh, cls, ref, members))
    poses["carriage"] = pose_carriage(mesh, cls, ref, members)
    poses.update(pose_latch(mesh, cls, ref, members))
    poses.update(pose_cams(mesh, cls, ref, members))
    poses.update(pose_limb_tips(mesh, cls, ref, members, limb_shapes))

    strings = []
    role_counts: dict[str, int] = {}
    for n in members["string"]:
        r = cls[n]["role"]
        role_counts[r] = role_counts.get(r, 0) + 1
    for n in sorted(members["string"]):
        r = cls[n]["role"]
        d = string_diameter(mesh, n)
        shapes = STRING_SHAPES.get(r, [])
        if r == "cable_secondary" and role_counts.get(r, 0) == 2:
            y_mid = 0.5 * (by_node[n]["bbox_B"][0][1] + by_node[n]["bbox_B"][1][1])
            shapes = ["cable_secondary_left"] if y_mid > 0 else ["cable_secondary_right"]
        strings.append({"node": n, "role": r, "contract_shapes": shapes, **d})
    # a cord role with no CAD body in this export (2026-12-04: LoadPrimaryString's sweep fails, CAD-A3 redraws it)
    # still gets its tubes, with the diameter of a cord body measured in this mesh, said so
    measured = [b for b in strings if b.get("diameter_mm")]
    for role, shapes in STRING_SHAPES.items():
        if strings and not any(b["role"] == role for b in strings) and measured:
            src = measured[0]
            strings.append({"node": None, "role": role, "contract_shapes": shapes,
                            "diameter_mm": src["diameter_mm"],
                            "method": f"no CAD body for this role in the export; diameter of {src['node']} "
                                      f"({src['role']}) measured in this mesh"})

    counts = {g: len(members[g]) for g in GROUPS}
    listed = sum(counts.values())
    pm = {
        "format": "px2.twin.partmap",
        "version": TOOL_VERSION,
        "tool": "tools/twin_partmap.py",
        "frame": "B", "units": "mm, deg",
        "provenance": "derived: CAD mesh export and CAD snapshot geometry; no simulation, nothing measured on a part",
        "mesh": {"id": man["id"], "source_file": man.get("source", {}).get("file"),
                 "step_header_time": man.get("source", {}).get("step_header_time"),
                 "parts_json_sha256": sha256(mesh.manifest_path), "glb_sha256": sha256(mesh.glb_path),
                 "n_nodes": len(parts)},
        "preset": preset, "snapshot": snapshot,
        "tolerance_mm": TOL_MM,
        "pose_convention": ("cad_pose is the part's contract pose (px2_twin/core/cycle.py RigidPose) in this mesh: "
                            "origin_B, rotation angle_deg about axis_B through it. XZ parts: axis (0,-1,0), angle "
                            "from +X toward +Z; XY parts: axis (0,0,1), angle from +X toward +Y. Move a part's nodes "
                            "at sample u by T(u) = pose(u) o cad_pose^-1."),
        "parts": {p: {"animated": poses[p]["animated"], **poses[p]} for p in RIGID_PARTS},
        "limbs": {"nodes": sorted(members["limbs"]), "n_nodes": len(members["limbs"]),
                  "shapes": dict(sorted(limb_shapes.items())), "match": limb_rows,
                  "rule": "side by the sign of the bbox centre y (+Y = left), height by the nearest "
                          "cad.limb.z_centres_B (first = upper); shape ids limb_<left|right>_<upper|lower>",
                  "follows": "deformed mesh along the contract shape (TWIN-7)"},
        "string": {"nodes": sorted(members["string"]), "n_nodes": len(members["string"]), "hide": True,
                   "bodies": strings,
                   "note": "CAD bodies hidden; tubes drawn along the contract shapes with these diameters"},
        "static": {"nodes": sorted(members["static"]), "n_nodes": len(members["static"])},
        "unassigned": {"nodes": sorted(members["unassigned"]), "n_nodes": len(members["unassigned"]),
                       "note": "nodes of a moving sub-assembly that no name rule covers: they stay static"},
        "coverage": {"n_nodes": len(parts), "n_listed": listed, "per_group": counts,
                     "complete": listed == len(parts) and len(set(cls)) == len(parts)},
        "name_table": [{"assembly": a, "product": p, "group": g, "role": r} for a, p, g, r in table],
    }
    if build:  # CUSHIONS-BACK: the sliders as their own parts in every map of a twin build, never a separate step
        from tools import twin_cushions  # noqa: PLC0415

        pm = twin_cushions.patch(pm, mesh_id, build, mesh_root=Path(mesh_root))
    for p, why in (allow_still or {}).items():
        if p not in RIGID_PARTS or not why.strip():
            raise ValueError(f"allow_still: {p!r} needs to be one of {RIGID_PARTS}, with a reason")
        if not pm["parts"][p]["animated"]:
            pm["parts"][p]["still_allowed"] = why
    return pm


def still_parts(pm: dict) -> list[str]:
    """Parts that must move but stand still in this map, each with its residual and reason ([] = none)."""
    out = []
    for p in RIGID_PARTS:
        q = pm["parts"].get(p) or {}
        if q.get("animated") is not True and not q.get("still_allowed"):
            r = q.get("residual_mm")
            out.append(f"{p}: residual {'none' if r is None else f'{r} mm'}, {q.get('reason') or 'not in the map'}")
    return out


def _dumps(d: dict) -> str:
    return json.dumps(d, indent=1, ensure_ascii=False) + "\n"


def out_path(mesh_id: str, out_dir: Path = OUT_DIR) -> Path:
    return Path(out_dir) / f"partmap_{mesh_id}.json"


def diff(a: Any, b: Any, path: str = "", tol: float = CHECK_ABS) -> list[str]:
    """Differences between two maps; numbers equal within ``tol``."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = [f"{path}.{k}: only in one map" for k in sorted(set(a) ^ set(b))]
        for k in sorted(set(a) & set(b)):
            out += diff(a[k], b[k], f"{path}.{k}", tol)
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} != {len(b)}"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff(x, y, f"{path}[{i}]", tol)
        return out
    if isinstance(a, bool) or isinstance(b, bool) or not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return [] if a == b else [f"{path}: {a!r} != {b!r}"]
    if math.isnan(a) and math.isnan(b):
        return []
    return [] if abs(a - b) <= tol else [f"{path}: {a} != {b}"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mesh", required=True, help="mesh set id under data/meshes/")
    ap.add_argument("--preset", default="cad_baseline", help="preset that matches the mesh (default cad_baseline)")
    ap.add_argument("--build", default=None,
                    help="twin build the mesh draws (e.g. p2_pick): design and snapshot from the build definition, "
                         "preset recorded as build:<name> (replaces --preset)")
    ap.add_argument("--check", action="store_true", help="exit 1 if the committed map differs from a fresh run")
    ap.add_argument("--mesh-root", default=str(MESH_DIR))
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    ap.add_argument("--cam-faces", default=None,
                    help="CAD face export of the cam part (bore and post-hole centres in the cam frame); default the cam's "
                         "current export with --build, the cam of 1 December without")
    ap.add_argument("--allow-still", nargs=2, action="append", default=[], metavar=("PART", "REASON"),
                    help="let this part stand still; the reason is written into the map")
    a = ap.parse_args(argv)
    path = out_path(a.mesh, Path(a.out_dir))
    allow = dict(a.allow_still)
    if a.check and path.exists():   # the reasons the committed map gives
        parts = json.loads(path.read_text(encoding="utf-8"))["parts"]
        allow = {p: q["still_allowed"] for p, q in parts.items() if q.get("still_allowed")} | allow
    fresh = build_map(a.mesh, a.preset, mesh_root=Path(a.mesh_root), cam_faces=Path(a.cam_faces) if a.cam_faces else None,
                      build=a.build, allow_still=allow)
    still = still_parts(fresh)
    if still:
        print(f"ERROR: {a.mesh}: {len(still)} part(s) that must move would stand still on the page"
              + ("" if a.check else f"; {path.name} not written") + ":")
        for line in still:
            print("  " + line)
        if not a.check:
            return 1
    if a.check:
        if not path.exists():
            print(f"STALE: {path} does not exist")
            return 1
        d = diff(json.loads(path.read_text(encoding="utf-8")), fresh)
        if d:
            print(f"STALE: {path} differs from a fresh run ({len(d)} differences):")
            for line in d[:20]:
                print("  " + line)
            return 1
        if still:
            return 1
        print(f"OK: {path} is up to date")
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(_dumps(fresh))
    cov = fresh["coverage"]
    print(f"wrote {path.relative_to(REPO) if path.is_relative_to(REPO) else path}: {cov['n_listed']}/{cov['n_nodes']} "
          f"nodes")
    for p in RIGID_PARTS:
        q = fresh["parts"][p]
        print(f"  {p:15s} nodes {q['n_nodes']:3d}  residual {q['residual_mm']} mm  animated {q['animated']}"
              + ("" if q["animated"] else f"  ({q['reason']})"))
    for p in sorted(set(fresh["parts"]) - set(RIGID_PARTS)):
        print(f"  {p:15s} nodes {fresh['parts'][p]['n_nodes']:3d}  (slider, along its slot)")
    for g in ("limbs", "string", "static", "unassigned"):
        print(f"  {g:15s} nodes {fresh[g]['n_nodes']:3d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
