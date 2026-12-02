"""LeftCam string tracks as the part has them (CAD-11 sketch read), for draw_force (cam frame, mm, deg).

Source: data/cad_snapshots/2026-12-01_cam_grooves_hooks.json (CAD-11, merged; CAD geometry, nothing measured).

Primary (keys cam.primary_track.pitch_curve_for_twin.segments_from_fixed_point), from the fixed point:
    R33 270 -> 180 deg, flat 6.879 (+y), R6 180 -> 132.079 deg, tangent straight 23.046, R8 hub 132.079 -> -21.794 deg,
    groove end (-0.6867, 18.3618). 108.264 mm. The twin (frozen snapshot, HANDOFF 3.1) runs R6 on to 61.9 deg
    instead, 71.083 mm: the two are the same curve up to 63.733 mm (R6 at 132.079 deg).
Cable (keys cam.cable_track.path_from_open_end, .R5_corner), from the twin's fixed point:
    R8 corner -155.882 -> -33.318 deg, R28 -33.318 -> 56.528 deg, then the internally tangent R5 corner
    56.528 -> 148.798 deg (R5_corner.a_to_deg: the last angle at which a seated cord bears at full depth; the sweep
    runs on to 166.119 deg over the Fillet4 end round, where a cord is not seated). 69.073 mm to the last seated cord.
    The twin runs R8 204.1 -> 326.7 and R28 to 56.5 deg (rounded) and has no R5.

The cam geometry is frozen and stays the CAD's. Neither the frozen snapshot nor draw_force is edited:
`cad_track()` swaps draw_force's cam polyline builder for the solves inside the block, in this process only, the
way mesh_track.primary_track("mesh") does. draw_force's memo is off while it is swapped (_module_pristine).

The straight is built exactly straight by default (flat_radius None). A string never leaves from the inside of a
straight: its tangent point jumps from the R6 end to the hub start when the string's line crosses the straight's
line, and the length (span + wrap) and the lever arm stay continuous through the jump. flat_radius gives the
straight a large radius instead (as mesh_track does) to show the result does not depend on that choice.
"""

from __future__ import annotations

import json
import math
from contextlib import contextmanager
from pathlib import Path

import numpy as np

import px2_twin.sims.draw_force.sim as _DF

ROOT = Path(__file__).resolve().parents[3]
SNAPSHOT = ROOT / "data" / "cad_snapshots" / "2026-12-01_cam_grooves_hooks.json"
SNAPSHOT_REL = "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json"
_TWIN_BUILDER = _DF._build_cam_polylines


def load_grooves(path: Path = SNAPSHOT) -> dict:
    """The CAD-11 values this module uses, with the snapshot keys they come from."""
    snap = json.loads(Path(path).read_text(encoding="utf-8"))
    pt = snap["cam"]["primary_track"]["pitch_curve_for_twin"]
    ct = snap["cam"]["cable_track"]
    path_c = ct["path_from_open_end"]
    r8 = next(s for s in path_c if s["kind"] == "arc" and s["R"] == 8.0)
    r28 = next(s for s in path_c if s["kind"] == "arc" and s["R"] == 28.0)
    r5 = ct["R5_corner"]
    hooks = snap["hooks"]
    return dict(
        snapshot=SNAPSHOT_REL,
        primary=dict(fixed_point=pt["fixed_point"], segments=pt["segments_from_fixed_point"],
                     end_point=pt["end_point"], length_to_groove_end=pt["length_fixed_point_to_groove_end_mm"],
                     length_until_R6_ends=pt["length_cad_until_R6_ends_mm"],
                     key="cam.primary_track.pitch_curve_for_twin.segments_from_fixed_point"),
        cable=dict(
            segments=[  # from the twin's fixed point (R8 start) towards the open end
                dict(kind="arc", name="R8", center=r8["centre"], radius=r8["R"], a0_deg=r8["a_end_deg"],
                     a1_deg=r8["a_start_deg"], len_mm=r8["len_mm"]),
                dict(kind="arc", name="R28", center=r28["centre"], radius=r28["R"], a0_deg=r28["a_end_deg"],
                     a1_deg=r28["a_start_deg"], len_mm=r28["len_mm"]),
                dict(kind="arc", name="R5", center=r5["centre"], radius=r5["R"], a0_deg=ct["R28_end_deg"],
                     a1_deg=r5["a_to_deg"], len_mm=r5["len_mm"]),
            ],
            R28_end_deg=ct["R28_end_deg"], R5_seated_end_deg=r5["a_to_deg"], R5_sweep_end_deg=r5["sweep_end_deg"],
            length_to_last_seated=ct["length_fixed_point_to_last_seated_cord_mm"],
            key="cam.cable_track.path_from_open_end (R8, R28), cam.cable_track.R5_corner (a_to_deg, len_mm)"),
        hooks=dict(
            seats_C=dict(notch_bottom=hooks["seat_points"]["channel_bottom_C"],
                         no_sliding=hooks["seat_points"]["no_sliding_seat_CAD09_C"],
                         handoff=hooks["seat_points"]["handoff_C"]),
            seat_choice=hooks["seat_choice"],
            edge_break=hooks["edge_break"]["value"],
            kink=hooks["kink_construction"]["hook"],
            nut_kink=hooks["kink_construction"]["nut_same_rule"],
            key="hooks.seat_points, hooks.seat_choice, hooks.edge_break, hooks.kink_construction"),
    )


def _arc(c, r: float, a0: float, a1: float, step: float) -> np.ndarray:
    return _DF._arc((float(c[0]), float(c[1])), float(r), float(a0), float(a1), step)


def _line(p0, p1, step: float, flat_radius: float | None = None) -> np.ndarray:
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ln = float(np.hypot(*(p1 - p0)))
    n = max(2, int(ln / step))
    if flat_radius is None:
        return np.c_[np.linspace(p0[0], p1[0], n), np.linspace(p0[1], p1[1], n)]
    # a large arc through p0 and p1, bulging to the convex side (right of p0 -> p1 for this clockwise track)
    e = (p1 - p0) / ln
    nrm = np.array([-e[1], e[0]])  # outward normal (left of the direction of travel on this clockwise track)
    h = math.sqrt(flat_radius**2 - (ln / 2.0) ** 2)
    c = 0.5 * (p0 + p1) - h * nrm
    a0 = math.atan2(*(p0 - c)[::-1])
    a1 = math.atan2(*(p1 - c)[::-1])
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    elif a0 - a1 > math.pi:
        a1 += 2 * math.pi
    a = np.linspace(a0, a1, n)
    return np.c_[c[0] + flat_radius * np.cos(a), c[1] + flat_radius * np.sin(a)]


def _join(parts: list[np.ndarray]) -> np.ndarray:
    pts = np.vstack([parts[0]] + [p[1:] for p in parts[1:]])
    ln = np.hypot(*np.diff(pts, axis=0).T)
    return pts[np.r_[True, ln > 1e-9]]


def cad_primary_points(step: float, flat_radius: float | None = None, g: dict | None = None) -> np.ndarray:
    g = g or load_grooves()
    parts = []
    for s in g["primary"]["segments"]:
        if s["kind"] == "arc":
            parts.append(_arc(s["center"], s["radius"], s["a0_deg"], s["a1_deg"], step))
        else:
            # the short flat at 180 deg is the twin's too, built straight as in the twin; flat_radius only bends
            # the 23.046 straight
            fr = flat_radius if s["len_mm"] > 10.0 else None
            parts.append(_line(s["p0"], s["p1"], step, fr))
    return _join(parts)


def cad_cable_points(step: float, g: dict | None = None) -> np.ndarray:
    g = g or load_grooves()
    return _join([_arc(s["center"], s["radius"], s["a0_deg"], s["a1_deg"], step) for s in g["cable"]["segments"]])


def _prep(pts: np.ndarray):
    d = np.diff(pts, axis=0)
    lens = np.hypot(d[:, 0], d[:, 1])
    return pts, np.r_[0.0, np.cumsum(lens)], -d / lens[:, None]


def build_cad_polylines(cam, step: float = 0.05, primary: str = "cad", cable: str = "cad",
                        flat_radius: float | None = None):
    """Same return shape as draw_force._build_cam_polylines. primary / cable: 'cad' (this file) or 'twin'."""
    tw_p, tw_c = _TWIN_BUILDER(cam, step)
    g = load_grooves()
    p = _prep(cad_primary_points(step, flat_radius, g)) if primary == "cad" else tw_p
    c = _prep(cad_cable_points(step, g)) if cable == "cad" else tw_c
    return p, c


@contextmanager
def cad_track(primary: str = "cad", cable: str = "cad", flat_radius: float | None = None):
    """Solve on the CAD grooves inside the block. ('twin', 'twin') leaves draw_force untouched."""
    for v in (primary, cable):
        if v not in ("cad", "twin"):
            raise ValueError(f"unknown track: {v}")
    if primary == "twin" and cable == "twin":
        yield
        return
    _DF._build_cam_polylines = lambda cam, step=0.05: build_cad_polylines(cam, step, primary, cable, flat_radius)
    try:
        yield
    finally:
        _DF._build_cam_polylines = _TWIN_BUILDER


def to_cam(point_B, axle_B, phi_deg: float) -> np.ndarray:
    ph = math.radians(phi_deg)
    v = np.asarray(point_B, float) - np.asarray(axle_B, float)
    return np.array([v[0] * math.cos(ph) + v[1] * math.sin(ph), -v[0] * math.sin(ph) + v[1] * math.cos(ph)])


def _locate(q: np.ndarray, segs: list[dict], s_ref: float | None = None) -> dict:
    """Which CAD segment a cam-frame point lies on (least distance to the segment), its angle about that segment's
    centre and its length along the track from the fixed point."""
    best = None
    s0 = 0.0
    for i, s in enumerate(segs):
        if s["kind"] == "arc":
            c = np.asarray(s["center"], float)
            a = math.degrees(math.atan2(q[1] - c[1], q[0] - c[0]))
            a0, a1 = float(s["a0_deg"]), float(s["a1_deg"])
            sweep = a1 - a0
            # angle measured in the sweep's direction from a0, wrapped into [-180, 180) around the arc middle
            mid = a0 + sweep / 2.0
            a = mid + ((a - mid + 180.0) % 360.0 - 180.0)
            frac = (a - a0) / sweep
            fc = min(1.0, max(0.0, frac))
            ac = a0 + fc * sweep
            pc = c + s["radius"] * np.array([math.cos(math.radians(ac)), math.sin(math.radians(ac))])
            dist = float(np.hypot(*(q - pc)))
            row = dict(segment=i, name=s.get("name", f"R{s['radius']:g}"), angle_deg=a, dist_mm=dist,
                       s_mm=s0 + fc * s["len_mm"], on=0.0 <= frac <= 1.0)
        else:
            p0, p1 = np.asarray(s["p0"], float), np.asarray(s["p1"], float)
            e = (p1 - p0) / s["len_mm"]
            t = float((q - p0) @ e)
            tc = min(s["len_mm"], max(0.0, t))
            dist = float(np.hypot(*(q - p0 - tc * e)))
            row = dict(segment=i, name="straight" if s["len_mm"] > 10.0 else "flat", along_mm=t, dist_mm=dist,
                       s_mm=s0 + tc, on=0.0 <= t <= s["len_mm"])
        if best is None or row["dist_mm"] < best["dist_mm"] - 1e-9:
            best = row
        s0 += s["len_mm"]
    return best


def primary_leave(st, g: dict | None = None) -> dict:
    """Where the primary leaves the cam at a solved state (DrawPoint or BraceState): CAD segment, s from the fixed
    point, and the angle about the R6 centre (the twin's and STR-02's convention, 180 = start of the R6)."""
    g = g or load_grooves()
    q = to_cam(st.primary_tangent_xy, st.axle_xy, st.phi_deg)
    loc = _locate(q, g["primary"]["segments"])
    c6 = np.asarray(g["primary"]["segments"][2]["center"], float)
    loc["angle_about_R6_deg"] = math.degrees(math.atan2(q[1] - c6[1], q[0] - c6[0])) % 360.0
    loc["past_R6_groove_end"] = bool(loc["s_mm"] > g["primary"]["length_until_R6_ends"] + 1e-6)
    loc["cam_xy"] = [float(q[0]), float(q[1])]
    return loc


def cable_leave(st, g: dict | None = None) -> dict:
    """Where the cable leaves the cam: CAD segment, s from the fixed point, angle about the R28 centre."""
    g = g or load_grooves()
    q = to_cam(st.secondary_tangent_xy, st.axle_xy, st.phi_deg)
    loc = _locate(q, g["cable"]["segments"])
    c28 = np.asarray(g["cable"]["segments"][1]["center"], float)
    loc["angle_about_R28_deg"] = (math.degrees(math.atan2(q[1] - c28[1], q[0] - c28[0])) + 180.0) % 360.0 - 180.0
    loc["past_R28_end"] = bool(loc["name"] == "R5" or loc["angle_about_R28_deg"] > g["cable"]["R28_end_deg"])
    loc["cam_xy"] = [float(q[0]), float(q[1])]
    return loc
