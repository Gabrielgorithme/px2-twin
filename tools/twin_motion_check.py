"""Twin motion checker (TWIN-SMOOTH): jumps between consecutive samples of the timeline the 3D viewer plays.

What it reads
    The answer of POST /api/twin/timeline that the viewer loads (build, bolt, EA, ``n`` 241, shapes, ring-down on:
    ``px2_twin/web/3d/cycle.js`` TWIN_REQUEST / TWIN_RINGDOWN), either computed in-process through
    ``px2_twin.twin.service`` or read from a saved answer (``--payload file.json``). No physics is computed here.

What it measures, per sample i (step i -> i+1, the last step is the loop back to sample 0)
    - every rigid part of the part map (lever, midarm, carriage, nut, sear, trigger, cams, limb tips): the 8 corners of
      its CAD bounding box moved by pose(i) o cad_pose^-1, exactly as ``animate.js`` deltaMatrix moves the meshes; a
      part with no pose in a sample keeps the last one (the animator's hold);
    - every shape (string halves, cables, limbs): its polyline resampled to 16 points by arc length (so a change of
      point count when the string changes holder is measured as geometry, not as a topology change), held the same way;
    - the bolt: the origin of its pose (the nock end); its presence (sample where it appears / disappears) is listed
      apart, it is not a jump.
    The step of an item is the largest point displacement (mm). Its drawn speed is step / display time, the display
    time being what playback gives that step at 1x: physical time x slow motion (400, shot.js DEFAULT_SLOWMO) inside
    the timed shot, u step / 0.05 per s (playback.js U_PER_S_AT_1X) elsewhere. A step the viewer does not blend
    (cycle.js frameAtV1: ``blend_across`` false, or the loop back) is drawn as a snap: display time 0.

Threshold (stated, TWIN-SMOOTH)
    A jump is a step of more than ``A_MM`` = 0.5 mm (about one pixel on the default whole-crossbow view) that is either
    a snap, or drawn more than ``RATIO`` = 3 times faster than the fastest of the four steps of the same item around it
    (two before, two after). Motion that speeds up smoothly (the string from rest at release) is not a jump, nor a
    bounce whose turning point falls between two samples (the ring-down); one step that moves much more than the
    steps around it is. Jumps are counted apart at stage changes (two segments, or the loop back) and inside a segment.

How to use
    python -m tools.twin_motion_check                       # p2_pick, 250 gr, EA 300 (the viewer's default shot)
    python -m tools.twin_motion_check --dry-fire
    python -m tools.twin_motion_check --no-smooth           # the raw answer (``"smooth": false``), the "before" state
    ``--smooth`` (default on) asks the in-process answer with ``"smooth": true``, as the 3D viewer does (cycle.js
    TWIN_SMOOTH); ``--no-smooth`` checks the answer without TWIN-SMOOTH's display blends. Ignored with ``--payload``.
    python -m tools.twin_motion_check --payload answer.json --out audit_out/twin_motion/x.json
    About 10 lines are printed (jumps by stage boundary, worst ones, bolt presence, marked blend windows); the full
    per-step table (every item, every step: step mm, neighbours, speed ratio, boundary, snap, blend window) goes to
    ``--out`` (default audit_out/twin_motion/<build>_<shot>.json, git-ignored).
    In Python: ``check(payload)`` returns the same dict; ``summary(result)`` the printed lines.

Hand-over check (TWIN-SNAP, ``--handover``, on by default): the primary string from the last draw sample through the
end of the stow (rear stop, carriage forward, latch, stow), per sample and at the midpoint between two samples:
    - drawn: the string the viewer draws there (animate.js: the sample's string_primary_left/right polyline, held from
      the last sample that has one; between two samples playback.js blendPolyline, ported in
      px2_twin.core.cycle_smooth.blend_polyline), centreline as the payload gives it;
    - theory: STR-SEAT's seats (px2_twin.core.string_seat: sliders = carriage plates PlateSliderV3*, nut = NutV2, each
      across its seat width |y| <= edge_y, served cord centreline offset 1.336 mm) on the CAD meshes posed as the
      viewer poses them. A seat's contact is where the served cord (a cylinder along y, radius = offset) pulled forward
      comes to rest on that part: the most forward x it can reach over z within +-2 mm of the drawn z (the bottom of
      the notch or groove; with play, the middle of the z band that reaches it). The string is pulled forward, so the seat with the more rearward contact holds it;
    - checks (stated thresholds): contact jump = the drawn contact point (centre run, y 0) moves more than ``A_MM``
      0.5 mm farther than the theoretical contact between two samples; penetration = the drawn centreline closer than
      the offset to the nut or slider mesh by more than ``PEN_MM`` 0.10 mm (signed distance: gap = distance - offset,
      negative inside; mesh chord error and the offset band 1.25-1.423 are below it); deviation = drawn contact point
      farther than ``DEV_MM`` 0.25 mm from the theoretical contact of the seat that holds the string, or drawn holder
      not that seat.
    About 10 lines printed; the per-sample table goes into the same --out file under ``handover``.

Cocking check (TWIN-COCK, ``--cock``, on by default): the lever tuck, the carriage pins and the iglidur cushions in
their slots, with what the viewer draws (``cock(payload)``):
    - tuck: the stowed pose drawn (first trigger_pull sample: the carriage held at stow_kinematics' end state; and the
      last stow sample) against the CAD's stowed pose (the part map's cad_pose: the mesh is exported stowed): lever,
      midarm and carriage angle within ``TUCK_DEG`` 0.1 deg, carriage rear pin and lever joint within ``TUCK_MM``
      0.1 mm;
    - pins on their slot paths: every sample and the midpoint to the next (pose blended as playback.js does), each
      carriage pin centre (rear, front, closer rod: the carriage cad_pose points moved as the carriage is drawn) and
      each cushion (its bore centre, and its centre on its long axis: the bore plus the along-axis offset of its mesh
      centroid, part map reference_points; moved as the cushion is drawn: its own pose, else the carriage's) against the centreline of the slot it runs in, within ``PATH_MM`` 0.1 mm. Centrelines from the CAD
      (data/cad_snapshots/2026-12-01_asbuilt.json pin_paths, the SolidWorks PinPaths sketch; the body plates are
      unchanged since): rear slot z 6.0 from the rear cap centre x -184.9697 to the front cap -17.7297; front slot
      z 17.0 from x -179.6497 to -15.2097, then the stow arc about (-15.2097, 0) R 17.0 (slot walls R 14.9 / 19.166,
      centre R 17.033); the closer branch = the closer rod's locus with the rear pin on the rear path and the front pin
      on the front path (the branch is cut along it: its end cap centre (-6.3507, 6.6837) lies 1.46 mm ahead of the
      locus end along it, the slider's half travel), while the carriage is upright the closer rod runs in the front slot;
    - cushion axis: the long axis of each cushion as drawn (map cad_pose angle = the measured axis, turned as drawn)
      against the tangent of its slot path at its pin, modulo 180 deg (an oblong turned end for end is aligned), within
      ``AXIS_DEG`` 1.0 deg.
    About 10 lines printed; the per-sample table goes into the same --out file under ``cock``.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
V3D = REPO / "px2_twin" / "web" / "3d"
A_MM = 0.5
RATIO = 3.0
SLOWMO = 400.0  # shot.js DEFAULT_SLOWMO
U_PER_S = 0.05  # playback.js U_PER_S_AT_1X
N_RESAMPLE = 16
STAGES = {"return": "return", "catch": "catch", "draw": "draw", "latch": "latch", "stow": "stow",
          "trigger_pull": "trigger pull", "release": "release", "launch": "launch", "after_shot": "after-shot"}


# ---------------------------------------------------------------------------- geometry of what the viewer draws
def _rot(axis: list[float], deg: float) -> np.ndarray:
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def _place(pose: dict, cad: dict, pts: np.ndarray) -> np.ndarray:
    """animate.js deltaMatrix: x -> pose(R, o) (cad(R, o))^-1 x."""
    Rc, oc = _rot(cad["axis_B"], cad["angle_deg"]), np.asarray(cad["origin_B"], float)
    Rp, op = _rot(pose["axis_B"], pose["angle_deg"]), np.asarray(pose["origin_B"], float)
    local = (pts - oc) @ Rc  # Rc^T (x - oc)
    return local @ Rp.T + op


def _resample(points: list[list[float]], n: int = N_RESAMPLE) -> np.ndarray:
    P = np.asarray(points, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = np.concatenate([[0.0], np.cumsum(seg)])
    if L[-1] <= 0:
        return np.repeat(P[:1], n, axis=0)
    s = np.linspace(0.0, L[-1], n)
    return np.stack([np.interp(s, L, P[:, k]) for k in range(3)], axis=1)


def _probes(partmap: dict, parts_json: dict) -> dict[str, np.ndarray]:
    bbox = {p["node"]: p["bbox_B"] for p in parts_json["parts"]}
    out = {}
    for pid, p in partmap["parts"].items():
        bs = [bbox[n] for n in p["nodes"] if n in bbox]
        if not bs:
            continue
        lo = np.min([b[0] for b in bs], axis=0)
        hi = np.max([b[1] for b in bs], axis=0)
        out[pid] = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    return out


def _mesh_files(mesh: str | None, build: str | None = None) -> tuple[dict, dict]:
    """The mesh set the viewer shows for this build (meshes/index.json "builds", else its "default")."""
    if mesh is None:
        idx = json.loads((V3D / "meshes" / "index.json").read_text(encoding="utf-8"))
        mesh = (idx.get("builds") or {}).get(build or "") or idx["default"]
    pm = json.loads((V3D / "twin" / f"partmap_{mesh}.json").read_text(encoding="utf-8"))
    pj = json.loads((V3D / "meshes" / mesh / "parts.json").read_text(encoding="utf-8"))
    return pm, pj


# ---------------------------------------------------------------------------- the check
def _blended(a: dict, b: dict, viewer: str) -> bool:
    """cycle.js frameAtV1: ``viewer`` "smooth" (TWIN-SMOOTH) blends the drawing between any two consecutive samples;
    "segment" (before TWIN-SMOOTH) only inside one segment. The loop back is never blended (handled by the caller)."""
    if viewer == "smooth":
        return True
    return a["phase"] == b["phase"] and a["segment"] == b["segment"]


def _window(s: dict) -> float | None:
    v = (s.get("scalars") or {}).get("blend_window", {}).get("value")
    return float(v) if isinstance(v, (int, float)) else None


def _time(s: dict) -> float | None:
    if s["phase"] not in ("launch", "after_shot"):
        return None
    t = (s.get("scalars") or {}).get("time_s", {}).get("value")
    return float(t) if isinstance(t, (int, float)) else None


def _boundary(a: dict, b: dict, loop: bool) -> str:
    if loop:
        return f"loop back ({a['phase']}.{a['segment']} -> {b['phase']}.{b['segment']})"
    if (a["phase"], a["segment"]) == (b["phase"], b["segment"]):
        return f"inside {a['phase']}.{a['segment']}"
    return f"{a['phase']}.{a['segment']} -> {b['phase']}.{b['segment']}"


def tracks(payload: dict, mesh: str | None = None) -> tuple[dict[str, list[np.ndarray | None]], dict]:
    """Per item, per sample: the drawn probe points (None where the item is not drawn)."""
    pm, pj = _mesh_files(mesh, (payload.get("twin_request") or {}).get("build"))
    probes = _probes(pm, pj)
    S = payload["samples"]
    n = len(S)
    out: dict[str, list[np.ndarray | None]] = {}
    for pid, pr in probes.items():
        last, arr = None, []
        ride = pm["parts"][pid].get("ride_with")  # TWIN-COCK: animate.js rideWith (no pose of its own: the parent's)
        for s in S:
            pose = (s.get("poses") or {}).get(pid)
            if pose is not None:
                last = _place(pose, pm["parts"][pid]["cad_pose"], pr)
            elif ride and (s.get("poses") or {}).get(ride) is not None:
                last = _place(s["poses"][ride], pm["parts"][ride]["cad_pose"], pr)
            arr.append(last)
        out[pid] = arr
    shape_ids = sorted({k for s in S for k, v in (s.get("shapes") or {}).items() if len(v.get("points_B", [])) >= 2})
    for sid in shape_ids:
        last, arr = None, []
        for s in S:
            sh = (s.get("shapes") or {}).get(sid)
            if sh is not None and len(sh.get("points_B", [])) >= 2:
                last = _resample(sh["points_B"])
            arr.append(last)
        out[sid] = arr
    bolt = []
    for s in S:
        pose = (s.get("poses") or {}).get("bolt")
        hidden = any(m.get("item") == "bolt" for m in (s.get("missing") or []))
        bolt.append(np.asarray([pose["origin_B"]], float) if pose is not None and not hidden else None)
    out["bolt"] = bolt
    assert all(len(v) == n for v in out.values())
    return out, pm


def check(payload: dict, mesh: str | None = None, a_mm: float = A_MM, ratio: float = RATIO,
          viewer: str = "smooth") -> dict[str, Any]:
    S = payload["samples"]
    n = len(S)
    tr, _ = tracks(payload, mesh)
    dur = []
    snap = []
    for i in range(n):
        j = (i + 1) % n
        loop = j == 0
        bl = (not loop) and _blended(S[i], S[j], viewer)
        ta, tb = _time(S[i]), _time(S[j])
        d = (tb - ta) * SLOWMO if (ta is not None and tb is not None and tb > ta) else (S[j]["u"] - S[i]["u"]) / U_PER_S
        dur.append(d if bl else 0.0)
        snap.append(not bl)
    rows: list[dict[str, Any]] = []
    presence: list[dict[str, Any]] = []
    for item, arr in tr.items():
        step = np.full(n, np.nan)
        for i in range(n):
            p, q = arr[i], arr[(i + 1) % n]
            if p is None or q is None:
                if (p is None) != (q is None):
                    presence.append({"item": item, "i": i, "j": (i + 1) % n, "event": "appears" if p is None else "disappears",
                                     "at": f"{S[(i + 1) % n]['phase']}.{S[(i + 1) % n]['segment']}"})
                continue
            step[i] = float(np.max(np.linalg.norm(q - p, axis=1)))
        speed = np.array([step[i] / dur[i] if dur[i] > 0 else (math.inf if step[i] > 0 else 0.0) for i in range(n)])
        for i in range(n):
            if np.isnan(step[i]):
                continue
            nb = [speed[k % n] for k in (i - 2, i - 1, i + 1, i + 2) if not np.isnan(step[k % n])]
            nb_fin = [v for v in nb if np.isfinite(v)]
            around = max(nb_fin) if nb_fin else 0.0
            r = (speed[i] / around) if around > 0 else (math.inf if speed[i] > 0 else 0.0)
            j = (i + 1) % n
            jump = bool(step[i] > a_mm and (snap[i] or r > ratio))
            rows.append({"item": item, "i": i, "j": j, "u": S[i]["u"], "step_mm": round(float(step[i]), 4),
                         "neighbour_steps_mm": [round(float(step[k % n]), 4) for k in (i - 2, i - 1, i + 1, i + 2)
                                                if not np.isnan(step[k % n])],
                         "display_s": round(dur[i], 4), "snap": snap[i],
                         "speed_ratio": (round(float(r), 3) if np.isfinite(r) else "inf"),
                         "boundary": _boundary(S[i], S[j], j == 0),
                         "blend_window": _window(S[i]) is not None or _window(S[j]) is not None,
                         "jump": jump})
    jumps = [r for r in rows if r["jump"]]
    for r in jumps:
        r["at_stage_change"] = not r["boundary"].startswith("inside ")
    by_boundary: dict[str, int] = {}
    for r in jumps:
        by_boundary[r["boundary"]] = by_boundary.get(r["boundary"], 0) + 1
    bolt_idx = [i for i, p in enumerate(tr["bolt"]) if p is not None]
    windows = [{"i": i, "phase": s["phase"], "segment": s["segment"], "weight": _window(s)}
               for i, s in enumerate(S) if _window(s) is not None]
    return {
        "viewer": viewer,
        "threshold": {"a_mm": a_mm, "ratio": ratio, "slowmo": SLOWMO, "u_per_s": U_PER_S,
                      "rule": "jump = step > a_mm and (snap, or drawn > ratio x faster than the fastest of the "
                              "2 + 2 steps around it)"},
        "request": payload.get("twin_request"), "n_samples": n, "n_items": len(tr),
        "jumps": jumps, "jumps_by_boundary": by_boundary, "presence": presence,
        "n_at_stage_change": sum(r["at_stage_change"] for r in jumps),
        "bolt": {"first": (f"{S[bolt_idx[0]]['phase']}.{S[bolt_idx[0]]['segment']} (sample {bolt_idx[0]})"
                           if bolt_idx else None),
                 "last": (f"{S[bolt_idx[-1]]['phase']}.{S[bolt_idx[-1]]['segment']} (sample {bolt_idx[-1]})"
                          if bolt_idx else None),
                 "n_samples": len(bolt_idx),
                 "contiguous": bool(bolt_idx) and bolt_idx == list(range(bolt_idx[0], bolt_idx[-1] + 1)),
                 "last_x_B": (float(tr["bolt"][bolt_idx[-1]][0][0]) if bolt_idx else None)},
        "blend_windows": windows,
        "rows": rows,
    }


# ---------------------------------------------------------------------------- TWIN-SNAP: the string's hand-over
PEN_MM = 0.10
DEV_MM = 0.25
Z_SEARCH_MM = 2.0
SEAT_PARTS = {"sliders": ("carriage", "PlateSlider"), "nut": ("nut", "NutV2")}
# STR-HAND: the twin names the carriage seat after the CAR-W teeth (string_handover.teeth_seat); same part, same seat
SEAT_ALIAS = {"teeth": "sliders"}


def _pose_matrix(p: dict) -> np.ndarray:
    m = np.eye(4)
    m[:3, :3] = _rot(p["axis_B"], p["angle_deg"])
    m[:3, 3] = p["origin_B"]
    return m


def _seat_meshes(pm: dict, mesh: str) -> dict[str, dict[str, Any]]:
    """Per seat: the part's CAD triangles and dense surface points (CAD Load pose, frame B) from the served mesh set."""
    import trimesh

    sc = trimesh.load(REPO / "data" / "meshes" / mesh / "px2.glb", force="scene")
    out = {}
    for name, (pid, prefix) in SEAT_PARTS.items():
        tris, pts = [], []
        for n in pm["parts"][pid]["nodes"]:
            if not n.startswith(prefix) or n not in sc.graph.nodes_geometry:
                continue
            T, g = sc.graph[n]
            m = sc.geometry[g].copy()
            m.apply_transform(T)
            tris.append(np.asarray(m.triangles))
            sp, _ = trimesh.sample.sample_surface_even(m, 150000, radius=0.03, seed=1)
            pts.append(np.vstack([sp, m.vertices]))
        if tris:
            out[name] = {"pid": pid, "tri": np.vstack(tris), "pts": np.vstack(pts),
                         "cad_inv": np.linalg.inv(_pose_matrix(pm["parts"][pid]["cad_pose"]))}
    return out


def _to_cad(M: dict[str, Any], pose: dict, X: np.ndarray) -> np.ndarray:
    """B points with the part at ``pose`` -> the part's CAD Load pose (where its mesh is): (pose o cad^-1)^-1."""
    T = np.linalg.inv(_pose_matrix(pose) @ M["cad_inv"])
    return X @ T[:3, :3].T + T[:3, 3]


def _from_cad(M: dict[str, Any], pose: dict, X: np.ndarray) -> np.ndarray:
    T = _pose_matrix(pose) @ M["cad_inv"]
    return X @ T[:3, :3].T + T[:3, 3]


def _contact(M: dict[str, Any], pose: dict, seat: Any, x0: float, z0: float, off: float) -> tuple[float, float] | None:
    """Where the served cord (cylinder along y, radius off) pulled forward rests on this seat: max over z in
    z0 +- Z_SEARCH_MM of the most rearward x it can reach at that z. Only the part's surface from 2.5 mm behind to 6 mm
    in front of the drawn centre x0 counts: a part behind the cord (the nut's claw swinging up behind it while the nut
    closes) is not a stop."""
    Q = _from_cad(M, pose, M["pts"])
    m = (np.abs(Q[:, 1]) <= seat.edge_y_B) & (np.abs(Q[:, 2] - z0) < Z_SEARCH_MM + off) & (Q[:, 0] > x0 - 2.5) & (Q[:, 0] < x0 + 6.0)
    if not m.any():
        return None
    q = Q[m]
    xz = []
    for z in np.arange(z0 - Z_SEARCH_MM, z0 + Z_SEARCH_MM + 1e-9, 0.05):
        dz = q[:, 2] - z
        k = np.abs(dz) < off
        if not k.any():
            continue
        x = float(np.min(q[k, 0] - np.sqrt(off * off - dz[k] ** 2)))
        if x <= x0 + 6.0:
            xz.append((x, float(z)))
    if not xz:
        return None
    xm = max(x for x, _ in xz)
    zs = [z for x, z in xz if x >= xm - 0.01]  # a notch with play: the middle of the z band that reaches the bottom
    return (xm, 0.5 * (min(zs) + max(zs)))


def _gap(M: dict[str, Any], pose: dict, X: np.ndarray, off: float) -> tuple[float, np.ndarray | None]:
    """Smallest signed gap (distance - off, negative where the centreline is inside the part) of the points X."""
    from importlib import import_module

    sc_mod = import_module("px2_twin.web.3d.checks.string_clearance")
    Y = _to_cad(M, pose, X)
    tri = M["tri"]
    lo, hi = tri.min((0, 1)), tri.max((0, 1))
    near = np.all((Y >= lo - off - 1.0) & (Y <= hi + off + 1.0), axis=1)
    if not near.any():
        return math.inf, None
    Yn, Xn = Y[near], X[near]
    d, inside = sc_mod.distance_inside(tri, Yn, off + 1.0)
    g = np.where(inside, -d, d) - off
    k = int(np.argmin(g))
    return float(g[k]), Xn[k]


def handover(payload: dict, mesh: str | None = None) -> dict[str, Any]:
    """TWIN-SNAP: the drawn primary string against STR-SEAT's seats on the posed CAD, last draw sample -> end of stow."""
    from px2_twin.core.cycle_smooth import blend_polyline
    from px2_twin.core.string_seat import seat

    S = payload["samples"]
    pm, _ = _mesh_files(mesh, (payload.get("twin_request") or {}).get("build"))
    if mesh is None:
        idx = json.loads((V3D / "meshes" / "index.json").read_text(encoding="utf-8"))
        mesh = (idx.get("builds") or {}).get((payload.get("twin_request") or {}).get("build") or "") or idx["default"]
    seats = {n: seat(n) for n in SEAT_PARTS}
    off = seats["nut"].offset_mm
    meshes = _seat_meshes(pm, mesh)
    draw = [i for i, s in enumerate(S) if s["phase"] == "draw"]
    stow = [i for i, s in enumerate(S) if s["phase"] == "stow"]
    i0, i1 = draw[-1], stow[-1]
    halves = ("string_primary_left", "string_primary_right")
    drawn: dict[int, list] = {}
    last = {h: None for h in halves}
    for i in range(0, min(i1 + 2, len(S))):
        for h in halves:
            sh = (S[i].get("shapes") or {}).get(h)
            if sh is not None and len(sh.get("points_B") or []) >= 2:
                last[h] = (i, sh["points_B"])
        drawn[i] = [last[h] for h in halves]
    held_pose: dict[str, dict] = {}
    poses: dict[int, dict] = {}
    for i in range(0, min(i1 + 2, len(S))):
        for k, v in (S[i].get("poses") or {}).items():
            held_pose[k] = v
        poses[i] = dict(held_pose)
    rows = []
    prev = None
    for i in range(i0, i1 + 1):
        s = S[i]
        L = drawn[i][0]
        if L is None:
            continue
        c_d = np.asarray(L[1][0], float)  # the centre run's point on y 0 (where the cord bears on its holder)
        theo = {}
        for name, M in meshes.items():
            pose = poses[i].get(M["pid"])
            theo[name] = _contact(M, pose, seats[name], float(c_d[0]), float(c_d[2]), off) if pose else None
        cand = {k: v for k, v in theo.items() if v is not None}
        holder = min(cand, key=lambda k: cand[k][0]) if cand else None
        th = np.array([cand[holder][0], 0.0, cand[holder][1]]) if holder else None
        seat_drawn = ((s.get("scalars") or {}).get("string_seat") or {}).get("value")
        seat_drawn = SEAT_ALIAS.get(seat_drawn, seat_drawn)
        dev = float(np.linalg.norm(c_d - th)) if th is not None else None
        gaps = {}
        mids = {}
        for name, M in meshes.items():
            pose = poses[i].get(M["pid"])
            g_here, at = math.inf, None
            for hl in drawn[i]:
                if hl is None or pose is None:
                    continue
                X = _densify(np.asarray(hl[1], float), 0.2)
                g, a = _gap(M, pose, X, off)
                if g < g_here:
                    g_here, at = g, a
            gaps[name] = (round(g_here, 4) if np.isfinite(g_here) else None, None if at is None else [round(float(v), 3) for v in at])
            # midpoint to the next sample, as playback draws it (blended only when both samples have the shape)
            j = i + 1
            g_mid = math.inf
            if j <= i1 + 1 and j < len(S):
                pa, pb = poses[i].get(M["pid"]), poses[j].get(M["pid"])
                if pa is not None and pb is not None:
                    from px2_twin.core.cycle_smooth import blend_pose

                    class _P:
                        def __init__(self, d):
                            self.origin_B, self.axis_B, self.angle_deg = d["origin_B"], d["axis_B"], d["angle_deg"]
                    pmid = blend_pose(_P(pa), _P(pb), 0.5)
                    for k, hl in enumerate(drawn[i]):
                        hj = drawn[j][k]
                        if hl is None or hj is None:
                            continue
                        own = hl[0] == i and hj[0] == j
                        P = blend_polyline(hl[1], hj[1], 0.5) if own else hl[1]
                        g, _ = _gap(M, pmid, _densify(np.asarray(P, float), 0.2), off)
                        g_mid = min(g_mid, g)
            mids[name] = round(g_mid, 4) if np.isfinite(g_mid) else None
        step_d = step_t = None
        if prev is not None:
            step_d = float(np.linalg.norm(c_d - prev[0]))
            step_t = float(np.linalg.norm(th - prev[1])) if (th is not None and prev[1] is not None) else None
        jump = bool(step_d is not None and step_t is not None and step_d - step_t > A_MM)
        pen = [n for n in gaps if (gaps[n][0] is not None and gaps[n][0] < -PEN_MM)
               or (mids[n] is not None and mids[n] < -PEN_MM)]
        # both seats at the same x (within 0.05 mm) both hold it: either is the right seat
        tie = holder is not None and seat_drawn in cand and cand[seat_drawn][0] - cand[holder][0] <= 0.05
        bad_dev = dev is None or dev > DEV_MM or not (seat_drawn == holder or tie)
        rows.append({"i": i, "u": s["u"], "at": f"{s['phase']}.{s['segment']}", "held_shape": L[0] != i,
                     "drawn_contact_B": [round(float(v), 3) for v in c_d], "drawn_seat": seat_drawn,
                     "sim_holder": s.get("string_holder"),
                     "theory": {k: (None if v is None else [round(v[0], 3), round(v[1], 3)]) for k, v in theo.items()},
                     "theory_holder": holder, "deviation_mm": None if dev is None else round(dev, 4),
                     "step_drawn_mm": None if step_d is None else round(step_d, 4),
                     "step_theory_mm": None if step_t is None else round(step_t, 4),
                     "gap_mm": {k: v[0] for k, v in gaps.items()}, "gap_at_B": {k: v[1] for k, v in gaps.items()},
                     "gap_mid_mm": mids, "jump": jump, "penetration": pen, "deviation_fail": bad_dev,
                     "pass": not (jump or pen or bad_dev)})
        prev = (c_d, th)

    def worst(key, f):
        R = [r for r in rows if f(r) is not None]
        return min(R, key=f) if R else None

    return {"window": f"{S[i0]['phase']}.{S[i0]['segment']} (sample {i0}) -> {S[i1]['phase']}.{S[i1]['segment']} "
                      f"(sample {i1})", "mesh": mesh, "offset_mm": off,
            "threshold": {"jump_mm": A_MM, "penetration_mm": PEN_MM, "deviation_mm": DEV_MM, "z_search_mm": Z_SEARCH_MM},
            "n": len(rows), "n_fail": sum(not r["pass"] for r in rows),
            "n_jump": sum(r["jump"] for r in rows), "n_pen": sum(bool(r["penetration"]) for r in rows),
            "n_dev": sum(r["deviation_fail"] for r in rows), "n_held": sum(r["held_shape"] for r in rows),
            "worst_jump": worst("j", lambda r: None if r["step_theory_mm"] is None else -(r["step_drawn_mm"] - r["step_theory_mm"])),
            "worst_gap": worst("g", lambda r: min([v for v in list(r["gap_mm"].values()) + list(r["gap_mid_mm"].values())
                                                   if v is not None] or [math.inf])),
            "worst_dev": worst("d", lambda r: None if r["deviation_mm"] is None else -r["deviation_mm"]),
            "handover": [(r["i"], r["at"]) for a, r in zip(rows, rows[1:]) if a["theory_holder"] != r["theory_holder"]],
            "handover_drawn": [(r["i"], r["at"]) for a, r in zip(rows, rows[1:]) if a["drawn_seat"] != r["drawn_seat"]],
            "rows": rows}


def handover_summary(h: dict[str, Any]) -> list[str]:
    th = h["threshold"]
    L = [f"hand-over check {h['window']} on {h['mesh']}: {h['n']} samples; fail {h['n_fail']} "
         f"(contact jump > {th['jump_mm']} mm over theory: {h['n_jump']}; penetration > {th['penetration_mm']} mm: "
         f"{h['n_pen']}; deviation > {th['deviation_mm']} mm or wrong seat: {h['n_dev']}); string held (no shape): "
         f"{h['n_held']}"]
    w = h["worst_jump"]
    if w:
        L.append(f"  worst contact step: sample {w['i']} {w['at']}: drawn {w['step_drawn_mm']:.3f} mm vs theory "
                 f"{w['step_theory_mm']:.3f} mm")
    w = h["worst_gap"]
    if w:
        k = min((n for n in w["gap_mm"] if w["gap_mm"][n] is not None), key=lambda n: w["gap_mm"][n], default=None)
        km = min((n for n in w["gap_mid_mm"] if w["gap_mid_mm"][n] is not None), key=lambda n: w["gap_mid_mm"][n],
                 default=None)
        L.append(f"  smallest gap to a seat mesh: sample {w['i']} {w['at']}: {k} {w['gap_mm'].get(k)} mm at "
                 f"{w['gap_at_B'].get(k)} (midpoint to next: {km} {w['gap_mid_mm'].get(km)} mm)")
    w = h["worst_dev"]
    if w:
        L.append(f"  worst deviation: sample {w['i']} {w['at']}: {w['deviation_mm']:.3f} mm (drawn {w['drawn_seat']} at "
                 f"{w['drawn_contact_B']}, theory {w['theory_holder']} {w['theory'].get(w['theory_holder'])})")
    L.append(f"  hand-over sliders -> nut: theory at {h['handover'] or '-'}; drawn at {h['handover_drawn'] or '-'}")
    return L


# ---------------------------------------------------------------------------- TWIN-COCK: tuck, pins, cushions
TUCK_DEG = 0.1
TUCK_MM = 0.1
PATH_MM = 0.1
AXIS_DEG = 1.0
SLOT = {"rear_z": 6.0, "rear_x": (-184.9697, -17.7297), "front_z": 17.0, "front_x": (-179.6497, -15.2097),
        "arc_c": (-15.2097, 0.0), "arc_r": 17.0, "arc_deg": 104.0001,
        "source": "data/cad_snapshots/2026-12-01_asbuilt.json pin_paths (SolidWorks PinPaths sketch) and "
                  "2026-12-01_asbuilt_2.json slots_all_plates (cap centres)"}
PIN_C = {"rear": (0.0, 0.0), "front": (20.0, 11.0), "closer": (5.32, 11.0)}  # carriage frame C (preset dx, zF - zR, closer_rod_C)
CUSHION_PIN = {"cushion_rear": "rear", "cushion_front": "front", "cushion_closer": "closer"}


def _closer_locus(n: int = 4000) -> np.ndarray:
    """Closer rod (x, z) with the rear pin on the rear path and the front pin on the stow arc, forward order."""
    (cx, cz), R = SLOT["arc_c"], SLOT["arc_r"]
    fx0, fz0 = PIN_C["front"]
    pitch = math.hypot(fx0, fz0)
    out = []
    for i in range(n + 1):
        ph = math.radians(SLOT["arc_deg"] * i / n)
        fx, fz = cx + R * math.sin(ph), cz + R * math.cos(ph)
        h = fz - SLOT["rear_z"]
        rx = fx - math.sqrt(pitch * pitch - h * h)
        th = math.atan2(h, fx - rx) - math.atan2(fz0, fx0)
        c, s = math.cos(th), math.sin(th)
        q = PIN_C["closer"]
        out.append((rx + q[0] * c - q[1] * s, SLOT["rear_z"] + q[0] * s + q[1] * c))
    return np.asarray(out)


def _seg_nearest(P: np.ndarray, p: np.ndarray) -> tuple[float, float]:
    """(distance, tangent angle deg) of point p to polyline P (forward order)."""
    A, B = P[:-1], P[1:]
    U = B - A
    L2 = np.maximum((U ** 2).sum(axis=1), 1e-18)
    t = np.clip(((p - A) * U).sum(axis=1) / L2, 0.0, 1.0)
    Q = A + U * t[:, None]
    d = np.hypot(*(Q - p).T)
    k = int(np.argmin(d))
    return float(d[k]), math.degrees(math.atan2(U[k, 1], U[k, 0]))


def slot_paths() -> dict[str, list[np.ndarray]]:
    """Centrelines per pin (polylines, frame B XZ, forward order)."""
    (cx, cz), R = SLOT["arc_c"], SLOT["arc_r"]
    arc = np.array([(cx + R * math.sin(math.radians(a)), cz + R * math.cos(math.radians(a)))
                    for a in np.linspace(0.0, SLOT["arc_deg"], 2001)])
    front_line = np.array([(SLOT["front_x"][0], SLOT["front_z"]), (SLOT["front_x"][1], SLOT["front_z"])])
    rear_line = np.array([(SLOT["rear_x"][0], SLOT["rear_z"]), (SLOT["rear_x"][1], SLOT["rear_z"])])
    loc = _closer_locus()
    closer_line = np.array([(SLOT["front_x"][0], SLOT["front_z"]), (float(loc[0, 0]), SLOT["front_z"])])
    return {"rear": [rear_line], "front": [front_line, arc], "closer": [closer_line, loc]}


def on_path(paths: list[np.ndarray], p) -> tuple[float, float]:
    p = np.asarray(p, float)
    return min((_seg_nearest(P, p) for P in paths), key=lambda r: r[0])


def _ang180(a: float) -> float:
    return abs((a + 90.0) % 180.0 - 90.0)


def _blend_pose(a: dict, b: dict, w: float) -> dict:
    return {"origin_B": [x + (y - x) * w for x, y in zip(a["origin_B"], b["origin_B"])], "axis_B": a["axis_B"],
            "angle_deg": a["angle_deg"] + (b["angle_deg"] - a["angle_deg"]) * w}


def cock(payload: dict, mesh: str | None = None) -> dict[str, Any]:
    pm, pj = _mesh_files(mesh, (payload.get("twin_request") or {}).get("build"))
    S = payload["samples"]
    n = len(S)
    P = pm["parts"]
    car_cad = P["carriage"]["cad_pose"]
    th = math.radians(car_cad["angle_deg"])
    o = car_cad["origin_B"]

    def c2b(q):
        return [o[0] + q[0] * math.cos(th) - q[1] * math.sin(th), 0.0, o[2] + q[0] * math.sin(th) + q[1] * math.cos(th)]

    pins_cad = {k: np.array([c2b(q)]) for k, q in PIN_C.items()}
    bbox = {p["node"]: p["bbox_B"] for p in pj["parts"]}
    cush = {pid: P[pid] for pid in CUSHION_PIN if pid in P}
    centroid = {r["feature"]: r["centroid_B"] for p in cush.values() for r in p.get("reference_points", [])
                if r.get("centroid_B")}  # the mesh centroid (tools/twin_cushions.py), else the bbox centre
    paths = slot_paths()

    # held poses per sample (animate.js hold), then the drawn pose of a cushion (own, else ride_with carriage)
    def held(pid):
        last, arr = None, []
        for s in S:
            last = (s.get("poses") or {}).get(pid) or last
            arr.append(last)
        return arr

    car = held("carriage")
    own = {pid: [(s.get("poses") or {}).get(pid) for s in S] for pid in cush}

    def drawn(i: int, w: float):
        """(carriage pose, {cushion: (pose, cad)}) drawn at sample i blended w toward i + 1 (no loop back)."""
        j = min(i + 1, n - 1)
        cp = _blend_pose(car[i], car[j], w) if w and car[i] and car[j] else car[i]
        out = {}
        for pid, part in cush.items():
            a, b = own[pid][i], own[pid][j]
            if a is not None:
                out[pid] = (_blend_pose(a, b, w) if w and b is not None else a, part["cad_pose"])
            elif cp is not None:
                out[pid] = (cp, car_cad)
        return cp, out

    rows, worst_pin, worst_ax = [], {}, {}
    for i in range(n):
        for w in ((0.0, 0.5) if i < n - 1 else (0.0,)):
            cp, cu = drawn(i, w)
            if cp is None:
                continue
            r = {"i": i, "w": w, "at": f"{S[i]['phase']}.{S[i]['segment']}", "pins": {}, "cushions": {}}
            for k, X in pins_cad.items():
                q = _place(cp, car_cad, X)[0]
                d, _ = on_path(paths[k], (q[0], q[2]))
                r["pins"][k] = round(d, 4)
                key = f"pin {k}"
                if key not in worst_pin or d > worst_pin[key][0]:
                    worst_pin[key] = (d, i, w, r["at"])
            for pid, (pose, cad) in cu.items():
                k = CUSHION_PIN[pid]
                bore = _place(pose, cad, np.array([c2b(PIN_C[k])]) if cad is car_cad else np.array([cad["origin_B"]]))[0]
                d_b, tan = on_path(paths[k], (bore[0], bore[2]))
                axis_cad = cush[pid]["cad_pose"]["angle_deg"]  # the measured long axis in the mesh
                ax = axis_cad + (pose["angle_deg"] - cad["angle_deg"])
                dev = _ang180(ax - tan)
                d_c = 0.0
                cc = cush[pid]["cad_pose"]
                ca, sa = math.cos(math.radians(cc["angle_deg"])), math.sin(math.radians(cc["angle_deg"]))
                for nd in cush[pid]["nodes"]:
                    g = centroid.get(nd) or [(b0 + b1) / 2 for b0, b1 in zip(*bbox[nd])]
                    # the oblong's centre on its long axis: the centroid's along-axis offset from the bore, in the CAD
                    # (across the axis the trimmed closer oblong is not symmetric: shape, not placement)
                    u = (g[0] - cc["origin_B"][0]) * ca + (g[2] - cc["origin_B"][2]) * sa
                    c = np.array([[cc["origin_B"][0] + u * ca, g[1], cc["origin_B"][2] + u * sa]])
                    q = _place(pose, cad, c)[0]
                    d_c = max(d_c, on_path(paths[k], (q[0], q[2]))[0])
                r["cushions"][pid] = {"bore_mm": round(d_b, 4), "centre_mm": round(d_c, 4), "axis_deg": round(ax, 3),
                                      "tangent_deg": round(tan, 3), "off_deg": round(dev, 3)}
                for key, v in ((f"{pid} bore", d_b), (f"{pid} centre", d_c)):
                    if key not in worst_pin or v > worst_pin[key][0]:
                        worst_pin[key] = (v, i, w, r["at"])
                if pid not in worst_ax or dev > worst_ax[pid][0]:
                    worst_ax[pid] = (dev, i, w, r["at"], round(ax, 3), round(tan, 3))
            rows.append(r)

    # tuck: the stowed pose drawn vs the CAD's
    def first(pred):
        return next((k for k, s in enumerate(S) if pred(s)), None)

    i_held = first(lambda s: s["phase"] == "trigger_pull")
    i_last = max((k for k, s in enumerate(S) if s["phase"] == "stow"), default=None)
    tuck = {}
    for name, i in (("held stowed pose (first trigger_pull sample)", i_held), ("last stow sample", i_last)):
        if i is None:
            continue
        s = S[i]
        d = {"i": i, "coord": s.get("coord_value")}
        for part in ("lever", "midarm", "carriage"):
            pp, cc = s["poses"].get(part), P[part]["cad_pose"]
            if pp is None:
                continue
            d[f"{part}_deg"] = round(pp["angle_deg"], 4)
            d[f"{part}_cad_deg"] = cc["angle_deg"]
            d[f"{part}_off_deg"] = round(pp["angle_deg"] - cc["angle_deg"], 4)
            d[f"{part}_origin_off_mm"] = round(math.dist((pp["origin_B"][0], pp["origin_B"][2]),
                                                         (cc["origin_B"][0], cc["origin_B"][2])), 4)
        d["pass"] = bool(all(abs(d.get(f"{p}_off_deg", 0.0)) <= TUCK_DEG for p in ("lever", "midarm", "carriage"))
                         and all(d.get(f"{p}_origin_off_mm", 0.0) <= TUCK_MM for p in ("midarm", "carriage")))
        tuck[name] = d
    tuck_ok = bool(tuck) and tuck.get("held stowed pose (first trigger_pull sample)", {}).get("pass", False)
    pins_ok = all(v[0] <= PATH_MM for v in worst_pin.values())
    axis_ok = bool(worst_ax) and all(v[0] <= AXIS_DEG for v in worst_ax.values())
    return {"mesh": pm["mesh"]["id"], "n": n,
            "threshold": {"tuck_deg": TUCK_DEG, "tuck_mm": TUCK_MM, "path_mm": PATH_MM, "axis_deg": AXIS_DEG},
            "slots": SLOT, "tuck": tuck, "tuck_pass": tuck_ok,
            "worst_on_path": {k: {"mm": round(v[0], 4), "i": v[1], "w": v[2], "at": v[3]} for k, v in worst_pin.items()},
            "pins_pass": pins_ok,
            "worst_axis": {k: {"deg": round(v[0], 3), "i": v[1], "w": v[2], "at": v[3], "axis_deg": v[4],
                               "tangent_deg": v[5]} for k, v in worst_ax.items()},
            "axis_pass": axis_ok, "cushions_in_map": sorted(cush), "n_fail": int(not tuck_ok) + int(not pins_ok)
            + int(not axis_ok), "rows": rows}


def cock_summary(c: dict[str, Any]) -> list[str]:
    th = c["threshold"]
    L = [f"cocking check on {c['mesh']}: tuck {'PASS' if c['tuck_pass'] else 'FAIL'}, pins/cushions on slot paths "
         f"{'PASS' if c['pins_pass'] else 'FAIL'}, cushion axis {'PASS' if c['axis_pass'] else 'FAIL'} "
         f"(thresholds {th['tuck_deg']} deg / {th['tuck_mm']} mm, {th['path_mm']} mm, {th['axis_deg']} deg)"]
    for name, d in c["tuck"].items():
        L.append(f"  {name} (sample {d['i']}): lever {d.get('lever_deg')} vs CAD {d.get('lever_cad_deg')} deg "
                 f"({d.get('lever_off_deg'):+.3f}); carriage tilt off {d.get('carriage_off_deg'):+.3f} deg, rear pin off "
                 f"{d.get('carriage_origin_off_mm'):.3f} mm; midarm joint off {d.get('midarm_origin_off_mm'):.3f} mm")
    W = c["worst_on_path"]
    L.append("  worst off slot centreline: " + ", ".join(f"{k} {v['mm']:.3f} mm ({v['at']} #{v['i']})"
                                                         for k, v in sorted(W.items())[:3]))
    if len(W) > 3:
        L.append("    " + ", ".join(f"{k} {v['mm']:.3f}" for k, v in sorted(W.items())[3:]))
    L.append("  worst cushion axis vs slot tangent: " + ", ".join(
        f"{k} {v['deg']:.2f} deg ({v['at']} #{v['i']})" for k, v in sorted(c["worst_axis"].items())))
    return L


# ---------------------------------------------------------------------------- TWIN-MEAS: the 2D carriage close-up
# Thresholds stated before the drawing was checked:
#   PANEL_PATH_MM: every point of the CAD pin paths (slot_paths above, 0.05 mm steps) to the slot centreline the panel
#     draws for that pin. The stow curve is drawn on its walls' mid radius R 17.033 (walls R 14.9 / 19.166), the pin
#     path is R 17.0 (TWIN-COCK: 0.033 mm), so the bound is that plus margin; 0.05 mm is 0.3 px at the close-up's scale
#     (about 6 px/mm).
#   PANEL_PIN_MM: every pin centre the panel draws (mech.js carriagePins: the carriage pose turned by its tilt) to the
#     drawn centreline of its slot, at every sample and the midpoint to the next: TWIN-COCK's PATH_MM (0.1 mm).
PANEL_PATH_MM = 0.05
PANEL_PIN_MM = PATH_MM
PANEL_SLOTS = {"rear": ("rear",), "front": ("front", "stow_curve"), "closer": ("front", "closer_branch")}


def panel_pins(pose: dict, carriage: dict) -> dict[str, tuple[float, float]]:
    """The pins as web/3d/ws/mech.js carriagePins places them (frame B x, z): rear = pose origin, front and closer rod
    = the carriage frame points turned by the pose angle (from +X toward +Z) about it."""
    xr, zr = pose["origin_B"][0], pose["origin_B"][2]
    t = math.radians(pose.get("angle_deg") or 0.0)
    c, s = math.cos(t), math.sin(t)

    def to_b(p, q):
        return (xr + p * c - q * s, zr + p * s + q * c)

    out = {"rear": (xr, zr), "front": to_b(carriage["dx"], carriage["zF"] - carriage["zR"])}
    if carriage.get("has_closer_rod") and carriage.get("closer_rod_C"):
        out["closer"] = to_b(*carriage["closer_rod_C"])
    return out


def panel_slots(payload: dict, geometry: dict) -> dict[str, Any]:
    """TWIN-MEAS: the carriage close-up's slots (mechanism geometry slot_paths) vs the CAD pin paths, and the pins it
    draws vs those slots over every sample (and the midpoint to the next, poses blended as playback does)."""
    cuts = {sl["id"]: np.asarray(sl["centreline_B_xz"], float) for sl in geometry["slot_paths"]["slots"]}
    ref = slot_paths()
    dev = {}
    for pin, paths in ref.items():
        drawn = [cuts[k] for k in PANEL_SLOTS[pin]]
        worst = (0.0, None)
        for P in paths:
            for q in _densify(P, 0.05):
                d = on_path(drawn, q)[0]
                if d > worst[0]:
                    worst = (d, [round(float(q[0]), 3), round(float(q[1]), 3)])
        dev[pin] = {"mm": round(worst[0], 4), "at_B_xz": worst[1]}
    S = payload["samples"]
    car = [(s.get("poses") or {}).get("carriage") for s in S]
    cg = geometry["carriage"]
    worst_pin: dict[str, dict[str, Any]] = {}
    n_checked = 0
    for i in range(len(S)):
        for w in ((0.0, 0.5) if i < len(S) - 1 else (0.0,)):
            a, b = car[i], car[min(i + 1, len(S) - 1)]
            if a is None:
                continue
            pose = _blend_pose(a, b, w) if w and b is not None else a
            n_checked += 1
            for pin, q in panel_pins(pose, cg).items():
                d = on_path([cuts[k] for k in PANEL_SLOTS[pin]], q)[0]
                if pin not in worst_pin or d > worst_pin[pin]["mm"]:
                    worst_pin[pin] = {"mm": round(d, 4), "i": i, "w": w, "at": f"{S[i]['phase']}.{S[i]['segment']}",
                                      "pin_B_xz": [round(q[0], 3), round(q[1], 3)]}
    path_ok = all(v["mm"] <= PANEL_PATH_MM for v in dev.values())
    pins_ok = bool(worst_pin) and all(v["mm"] <= PANEL_PIN_MM for v in worst_pin.values())
    return {"threshold": {"path_mm": PANEL_PATH_MM, "pin_mm": PANEL_PIN_MM}, "centreline_vs_cad": dev,
            "path_pass": path_ok, "pins_on_drawn_slots": worst_pin, "pins_pass": pins_ok,
            "n_poses_checked": n_checked, "slots_drawn": {k: len(v) for k, v in cuts.items()}}


def panel_slots_summary(r: dict[str, Any]) -> list[str]:
    th = r["threshold"]
    return [f"carriage close-up slots: centrelines vs CAD pin paths {'PASS' if r['path_pass'] else 'FAIL'} "
            f"(threshold {th['path_mm']} mm), pins on the drawn slots {'PASS' if r['pins_pass'] else 'FAIL'} "
            f"(threshold {th['pin_mm']} mm, {r['n_poses_checked']} poses)",
            "  centreline vs CAD path, max: " + ", ".join(f"{k} {v['mm']:.4f} mm" for k, v in r["centreline_vs_cad"].items()),
            "  pin vs drawn centreline, max: " + ", ".join(
                f"{k} {v['mm']:.4f} mm ({v['at']} #{v['i']})" for k, v in r["pins_on_drawn_slots"].items())]


def _densify(P: np.ndarray, step: float) -> np.ndarray:
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        k = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        out.extend(a + (b - a) * (m / k) for m in range(1, k + 1))
    return np.asarray(out)


def summary(res: dict[str, Any]) -> list[str]:
    th = res["threshold"]
    req = res.get("request") or {}
    J = res["jumps"]
    L = [f"twin motion check: {req.get('build')} {'dry fire' if req.get('dry_fire') else str(req.get('bolt_gr')) + ' gr'}"
         f" EA {req.get('ea_kN')} kN, {res['n_samples']} samples x {res['n_items']} items; jump = step > "
         f"{th['a_mm']} mm and (snap or > {th['ratio']:g}x the speed of the 2+2 steps around it)",
         f"jumps at stage changes: {sum(r['at_stage_change'] for r in J)}; inside a segment: "
         f"{sum(not r['at_stage_change'] for r in J)} (items x steps)"]
    for b, k in sorted(res["jumps_by_boundary"].items(), key=lambda x: -x[1])[:4]:
        worst = max((r for r in J if r["boundary"] == b), key=lambda r: r["step_mm"])
        L.append(f"  {b}: {k} items, worst {worst['item']} {worst['step_mm']:.2f} mm (sample {worst['i']}, "
                 f"{'snap' if worst['snap'] else 'x' + str(worst['speed_ratio'])})")
    if len(res["jumps_by_boundary"]) > 4:
        L.append(f"  ... {len(res['jumps_by_boundary']) - 4} more boundaries in the table")
    bo = res["bolt"]
    L.append(f"bolt drawn: {bo['n_samples']} samples, from {bo['first']} to {bo['last']}"
             f"{', contiguous' if bo['contiguous'] else ', NOT contiguous'}"
             + (f", last at x {bo['last_x_B']:.0f} mm" if bo["last_x_B"] is not None else ""))
    W = res["blend_windows"]
    segs = sorted({w["segment"] for w in W})
    L.append(f"marked blend windows: {len(W)} samples" + (f" ({', '.join(segs)})" if W else ""))
    return L


def _payload(args: argparse.Namespace) -> dict:
    if args.payload:
        return json.loads(Path(args.payload).read_text(encoding="utf-8"))
    from px2_twin.twin.service import TwinService

    sv = TwinService()
    sv.warm(args.build)
    body = sv.timeline(args.build, bolt_gr=None if args.dry_fire else args.bolt_gr, dry_fire=args.dry_fire,
                       ea_kN=args.ea_kN, n=241, include_shapes=True, ringdown=True,
                       smooth=args.smooth)
    return json.loads(body)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--payload", help="a saved /api/twin/timeline answer (JSON)")
    ap.add_argument("--build", default="p2_pick")
    ap.add_argument("--bolt-gr", type=float, default=250.0)
    ap.add_argument("--ea-kN", type=float, default=300.0)
    ap.add_argument("--dry-fire", action="store_true")
    ap.add_argument("--smooth", action=argparse.BooleanOptionalAction, default=True,
                    help="ask the answer with smooth: true, as the viewer does (default on; --no-smooth = raw answer)")
    ap.add_argument("--mesh", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--save-payload", default=None, help="also write the answer checked to this file")
    ap.add_argument("--handover", action=argparse.BooleanOptionalAction, default=True,
                    help="TWIN-SNAP: also check the string's hand-over against the seats on the CAD meshes (default on)")
    ap.add_argument("--cock", action=argparse.BooleanOptionalAction, default=True,
                    help="TWIN-COCK: also check the lever tuck, the pins and cushions on their slot paths (default on)")
    ap.add_argument("--slots2d", action="store_true",
                    help="TWIN-MEAS: also check the carriage close-up's slots and pins (needs the build's mechanism "
                         "geometry; off by default)")
    args = ap.parse_args(argv)
    p = _payload(args)
    if args.save_payload:
        Path(args.save_payload).write_text(json.dumps(p), encoding="utf-8", newline="\n")
    res = check(p, args.mesh)
    if args.handover:
        res["handover"] = handover(p, args.mesh)
    if args.cock:
        res["cock"] = cock(p, args.mesh)
    if args.slots2d:
        from px2_twin.twin.service import TwinService

        sv = TwinService()
        sv.warm(args.build)
        res["slots2d"] = panel_slots(p, sv.mechanism_geometry(args.build))
    req = p.get("twin_request") or {}
    shot = "dry_fire" if req.get("dry_fire") else f"{req.get('bolt_gr', 'x')}gr"
    out = Path(args.out) if args.out else REPO / "audit_out" / "twin_motion" / f"{req.get('build', 'payload')}_{shot}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    for line in summary(res):
        print(line)
    if args.handover:
        for line in handover_summary(res["handover"]):
            print(line)
    if args.cock:
        for line in cock_summary(res["cock"]):
            print(line)
    if args.slots2d:
        for line in panel_slots_summary(res["slots2d"]):
            print(line)
    print(f"full table: {out}")
    return 0 if not res["n_at_stage_change"] and not (args.handover and res["handover"]["n_fail"]) \
        and not (args.cock and res["cock"]["n_fail"])         and not (args.slots2d and not (res["slots2d"]["path_pass"] and res["slots2d"]["pins_pass"])) else 1


if __name__ == "__main__":
    raise SystemExit(main())
