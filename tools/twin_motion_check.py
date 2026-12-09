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
        for s in S:
            pose = (s.get("poses") or {}).get(pid)
            if pose is not None:
                last = _place(pose, pm["parts"][pid]["cad_pose"], pr)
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
    args = ap.parse_args(argv)
    p = _payload(args)
    if args.save_payload:
        Path(args.save_payload).write_text(json.dumps(p), encoding="utf-8", newline="\n")
    res = check(p, args.mesh)
    if args.handover:
        res["handover"] = handover(p, args.mesh)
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
    print(f"full table: {out}")
    return 0 if not res["n_at_stage_change"] and not (args.handover and res["handover"]["n_fail"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
