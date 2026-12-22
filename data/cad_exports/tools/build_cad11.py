"""CAD-11 builder: cam groove ends, carriage hook bearing edge, right-hand tip clamps (read-only CAD task).

Reads only committed files:
  data/cad_exports/2026-12-01_CAD-11_raw/*.json   (SolidWorks part-document reads, 2026-12-01, MSI)
  data/cad_exports/2026-11-30_v1/transforms.json  (CAD-01 SolidWorks transforms, Load)
  data/cad_snapshots/2026-12-01_asbuilt.json      (CAD-02: string seat channel, y extents, full-draw placement)
  data/cad_snapshots/2026-11-29_baseline.json     (twin cam pitch curves, for comparison only)
  data/cad_snapshots/2026-12-01_asbuilt_2.json    (CAD-09, merged after this task's reads: cited and cross-checked,
                                                    see snap["cross_check_CAD_09"]; its friction-dependent hook seats are adopted)
Writes:
  data/cad_snapshots/2026-12-01_cam_grooves_hooks.json
  docs/cad/cam_grooves_hooks_cam.png, docs/cad/cam_grooves_hooks_hook.png
Exits 1 if a self-check fails. Frame B mm/deg; cam frame = LeftCam part x-y (checked below).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/cad_exports/2026-12-01_CAD-11_raw"
OUT = ROOT / "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json"
DOCS = ROOT / "docs/cad"


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


raw = {p.stem: J(p) for p in RAW.glob("*.json")}
TR = J(ROOT / "data/cad_exports/2026-11-30_v1/transforms.json")["components"]
AS = J(ROOT / "data/cad_snapshots/2026-12-01_asbuilt.json")
BASE = J(ROOT / "data/cad_snapshots/2026-11-29_baseline.json")
AS2 = J(ROOT / "data/cad_snapshots/2026-12-01_asbuilt_2.json")
checks: dict[str, dict] = {}


def check(name, ok, **kw):
    checks[name] = {"pass": bool(ok), **kw}


def r(v, n=4):
    if isinstance(v, (list, tuple, np.ndarray)):
        return [r(x, n) for x in v]
    return round(float(v), n)


def pose(name, cfg="Load"):
    c = TR[name][cfg]
    return np.array(c["R_rowvec"]).reshape(3, 3), np.array(c["T_mm"])


def ang(c, p):
    return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


# ---------------------------------------------------------------- cam frame check
R_cam, T_cam = pose("A. Cam-1/LeftCam-1")
r0_handoff = np.array([0.175003, 0.984568])
check("cam_frame_is_LeftCam_part_xy", np.allclose(R_cam[0, :2], r0_handoff, atol=2e-5) and abs(R_cam[2, 2]) > 0.999999,
      part_x_axis_in_B=r(R_cam[0], 6), handoff_r0=r0_handoff.tolist(), part_origin_B=r(T_cam, 4))

# ---------------------------------------------------------------- cam tracks from the composite curves
cc = raw["cad11_leftcam_compcurves"]


def seg_from_edge(e):
    s, t = np.array(e["start"][:2]), np.array(e["end"][:2])
    d = {"kind": "arc" if e["kind"] == "circle" else "line", "len_mm": r(e["len"])}
    if e["kind"] == "circle":
        c = np.array(e["c"][:2])
        d.update(centre=r(c), R=r(e["r"]), groove_bottom_R=r(e["r"] - 1.5))
        d["a_start_deg"], d["a_end_deg"] = r(ang(c, s), 3), r(ang(c, t), 3)
    d["start"], d["end"] = r(s), r(t)
    return d


def chain(edges, start_pt):
    """Order the edges of a composite curve as a path from start_pt."""
    segs = [seg_from_edge(e) for e in edges]
    out, cur = [], np.array(start_pt)
    pool = segs[:]
    while pool:
        for i, sg in enumerate(pool):
            a, b = np.array(sg["start"]), np.array(sg["end"])
            if np.linalg.norm(a - cur) < 2e-3:
                out.append(sg); cur = b; pool.pop(i); break
            if np.linalg.norm(b - cur) < 2e-3:
                sg = dict(sg); sg["start"], sg["end"] = sg["end"], sg["start"]
                if sg["kind"] == "arc":
                    sg["a_start_deg"], sg["a_end_deg"] = sg["a_end_deg"], sg["a_start_deg"]
                out.append(sg); cur = a; pool.pop(i); break
        else:
            raise SystemExit("composite curve not continuous at %s" % cur)
    return out


# primary: from the groove end on the R8 hub, round to the axle hub
P_END = [-0.68669, 18.36178]
prim = chain(cc["CompCurve2"], P_END)
sec = chain(cc["CompCurve1"], [3.95403, 19.95649])
for sg in prim + sec:
    if sg["kind"] == "arc":  # sweep sense, signed (negative = clockwise), from length and end point
        span = math.degrees(sg["len_mm"] / sg["R"]); c = np.array(sg["centre"]); a0 = math.radians(sg["a_start_deg"])
        errs = {sgn: float(np.linalg.norm(c + sg["R"] * np.array([math.cos(a0 + sgn * math.radians(span)), math.sin(a0 + sgn * math.radians(span))]) - np.array(sg["end"]))) for sgn in (1, -1)}
        sg["sweep_deg"] = r(span * min(errs, key=errs.get), 3)

check("primary_chain_continuous", len(prim) == 9, n=len(prim))
check("secondary_chain_continuous", len(sec) == 6, n=len(sec))

# tangency at every junction
def tangent(sg, at_end):
    if sg["kind"] == "line":
        d = np.array(sg["end"]) - np.array(sg["start"])
        return d / np.linalg.norm(d)
    c = np.array(sg["centre"]); p = np.array(sg["end"] if at_end else sg["start"])
    rad = (p - c) / np.linalg.norm(p - c)
    t = np.array([-rad[1], rad[0]]) * (1 if sg["sweep_deg"] > 0 else -1)
    return t


def kinks(path):
    return [r(math.degrees(math.acos(max(-1, min(1, float(tangent(a, True) @ tangent(b, False)))))), 4)
            for a, b in zip(path, path[1:])]


check("primary_track_is_G1_everywhere", max(kinks(prim)) < 0.01, kinks_deg=kinks(prim))
check("secondary_track_is_G1_everywhere", max(kinks(sec)) < 0.01, kinks_deg=kinks(sec))

# the twin's pitch-curve entities found in the CAD path
base_cam = BASE["cam"]
R6 = next(s for s in prim if s["kind"] == "arc" and abs(s["R"] - 6) < 1e-6)
R33 = next(s for s in prim if s["kind"] == "arc" and abs(s["R"] - 33) < 1e-6)
R8h = next(s for s in prim if s["kind"] == "arc" and abs(s["R"] - 8) < 1e-6)
flat_after_R6 = prim[prim.index(R6) - 1]
flat_180 = prim[prim.index(R6) + 1]
R28 = next(s for s in sec if s["kind"] == "arc" and abs(s["R"] - 28) < 1e-6)
R5 = next(s for s in sec if s["kind"] == "arc" and abs(s["R"] - 5) < 1e-6)
R8c = next(s for s in sec if s["kind"] == "arc" and abs(s["R"] - 8) < 1e-6)
check("R6_centre_equals_twin", np.allclose(R6["centre"], base_cam["primary_arcs"][1]["center"], atol=1e-3), cad=R6["centre"])
check("R33_centre_equals_twin", np.allclose(R33["centre"], base_cam["primary_arcs"][0]["center"], atol=1e-3), cad=R33["centre"])
check("R28_centre_equals_twin", np.allclose(R28["centre"], base_cam["secondary_arcs"][1]["center"], atol=1e-3), cad=R28["centre"])
check("R8_cable_centre_equals_twin", np.allclose(R8c["centre"], base_cam["secondary_arcs"][0]["center"], atol=1e-3), cad=R8c["centre"])

# angles where the R6 groove ends and the R28 groove ends
r6_end = R6["a_start_deg"] if abs(R6["a_end_deg"] - 180) < 1e-3 or abs(abs(R6["a_end_deg"]) - 180) < 1e-3 else R6["a_end_deg"]
r6_end = min(R6["a_start_deg"], R6["a_end_deg"], key=lambda a: abs(abs(a) - 132))
r6_end_points = r6_end
line_dir = next(e["dir"] for e in cc["CompCurve2"] if e["kind"] == "line" and abs(e["len"] - 23.04617) < 1e-3)
r6_end = r(math.degrees(math.atan2(-line_dir[0], line_dir[1])) % 360, 4)  # radius is normal to the tangent line (6-digit direction)
r28_end = max(R28["a_start_deg"], R28["a_end_deg"])
check("R6_groove_ends_at_132", abs(r6_end - r6_end_points) < 0.01, deg_from_line_direction=r6_end, deg_from_end_point=r6_end_points)
check("R28_groove_ends_at_56.5", abs(r28_end - 56.53) < 0.02, deg=r28_end)

# R5 internally tangent to R28
d_c = float(np.linalg.norm(np.array(R5["centre"]) - np.array(R28["centre"])))
check("R5_internally_tangent_to_R28", abs(d_c - (28 - 5)) < 1e-3, centre_distance=r(d_c, 5))

# track lengths along the pitch curve
fixed = np.array(base_cam["primary_fixed_cam"])
i33 = prim.index(R33)
prim_from_fixed_to_end = sum(s["len_mm"] for s in prim[: i33 + 1])
twin_primary_len = 33 * math.radians(90) + 6.879 + 6 * math.radians(180 - 61.9)
cad_until_R6_end = R33["len_mm"] + flat_180["len_mm"] + R6["len_mm"]
check("primary_fixed_point_is_R33_end", any(np.allclose(p, fixed, atol=2e-3) for p in (R33["start"], R33["end"])))
sec_fixed = np.array(base_cam["secondary_fixed_cam"])
i8 = sec.index(R8c)
check("secondary_fixed_point_is_R8_end", any(np.allclose(p, sec_fixed, atol=2e-3) for p in (R8c["start"], R8c["end"])))
sec_from_fixed_to_end = sum(s["len_mm"] for s in sec[: i8 + 1])
twin_sec_len = 8 * math.radians(326.7 - 204.1) + 28 * math.radians(56.5 + 33.3)

# audit CAD-11.1 F1: where a seated cord can bear at each groove end. Fillet4 also rounds the floor/end-cap corner of three
# sweep ends with a z-axis cylinder r 1.49 whose axis lies on the pitch arc (r = R - 0.0065). Past that axis the floor rises
# along the round, so a Ø3 cord centred on the pitch (needs depth 1.5) is seated only up to the axis angle. Depth below the
# outline along the pitch ray at angle a = R - (inner intersection of the ray with the round's circle).
def end_rounds(path, layer_sign):
    out = []
    for f in raw["cad11_leftcam_faces"]["Fillet4"]:
        if f["k"] != "cyl" or abs(abs(f["ax"][2]) - 1) > 1e-6:
            continue
        zc = 0.5 * (f["box"][2] + f["box"][5])
        if zc * layer_sign <= 0:
            continue
        a_ = np.array(f["o"][:2])
        for i, sg in enumerate(path):
            if sg["kind"] != "arc":
                continue
            c = np.array(sg["centre"]); d = float(np.linalg.norm(a_ - c))
            if abs(d - (sg["R"] - 0.0065)) > 0.01:
                continue
            a_ax = math.degrees(math.atan2(*(a_ - c)[::-1]))
            # the sweep end this round belongs to: the segment end nearer to the axis
            ends = {"start": sg["a_start_deg"], "end": sg["a_end_deg"]}
            which = min(ends, key=lambda k: float(np.linalg.norm(np.array(sg[k]) - a_)))
            a_end = ends[which]
            off = ((a_end - a_ax + 180) % 360) - 180  # signed deg from axis to sweep end
            depth = []
            for k in range(0, 101):
                a_k = a_ax + off * k / 100.0
                u = np.array([math.cos(math.radians(a_k)), math.sin(math.radians(a_k))])
                w = a_ - c; tproj = float(w @ u); h2 = float(w @ w) - tproj ** 2
                if h2 >= 1.49 ** 2:
                    depth.append((a_k, 0.0)); continue
                depth.append((a_k, sg["R"] - (tproj - math.sqrt(1.49 ** 2 - h2))))
            samples = [(r(((a_k + 180) % 360) - 180, 2), r(dp, 3)) for a_k, dp in depth[::10]]
            out.append({"segment_index": i, "segment_R": sg["R"], "segment_centre": sg["centre"],
                        "round_axis": r(a_.tolist()), "round_axis_r_from_centre": r(d, 4), "round_r": 1.49,
                        "sweep_end_deg": r(a_end, 3), "sweep_end_at": which,
                        "cord_seated_end_deg": r(a_ax, 3),
                        "asin_rule_deg": r(math.degrees(math.asin(1.49 / d)), 3),
                        "unseated_length_on_pitch_mm": r(abs(math.radians(off)) * sg["R"], 4),
                        "depth_below_outline_from_seated_end_to_sweep_end": [{"deg": s_[0], "depth_mm": s_[1]} for s_ in samples],
                        "source": "Fillet4 z-axis cylinder r 1.49 (cad11_leftcam_faces.json) on the %s of path segment %d (R%g)"
                                  % (which, i, sg["R"])})
    return out


cable_rounds = end_rounds(sec, -1)
prim_rounds = end_rounds(prim, +1)
check("F1_three_end_rounds_found", len(cable_rounds) == 2 and len(prim_rounds) == 1,
      cable=[(x["segment_R"], x["cord_seated_end_deg"]) for x in cable_rounds],
      primary=[(x["segment_R"], x["cord_seated_end_deg"]) for x in prim_rounds])
r5_round = next(x for x in cable_rounds if x["segment_R"] == 5.0)
r5_seated_len = R5["len_mm"] - r5_round["unseated_length_on_pitch_mm"]
sec_from_fixed_to_seated_end = sec_from_fixed_to_end - r5_round["unseated_length_on_pitch_mm"]
check("F1_R5_seated_end_is_asin_rule", abs((r5_round["sweep_end_deg"] - r5_round["cord_seated_end_deg"])
                                          - math.degrees(math.asin(1.49 / r5_round["round_axis_r_from_centre"]))) < 0.1,
      seated=r5_round["cord_seated_end_deg"], sweep_end=r5_round["sweep_end_deg"])

# groove section from features (raw sketches + Fillet4 faces)
sk = raw["cad11_leftcam_sketches"]
faces = raw["cad11_leftcam_faces"]
fil4 = faces["Fillet4"]
tube = sorted({f["r"] for f in fil4 if f["k"] in ("torus", "cyl")})
check("groove_bottom_fillet_R1.49_on_both_tracks", tube == [1.49], tubes=tube)
prim_z = sorted({round(f["c"][2] if f["k"] == "torus" else f["o"][2], 3) for f in fil4 if f["k"] == "torus" and abs(f["c"][2]) > 2 and f["c"][2] > 0})
sec_z = sorted({round(f["c"][2], 3) for f in fil4 if f["k"] == "torus" and f["c"][2] < 0})
groove_section = {
    "width_mm": 3.0, "depth_mm": 1.5, "source_width": "D2@Sketch4 (primary) / D2@Sketch3 (cable) = 3.0",
    "source_depth": "D1@Sketch4 / D1@Sketch3 = 1.5 (from the outline inward)",
    "bottom_fillets": "Fillet4 R1.49 on both bottom corners of both sweeps (58 faces): the bottom is a near-semicircle R1.49 "
                      "whose centre lies 0.0069 mm inside the outline; the walls left between fillet and outline are 0.01 mm",
    "lip_edge_break": "none: no fillet or chamfer feature lists a groove lip edge (Fillet1 R1 is on cut-extrude pockets, "
                      "Fillet2/8/9 on outline corners). The lips are 90 deg corners at the pitch line",
    "cord_centre": "a Ø3 cord seated in the groove has its centre on the outline = the pitch curve (to 0.007 mm)",
    "primary_z_part": [0.6, 3.6], "cable_z_part": [-3.6, -0.6],
    "z_B_Load": "part z + 23.279 (LeftCam origin z, CAD-02 cam_and_string_z); Preload 23.400",
}

cam = {
    "frame": "cam frame of the twin = LeftCam part x-y (snapshot 2026-11-29_baseline cam section uses the same numbers; "
             "p_B = A + px*r0 + py*r1). Angles in deg about each arc's own centre, atan2 in the cam frame",
    "primary_track": {
        "source": "CompCurve2 (edges of Boss-Extrude7, Boss-Extrude1, Fillet2) swept by Cut-Sweep2 with profile Sketch4; "
                  "outline sketches Sketch1 (Boss-Extrude1) and Sketch9 (Boss-Extrude7)",
        "answer": "the part has an R6 groove from 180 to %.3f deg, then a 23.046 mm straight groove tangent to it, then "
                  "the R8 hub (groove bottom R6.5); the rest of the R6 arc, down to 61.9 deg, that the twin and HANDOFF 3.1 use, is "
                  "inside Boss-Extrude7 and carries no groove (it is an outline of Sketch9 only, a body edge nowhere)" % r6_end,
        "path_from_open_end": prim,
        "open_end_1": {"point": r(P_END), "on": "R8 hub, %.3f deg about its centre" % R8h["a_start_deg"],
                       "how": "Cut-Sweep2 ends with a flat cap normal (-0.359, -0.933): the groove stops where the hub meets "
                              "the flank line to the axle (Sketch9 line 15.97 mm)"},
        "open_end_2": {"point": prim[-1]["end"], "on": "R7.5 axle hub", "how": "flat cap normal (0.998, -0.062)",
                       "cord_seated_end_deg": prim_rounds[0]["cord_seated_end_deg"],
                       "note": "Fillet4 rounds this end (z-axis cylinder r 1.49, axis on the R7.5 pitch at %.2f deg, sweep "
                               "end %.2f deg): a seated cord reaches %.2f deg only. This end is beyond the twin's fixed point "
                               "(anchor side), so it has no consequence for the wrapped track (audit CAD-11.1 F1)"
                               % (prim_rounds[0]["cord_seated_end_deg"], prim_rounds[0]["sweep_end_deg"],
                                  prim_rounds[0]["cord_seated_end_deg"])},
        "end_rounds": prim_rounds,
        "open_end_1_round": "none: no Fillet4 z-axis cylinder at the R8 hub end; the cap there meets the full-depth floor, "
                            "so a seated cord reaches the sweep end -21.794 deg",
        "pitch_curve_for_twin": {
            "fixed_point": base_cam["primary_fixed_cam"],
            "segments_from_fixed_point": [
                {"kind": "arc", "center": R33["centre"], "radius": 33.0, "a0_deg": 270.0, "a1_deg": 180.0, "len_mm": R33["len_mm"],
                 "source": "Sketch1 R33 / CompCurve2"},
                {"kind": "line", "p0": flat_180["start"] if flat_180["start"][1] < flat_180["end"][1] else flat_180["end"],
                 "p1": flat_180["end"] if flat_180["start"][1] < flat_180["end"][1] else flat_180["start"],
                 "len_mm": flat_180["len_mm"], "source": "Sketch1 line 6.879 / CompCurve2"},
                {"kind": "arc", "center": R6["centre"], "radius": 6.0, "a0_deg": 180.0, "a1_deg": r6_end, "len_mm": R6["len_mm"],
                 "source": "Sketch9 construction arc + CompCurve2 (Fillet4 torus, Cut-Sweep2 bottom R4.503)"},
                {"kind": "line", "p0": flat_after_R6["end"] if np.allclose(flat_after_R6["end"], [-30.5815, 11.8253], atol=1e-3) else flat_after_R6["start"],
                 "p1": [-13.4761, 27.2698], "len_mm": flat_after_R6["len_mm"], "direction": [0.742223, 0.670153],
                 "source": "Sketch9 line 23.046 (Boss-Extrude7) / CompCurve2"},
                {"kind": "arc", "center": R8h["centre"], "radius": 8.0, "a0_deg": r6_end, "a1_deg": R8h["a_start_deg"],
                 "len_mm": R8h["len_mm"], "source": "Sketch9 R8 (D1@Sketch9 16.0 dia) / CompCurve2; groove ends at a1"},
            ],
            "end_point": r(P_END),
            "length_fixed_point_to_groove_end_mm": r(prim_from_fixed_to_end, 3),
            "length_twin_track_mm": r(twin_primary_len, 3),
            "length_cad_until_R6_ends_mm": r(cad_until_R6_end, 3),
            "provenance": "CAD (sketch entities and composite-curve edges); nothing measured",
        },
        "flat_at_180": {"from": flat_180["start"], "to": flat_180["end"], "direction_from_R6_to_R33": [0.0, -1.0],
                        "len_mm": flat_180["len_mm"], "grooved": True,
                        "source": "Sketch1 line 6.879; Cut-Sweep2 bottom plane x -31.064; Fillet4 cylinder axis (0,-1,0)"},
        "vs_mesh_read_STR_02_2": "auditor (mesh): R6 to 131.82 deg, flat 23.03 mm, corner R 6.51 -> CAD: 132.075 deg, 23.046 mm, "
                                 "hub R8 pitch / R6.503 groove bottom",
    },
    "cable_track": {
        "source": "CompCurve1 (edges of Boss-Extrude2, Fillet8) swept by Cut-Sweep1 with profile Sketch3; outline Sketch2",
        "answer": "R28 ends at %.3f deg; it is followed by an R5 corner (Sketch2, D3@Sketch2 5.0) internally tangent to R28 "
                  "(centre on the same ray, 23.000 from the R28 centre) from 56.53 to 166.12 deg about its own centre, "
                  "grooved at full depth (bottom R3.50, same 3 x 1.5 section, Fillet4 tori R4.9935) from 56.53 to %.2f deg. "
                  "Cut-Sweep1 runs on to %.2f deg, but Fillet4 rounds the floor/end-cap corner with a z-axis cylinder r 1.49 "
                  "whose axis is on the R5 pitch at %.2f deg: past it the floor rises along the round and the depth falls to %.2f at the end cap (solid beyond), so "
                  "a seated Ø3 cord (centre on the pitch, needs depth 1.5) bears on R5 only from 56.53 to %.2f deg "
                  "(audit CAD-11.1 F1)" % (r28_end, r5_round["cord_seated_end_deg"], r5_round["sweep_end_deg"],
                                           r5_round["cord_seated_end_deg"],
                                           r5_round["depth_below_outline_from_seated_end_to_sweep_end"][-1]["depth_mm"],
                                           r5_round["cord_seated_end_deg"]),
        "path_from_open_end": sec,
        "path_note": "path_from_open_end is the Cut-Sweep1 path (CompCurve1); its first segment (R5) starts at the sweep end "
                     "%.3f deg, which is not a seated-cord position: see end_rounds and R5_corner" % r5_round["sweep_end_deg"],
        "end_rounds": cable_rounds,
        "R28_end_deg": r28_end, "R5_corner": {"centre": R5["centre"], "R": 5.0, "groove_bottom_R": 3.5,
                                             "a_from_deg": r(ang(R5["centre"], R28["end"] if R28["a_end_deg"] > 50 else R28["start"]), 3),
                                             "a_to_deg": r5_round["cord_seated_end_deg"], "len_mm": r(r5_seated_len, 4),
                                             "a_to_deg_meaning": "last angle at which a Ø3 cord centred on the R5 pitch is fully "
                                                                 "seated (axis of the Fillet4 end round)",
                                             "sweep_end_deg": r5_round["sweep_end_deg"], "sweep_len_mm": R5["len_mm"],
                                             "cable_may_bear": "yes, seated, from 56.53 to %.2f deg (full depth 1.5). From %.2f to "
                                                               "%.2f deg the floor is the Fillet4 end round: depth falls from 1.5 "
                                                               "to %.2f at the end cap, solid beyond (end_rounds); a cord there "
                                                               "is not seated and would ride up the round" % (r5_round["cord_seated_end_deg"],
                                                                                 r5_round["cord_seated_end_deg"],
                                                                                 r5_round["sweep_end_deg"],
                                                                                 r5_round["depth_below_outline_from_seated_end_to_sweep_end"][-1]["depth_mm"])},
        "length_fixed_point_to_groove_end_mm": r(sec_from_fixed_to_end, 3),
        "length_fixed_point_to_groove_end_meaning": "to the Cut-Sweep1 end (166.12 deg on R5), not a seated-cord length",
        "length_fixed_point_to_last_seated_cord_mm": r(sec_from_fixed_to_seated_end, 3),
        "anchor_end_note": "the other cable end, on the R7.5 axle hub beyond the fixed point, has the same kind of end round "
                           "(end_rounds, segment R7.5); it lies past the twin's fixed point and has no consequence there",
        "length_twin_track_mm": r(twin_sec_len, 3),
    },
    "groove_section": groove_section,
    "other_grooves": {
        "Cut-Revolve1": "full 360 deg groove round the R6.45 hub centred (16.351, -7.859), primary layer z 0.6..3.6, bottom R4.95 (Sketch5 D1 12.9, Sketch6)",
        "Cut-Revolve2": "full 360 deg groove round the R8 hub centred (-8.115, 21.332), cable layer z -3.6..-0.6, bottom R6.5 (Sketch10, Sketch11)",
    },
}

# mirror cam
cams = raw["cad11_cams_allfaces"]
L, M = cams["LeftCam"]["faces"], cams["MirrorLeftCam"]["faces"]


def vec_m(f, flip):
    s = -1 if flip else 1; out = []
    for k in ("c", "o", "p"):
        if k in f:
            out += [f[k][0], f[k][1], s * f[k][2]]
    for k in ("R", "r"):
        if k in f:
            out.append(f[k])
    return np.array(out)


unmatched, used = [], set()
for f in L:
    vf = vec_m(f, True); hit = None
    for j, g in enumerate(M):
        if j in used or g["k"] != f["k"] or abs(g["area"] - f["area"]) > 0.01:
            continue
        vg = vec_m(g, False)
        if len(vg) == len(vf) and (f["k"] == "plane" or np.abs(vg - vf).max() < 2e-3):
            if f["k"] == "plane":  # plane point is arbitrary on the plane: compare normal (z flipped) and offset
                nf = np.array(f["n"]) * [1, 1, -1]; ng = np.array(g["n"])
                if not (np.abs(nf - ng).max() < 1e-4 or np.abs(nf + ng).max() < 1e-4):
                    continue
                if abs((np.array(g["p"]) - np.array(f["p"]) * [1, 1, -1]) @ ng) > 2e-3:
                    continue
            hit = j; break
    if hit is None:
        unmatched.append(f)
    else:
        used.add(hit)
matched = len(L) - len(unmatched)
check("MirrorLeftCam_is_LeftCam_mirrored_in_part_z", matched == len(L) == len(M) and abs(cams["LeftCam"]["vol_mm3"] - cams["MirrorLeftCam"]["vol_mm3"]) < 0.05,
      faces=len(L), matched=matched, vol=[cams["LeftCam"]["vol_mm3"], cams["MirrorLeftCam"]["vol_mm3"]])
cam["minus_y_side"] = {"part": "MirrorLeftCam.SLDPRT = MirrorStock 'LeftCam_Mirrored' of LeftCam about a PX2 plane (out-of-context ref)",
                       "result": "same tracks, same angles, groove z mirrored (primary z -3.6..-0.6, cable 0.6..3.6 in its part); "
                                 "%d of %d analytic faces match after z -> -z (centres/radii to 2e-3 mm, areas to 0.01 mm2)" % (matched, len(L)),
                       "difference_mm": 0.0}

# ---------------------------------------------------------------- hooks
pf = raw["cad11_plateslider_features"]; pfa = raw["cad11_plateslider_faces"]; pm = raw["cad11_plateslider_M"]
# part (x,y) -> C fit from the CAD-02 hook arcs (assembled pose) and the rear-pin hole
P = np.array([[-9.5385, -10.5223], [-11.2298, -11.7511], [-13.1069, -13.1149], [-7.9205, -9.3467], [6.11, 0.0]])
Cc = np.array([a["c_C"] for a in AS["string_seat"]["hook_arcs_in_C"]][1:3] + [AS["string_seat"]["hook_arcs_in_C"][3]["c_C"],
              AS["string_seat"]["hook_arcs_in_C"][0]["c_C"], [0.0, 0.0]])
pc, cc0 = P.mean(0), Cc.mean(0)
U, S, Vt = np.linalg.svd((P - pc).T @ (Cc - cc0)); Rpc = U @ Vt; tpc = cc0 - pc @ Rpc
res = np.abs((P - pc) @ Rpc + cc0 - Cc).max()
check("PlateSliderV3_part_to_C_rigid_fit", res < 2e-4 and np.linalg.det(Rpc) > 0, residual_mm=r(res, 6))


def part2C(p):
    return np.asarray(p)[:2] @ Rpc + tpc


# Sketch1 (part plane = sketch plane rotated: model = (-sk_y, sk_x))
s1 = pf["sketches"]["Sketch1"]["segments"]


def sk2m(p):
    return np.array([-p[1], p[0]])


profile_C = []
for s in s1:
    if s["constr"]:
        continue
    d = {"kind": "arc" if s["type"] == 1 else "line", "p0_C": r(part2C(sk2m(s["p0"]))), "p1_C": r(part2C(sk2m(s["p1"])))}
    if s["type"] == 1:
        d.update(c_C=r(part2C(sk2m(s["c"]))), r=s["r"], ccw=s["rot"] == 1)
    profile_C.append(d)

fillet_axes = [f for f in pf["features"] if f[1] in ("Fillet", "Chamfer")]
plate_fillets = []
for nm in ("Fillet1", "Fillet4", "Fillet3", "Fillet5"):
    for fc in pfa[nm]:
        plate_fillets.append({"feature": nm, "r": fc["r"], "axis_part": fc["ax"], "centre_C": r(part2C(fc["o"]))})
no_break = all(abs(abs(f["axis_part"][2]) - 1) < 1e-9 for f in plate_fillets)
check("no_edge_break_on_plate_face_edges_V3", no_break, fillets=[(f["feature"], f["r"], f["axis_part"]) for f in plate_fillets])
m_extra = [f for f in pm["features"] if f[0] in ("Cut-Extrude1", "Chamfer1")]
# the features after the derived stock are the through cut and its chamfer, and the only face they own is the countersink
# cone on the D3 hole (features rows: name, type, suppressed, parents, extrude, dims, faces)
i_stock = [f[1] for f in pm["features"]].index("Stock")
m_after = [f[0] for f in pm["features"][i_stock + 1:] if f[1] != "ProfileFeature"]
m_faces = [fc for f in pm["features"][i_stock + 1:] for fc in f[6]]
check("PlateSliderV3_M_adds_only_screw_countersink",
      m_after == ["Cut-Extrude1", "Chamfer1"] and [fc["k"] for fc in m_faces] == ["cone"] and abs(m_faces[0]["r"] - 1.5) < 1e-6,
      extra=[(f[0], f[5]) for f in m_extra])

# face y levels in B (Load) for both plates; and edge positions
Rp, tp = pose("A. Slider-1/PlateSliderV3-4"); Rm, tm = pose("A. Slider-1/PlateSliderV3_M-2")
yV3 = sorted([float((np.array([0, 0, z]) @ Rp + tp)[1]) for z in (0.0, 1.9)])
yM = sorted([float((np.array([0, 0, z]) @ Rm + tm)[1]) for z in (-0.965, 0.935)])
check("plate_y_levels_equal_CAD02", np.allclose(yV3, [8.1, 10.0], atol=1e-4) and np.allclose(yM, [-10.0, -8.1], atol=1e-4), V3=r(yV3), M=r(yM))
# offset of _M stock in its part frame
shift_M = np.array([19.5223, -35.7537])
same_profile = abs(pfa["vol"] - pm["vol"] - (math.pi * 1.5 ** 2 * 1.9 + 0)) < 30  # the only volume change is the hole change
# channel geometry in C
ax0, ax1 = np.array(AS["string_seat"]["seat_channel_C"]["axis_from"]), np.array(AS["string_seat"]["seat_channel_C"]["axis_to"])
u = (ax1 - ax0) / np.linalg.norm(ax1 - ax0); nfw = np.array([u[1], -u[0]]) if u[1] * 1 > 0 else np.array([-u[1], u[0]])
nfw = nfw if nfw[0] > 0 else -nfw
tilt_back = math.degrees(math.atan2(-u[0], u[1]))


def dist_axis(p):
    p = np.asarray(p, float); t = (p - ax0) @ u
    return float(abs((p - ax0) @ nfw)), float(t)


lc_seat = J(RAW / "handoff_latch_geom_nut_frame.json")
lc_C = [-(lc_seat["string"][0] - lc_seat["pinLower"][0]), lc_seat["string"][1] - lc_seat["pinLower"][1]]
SEAT9 = AS2["string_seat"]["seats"]
seats = {
    "channel_bottom_C": r(ax0), "handoff_C": [-2.8, 19.5], "latch_contact_C": r(lc_C, 3),
    "no_sliding_seat_CAD09_C": SEAT9["no_sliding"]["string_centre_C"],
}
seat_vs_channel = {k: {"off_axis_mm": r(dist_axis(v)[0], 4), "along_axis_from_bottom_mm": r(dist_axis(v)[1], 4),
                       "string_overlaps_wall_mm": r(max(0.0, dist_axis(v)[0]), 4)} for k, v in seats.items()}

# full-draw and stow placements of the bearing edge (string-plane height = channel bottom)
fd = AS["full_draw_pose"]["transforms"]["A. Slider-1/PlateSliderV3-4"]
Rfd, tfd = np.array(fd["R_rowvec"]).reshape(3, 3), np.array(fd["T_mm"])
Rfm = np.array(AS["full_draw_pose"]["transforms"]["A. Slider-1/PlateSliderV3_M-2"]["R_rowvec"]).reshape(3, 3)
Tfm = np.array(AS["full_draw_pose"]["transforms"]["A. Slider-1/PlateSliderV3_M-2"]["T_mm"])
Cinv = np.linalg.inv(Rpc)


def C2part(c):
    return (np.asarray(c) - tpc) @ Cinv


def C2B(c, z_part, R, T, shift=np.zeros(2)):
    p = C2part(c) + shift
    return (np.array([p[0], p[1], z_part]) @ R + T)


edge_pt_C = ax0 + 1.5 * nfw   # forward wall at the seated string's centre height (low-friction seat)
edge_pt_C_ns = np.array(seats["no_sliding_seat_CAD09_C"]) + 1.5 * nfw   # same, CAD-09 no-sliding seat
hooks = {
    "plates": {
        "PlateSliderV3-4 (+y)": {"faces_y_B": r(yV3), "outer_face_y": 10.0, "inner_face_y": 8.1, "thickness": 1.9},
        "PlateSliderV3_M-2 (-y)": {"faces_y_B": r(yM), "outer_face_y": -10.0, "inner_face_y": -8.1, "thickness": 1.9,
                                   "part": "derived Stock of PlateSliderV3 (offset (19.5223, -35.7537, -0.965) in its frame); adds "
                                           "Cut-Extrude1 Ø3 through hole + Chamfer1 1.5 x 45 deg (countersink for M3x20 Countersunk-1) "
                                           "at the place of V3's M3 tapped hole; the hook outline is the same entity set"},
        "difference_plus_minus_y": "none in the hook: same Sketch1 profile, same thickness, face levels symmetric to 1e-4 mm",
    },
    "what_the_string_touches": "the rear-facing seat notch of each plate (Sketch1: two R1.5 quarter arcs D14 joined by a straight, "
                               "3.0 between the arc centre lines D15, under the R0.82 upper lip; plate 1.9 thick by D1@Boss-Extrude1). "
                               "The notch is open to the rear: at the height of its bottom the plate exists only for x_C >= -1.156. "
                               "Pulled toward the cams the cord bears on the notch's forward straight (it leans back %.2f deg from z_C). "
                               "Where it seats depends on cord-to-plate friction (CAD-09 string_seat.friction_limit, cited): below "
                               "mu %.4f it slides down into the lower R1.5 arc, cord centre C(-2.656, 18.669); above it, it stays on the "
                               "straight at the string-plane height, C(-2.785, 19.389), 0.731 up the axis. Which applies is assumed. "
                               "Either way it leaves each plate at its outer "
                               "face, |y| 10.000, turning forward round the edge between the notch surface and the outer face. Between "
                               "the plates the cord is straight along y; nothing bears on it there" % (tilt_back, AS2["string_seat"]["friction_limit"]["mu"]),
    "channel_C": {"axis_from_bottom": r(ax0), "axis_to_top": r(ax1), "width": 3.0, "lean_back_deg": r(tilt_back, 3),
                  "forward_wall_normal_C": r(nfw, 5), "source": "CAD-02 string_seat.seat_channel_C (cited, not re-read); "
                  "Sketch1 D14 1.5, D15 3.0"},
    "edge_break": {"value": "sharp (90 deg)", "evidence": "all four fillets of PlateSliderV3 (Fillet1 R3.5 x3, Fillet3 R1, Fillet4 R0.5, "
                   "Fillet5 R3) have axes along the plate normal, i.e. they round profile corners; no chamfer; _M adds only "
                   "Chamfer1 on the screw hole", "fillets": plate_fillets},
    "bearing_edge": {
        "y_B": {"+y": 10.0, "-y": -10.0},
        "point_C_at_seated_string": r(edge_pt_C),
        "B_Load_saved_pose_stowed": {"+y": r(C2B(edge_pt_C, 0.0, Rp, tp)), "-y": r(C2B(edge_pt_C, 0.935, Rm, tm, shift_M))},
        "B_full_draw_offline_CAD02": {"+y": r(C2B(edge_pt_C, 0.0, Rfd, tfd)), "-y": r(C2B(edge_pt_C, 0.935, Rfm, Tfm, shift_M))},
        "note": "full draw = CAD-02 offline placement (alpha 133.6, rear pin -180.794), not a SolidWorks solve",
        "point_C_at_no_sliding_seat_CAD09": r(edge_pt_C_ns),
        "B_full_draw_offline_CAD02_no_sliding_seat": {"+y": r(C2B(edge_pt_C_ns, 0.0, Rfd, tfd)),
                                                      "-y": r(C2B(edge_pt_C_ns, 0.935, Rfm, Tfm, shift_M))},
        "seat_note": "point_C_at_seated_string and the B values above are for the low-friction seat (channel bottom); the edge y "
                     "(+-10.000) and its sharpness are the same for both seats",
        "line_of_action_note": "point_C_at_seated_string is the junction of the lower R1.5 arc and the leaning wall (10.18 deg "
                               "on the arc), a point on the plate outline, not the line of action. Below mu 0.1795 the cord "
                               "sits concentric in the lower arc and a pull along C +x bears at 0 deg on that arc, "
                               "C(%.3f, %.3f), %.2f lower. Only the edge y and its sharpness matter to STR; TRIG-13 must "
                               "say which it takes (audit CAD-11.1 O1)" % (ax0[0] + 1.5, ax0[1], edge_pt_C[1] - ax0[1]),
    },
    "kink_construction": {
        "rule": "Ø3 cord round a convex edge: centreline arc of radius 1.5 + edge-break radius, centred on the edge's centre "
                "of curvature (on the edge itself when sharp)",
        "hook": {"arc_centre_y": {"+y": 10.0, "-y": -10.0}, "arc_R": 1.5, "edge_break": 0.0},
        "nut_same_rule": {"bearing_face": "NutV2 concave R2.25 (centre B(-184.1053, 25.0831), axis y)",
                          "edge_break": "Fillet4 R0.5 on both edges of that face at y +-3.4 (torus major 2.75, tube 0.5, centre y +-2.9)",
                          "arc_centre_y": {"+y": 2.9, "-y": -2.9}, "arc_R": 2.0},
        "nut_CAD_string_sketch": {"arc_centre_y": 3.5236, "arc_R": 1.5, "how": "Sketch2 of LoadPrimaryString: corner of the tangent "
                                  "lines at face 3.4 + 1.5 (D3), R1.5 (D4), 85.079 deg turn (CAD-02 'Noticed' 1)"},
        "STR_09_2_O2": "the hook value on the plate face (10.0, R1.5) is this rule; the nut on this rule is (2.9, R2.0), not "
                       "3.4 (face) nor 3.5236 (sketch)",
    },
    "hook_profile_C": profile_C,
    "seat_points": seats,
    "seat_points_vs_channel": seat_vs_channel,
    "seat_note": "a Ø3 cord in the 3.0 channel has its centre on the channel axis; off-axis distance = how far the drawn cord "
                 "would sit inside a wall",
    "seat_choice": {"provenance": "assumed",
                    "text": "two CAD seats, cited from CAD-09 string_seat.seats (merged after this task's reads; reproduced here "
                            "from the same Sketch1 arcs): channel_bottom_C for mu < %.4f, no_sliding_seat_CAD09_C above it "
                            "(pull along C +x, carriage upright). The handoff point is %.3f mm from the no-sliding seat and %.3f "
                            "from the channel bottom; latch_contact's point is on neither"
                            % (AS2["string_seat"]["friction_limit"]["mu"],
                               float(np.linalg.norm(np.array([-2.8, 19.5]) - np.array(SEAT9["no_sliding"]["string_centre_C"]))),
                               float(np.linalg.norm(np.array([-2.8, 19.5]) - ax0)))},
}

# between the plates and what backs them
ns = raw["cad11_nut_spacer"]
Rs, ts = pose("A. Slider-1/SliderSpacer-1")


def B2C(pB):
    p = (np.asarray(pB) - tp) @ np.linalg.inv(Rp)
    return part2C(p[:2]), float(p[2])


sp_pts, outline = [], []
for f in ns["SliderSpacer"]["all_faces"]:
    b = f["box"]
    corners = [np.array([x, y, z]) for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
    if f["k"] == "plane":
        n = np.array(f["n"]); p0 = np.array(f["p"])
        on = [c for c in corners if abs((c - p0) @ n) < 1e-3]
        pts2 = []
        for c in on:
            q = B2C(c @ Rs + ts)[0]
            if not any(np.linalg.norm(q - z) < 1e-3 for z in pts2):
                pts2.append(q)
        if len(pts2) == 2:  # a side face of the extruded outline: its trace in the plate plane is a segment
            outline.append(pts2)
        sp_pts += pts2
    else:
        sp_pts += [B2C(c @ Rs + ts)[0] for c in corners]
sp_pts = [(p, 0.0) for p in sp_pts]
spC = np.array([q for seg in outline for q in seg]); spy = sorted({round(float((np.array(b) @ Rs + ts)[1]), 4) for f in ns["SliderSpacer"]["all_faces"] for b in (f["box"][:3], f["box"][3:])})
hole = [f for f in ns["SliderSpacer"]["all_faces"] if f["k"] == "cyl" and abs(f["r"] - 1.5) < 1e-6][0]
hole_C = B2C(np.array(hole["o"]) @ Rs + ts)[0]
cyl3 = [B2C(np.array(f["o"]) @ Rs + ts)[0] for f in ns["SliderSpacer"]["all_faces"] if f["k"] == "cyl" and abs(f["r"] - 3.0) < 1e-6]
# least distance from the seated cord (circle r1.5 at channel bottom) to the spacer outline (straight sides + R3 ends), plan C
def seg_dist(p, a, b):
    a, b = np.asarray(a), np.asarray(b); t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return float(np.linalg.norm(p - a - t * (b - a)))
# audit CAD-11.1 F2: the R3 corners as arcs over their own spans (between the tangent points of the straight sides,
# bulging away from the outline's centroid), and the cord radius taken off every element the same way.
_ends = [np.asarray(q) for seg in outline for q in seg]
_cent = np.mean(_ends, axis=0)
arcs3 = []
for c in cyl3:
    tp_ = [q for q in _ends if abs(float(np.linalg.norm(q - c)) - 3.0) < 0.01]
    a1_, a2_ = [math.atan2(*(q - c)[::-1]) for q in tp_[:2]]
    sw_ = (a2_ - a1_) % (2 * math.pi)
    mid_ = a1_ + sw_ / 2
    if float((c + 3 * np.array([math.cos(mid_), math.sin(mid_)]) - _cent) @ np.array([math.cos(mid_), math.sin(mid_)])) < 0:
        a1_, sw_ = a2_, 2 * math.pi - sw_
    arcs3.append((np.asarray(c), a1_, sw_, len(tp_)))
check("F2_spacer_R3_arcs_have_two_tangent_points", all(a[3] == 2 for a in arcs3), n=[a[3] for a in arcs3])


def arc_pts(n=3600):
    return np.array([c + 3.0 * np.array([math.cos(a1_ + sw_ * k / n), math.sin(a1_ + sw_ * k / n)])
                     for c, a1_, sw_, _ in arcs3 for k in range(n + 1)])


def arc_dist(p, c, a1_, sw_):
    a = (math.atan2(*(p - c)[::-1]) - a1_) % (2 * math.pi)
    if a <= sw_:
        return abs(float(np.linalg.norm(p - c)) - 3.0)
    return min(float(np.linalg.norm(p - (c + 3.0 * np.array([math.cos(a1_ + t), math.sin(a1_ + t)])))) for t in (0.0, sw_))


def cord_gap(pc_):
    pc_ = np.asarray(pc_)
    d_ = [arc_dist(pc_, c, a1_, sw_) for c, a1_, sw_, _ in arcs3] + [seg_dist(pc_, a_, b_) for a_, b_ in outline]
    return min(d_) - 1.5


def cord_gap_nearest(pc_):
    P = arc_pts(); k = int(np.argmin(np.linalg.norm(P - np.asarray(pc_), axis=1)))
    return P[k]


_AP = arc_pts()
spC_full = np.vstack([np.array(_ends), _AP])


dmin = cord_gap(ax0)
dmin_ns = cord_gap(np.array(seats["no_sliding_seat_CAD09_C"]))
between = {
    "parts_between_plates": {
        "SliderSpacer-1": {"y_B": [spy[0], spy[-1]], "C_x_range": r([spC_full[:, 0].min(), spC_full[:, 0].max()]), "C_z_range": r([spC_full[:, 1].min(), spC_full[:, 1].max()]), "range_note": "full outline: straight sides and the R3 corner arcs (Fillet1, Sketch4) over their spans (audit CAD-11.1 F2: the first version took the straight-side ends only)", "nearest_point_to_seated_cord_C": r(cord_gap_nearest(ax0)), "outline_segments_C": r([[list(a_), list(b_)] for a_, b_ in outline]), "R3_corner_centres_C": r(cyl3),
                           "length_y": 16.2, "source": "SliderSpacer.SLDPRT Boss-Extrude1 D1 16.2 (Sketch4 5.5 x 6.0, Fillet1 R3), "
                           "derived from PlateSliderV3_M stock; CAD-01 Load transform", "screw": "M3x20 Countersunk-1 through its Ø3 hole at C%s" % r(hole_C),
                           "least_gap_to_seated_cord_mm": r(dmin, 3),
                           "least_gap_to_cord_at_no_sliding_seat_CAD09_mm": r(dmin_ns, 3)},
        "3x7.5 Dowel-1/-2 (closer-rod stubs)": {"C": [5.3225, 11.0], "y_B": "10.0 to 2.5 and -10.0 to -2.5 (7.5 long, inward from the outer face)",
                                                "note": "inner ends free, 5.0 mm apart; axis 7.67 mm below the notch bottom (C z 11.0 vs 18.669)"},
        "3x33 Dowel-2 (rear pin)": {"C": [0.0, 0.0], "y_B": "15.5 to -17.5", "note": "19.5 below the seat"},
        "the_5.352_of_the_old_sketch": "no carriage part has a face or axis at |y| 5.352: it was the 2026-11-29 string-sketch kink y "
                                       "at a 5.25 nut face (CAD-02), not a carriage feature",
        "touches_the_string": "nothing: least gap %.3f mm (SliderSpacer) from the cord seated at the channel bottom, %.3f mm at the "
                              "CAD-09 no-sliding seat" % (dmin, dmin_ns),
    },
    "side_load_backing_at_seat_height": {
        "load": "towards y 0 on each hook plate (audit STR-09.2 O3)",
        "SliderSpacer": "compression strut between the two plate inner faces (y +-8.1, gap 0), clamped by M3x20 Countersunk-1 "
                        "(head in _M countersink, thread in V3's M3 tapped hole, D1@Hole Thread2 6.0 deep). Its nearest edge to the "
                        "seat is %.2f mm forward and its lower edge %.2f mm above the channel bottom" % (spC_full[:, 0].min() - ax0[0], spC_full[:, 1].min() - ax0[1]),
        "body_MidPlateV2": "outer faces y +-7.5 (cited: CAD_CHANGES_2026-11-29 step 1, outer face stays at 7.5), 0.6 mm inside the "
                           "carriage plate inner faces; body plates top z_B 23.0 (HANDOFF section 2) = z_C 17.0 with the carriage "
                           "upright (rear pin z 6.0); not re-read here",
        "free_height_of_plate_above_body_top_mm": {"channel_bottom": r(ax0[1] - 17.0, 3), "handoff_seat": r(19.5 - 17.0, 3),
                                                    "no_sliding_seat_CAD09": r(seats["no_sliding_seat_CAD09_C"][1] - 17.0, 3),
                                                    "plate_top_C_z": 26.91},
        "rear_pin": "3x33 Dowel-2 through both plates at C(0,0); 4.3x0 Oblong Slider inner end y +-3.2 (CAD-02 y_extents)",
        "both_sides": "same on +y and -y: the parts listed span both plates symmetrically (gap 0 at y +-8.1 for the spacer)",
        "provenance": "CAD geometry; which of these carries the side load is not computed here",
    },
}

# ---------------------------------------------------------------- nock
nock = {"bolt_modelled": False,
        "evidence": "no bolt or nock component among the 211 components of CAD-01 transforms.json; BoltSpring (A. Handles) is "
                    "hidden; BoltGuide is a body part, y +-3.4 / +-3.9 (CAD-02 y_extents)",
        "ask_Gabriel": "nock width where the string bears and its y position are not in the CAD"}
check("no_bolt_component", not any(("Bolt" in k and k.split("/")[-1].split("-")[0] not in ("BoltGuide", "BoltSpring")) or "Nock" in k or "Arrow" in k for k in TR))

# ---------------------------------------------------------------- right-hand tip clamps
ca = raw["cad11_clamps_a"]; cb = raw["cad11_clamps_b"]; limbf = raw["cad11_limb_faces"]
n1 = np.array([-math.sin(math.radians(40)), math.cos(math.radians(40)), 0.0])
p1, p2 = np.array([-223.9651, -62.9063, 0]), np.array([-227.179, -59.0761, 0])
pend, nend = np.array([-263.8743, -93.1306, 0]), np.array([math.cos(math.radians(40)), math.sin(math.radians(40)), 0.0])  # end-face normal of the limb part: points from the tip towards the root
lf = [f for f in limbf if f["k"] == "plane" and abs(abs(f["n"][0]) - 0.64279) < 1e-4]
check("limb_tip_flats_read", len(lf) == 2 and abs(abs((np.array(lf[0]["p"]) - np.array(lf[1]["p"])) @ n1) - 5.0) < 1e-3)
limbs = {}
for i in (1, 2, 3, 4):
    k = "A. Riser-1/25mm Limb-%d" % i; R, t = pose(k)
    limbs[k] = dict(n=n1 @ R, mid=((p1 + p2) / 2) @ R + t, end=pend @ R + t, nend=nend @ R)
clamp_rows = []
for cn, part in [("A. Cam-1/LimbClamp-1", "LimbClamp"), ("A. Cam-1/LimbClamp-2", "LimbClamp"),
                 ("MirrorA. Cam-3/MirrorLimbClamp-1", "MirrorLimbClamp"), ("MirrorA. Cam-3/MirrorLimbClamp-2", "MirrorLimbClamp")]:
    R, t = pose(cn)
    walls = [f for f in ca[part]["faces"] if f["k"] == "plane" and abs(abs(f["n"][1]) - 1) < 1e-9 and abs(abs(f["p"][1]) - 2.5) < 1e-9]
    endf = [f for f in ca[part]["faces"] if f["k"] == "plane" and abs(f["n"][0] - 1) < 1e-9]
    wp = [np.array(w["p"]) @ R + t for w in walls]
    best = min(limbs, key=lambda k: abs((wp[0] - limbs[k]["mid"]) @ limbs[k]["n"]) + 0.01 * np.linalg.norm(wp[0] - limbs[k]["end"]))
    Lb = limbs[best]
    ms = sorted(float((w - Lb["mid"]) @ Lb["n"]) for w in wp)
    ends = sorted(float((np.array(f["p"]) @ R + t - Lb["end"]) @ Lb["nend"]) for f in endf)
    clamp_rows.append({"clamp": cn, "limb": best, "slot_walls_m_mm": r(ms), "limb_faces_m_mm": [-2.5, 2.5],
                       "wall_minus_face_mm": r([ms[0] + 2.5, ms[1] - 2.5]),
                       "interference_mm": r(max(0.0, 2.5 - ms[1]) + max(0.0, ms[0] + 2.5)),
                       "clearance_mm": r(max(0.0, ms[1] - 2.5) + max(0.0, -2.5 - ms[0])),
                       "clamp_end_past_limb_end_mm": r(-min(ends)),
                       "clamp_span_from_limb_end_towards_root_mm": r(ends),
                       "overlap_volume_mm3_over_20x20_flat": r(20 * 20 * max(0.0, 2.5 - ms[1]), 1)})
mir = {}
for a, b in [("A. Cam-1/LimbClamp-1", "MirrorA. Cam-3/MirrorLimbClamp-1"), ("A. Cam-1/LeftCam-1", "MirrorA. Cam-3/MirrorLeftCam-1"),
             ("A. Riser-1/25mm Limb-1", "A. Riser-1/25mm Limb-3"), ("A. Riser-1/25mm Limb-2", "A. Riser-1/25mm Limb-4")]:
    Ra, ta = pose(a); Rb, tb = pose(b)
    pts = np.array([[0, 0, 0], [20, 0, 0], [0, 10, 0], [0, 0, 10.0]])
    pa = pts @ Ra + ta; pb = (pts * np.array([1, 1, -1])) @ Rb + tb
    mir["%s | %s" % (a.split("/")[-1], b.split("/")[-1])] = {"mirror_plane_y_B": r(float(np.mean((pa[:, 1] + pb[:, 1]) / 2)), 4),
                                                             "xz_deviation_mm": r(float(np.abs(pa[:, [0, 2]] - pb[:, [0, 2]]).max()), 6)}
check("right_clamp_walls_match_auditor", all(abs(x["slot_walls_m_mm"][0] + 2.5906) < 2e-4 and abs(x["slot_walls_m_mm"][1] - 2.4094) < 2e-4
                                               for x in clamp_rows[2:]), rows=[x["slot_walls_m_mm"] for x in clamp_rows])
check("left_clamp_walls_on_limb_faces", all(abs(x["slot_walls_m_mm"][0] + 2.5) < 2e-4 and abs(x["slot_walls_m_mm"][1] - 2.5) < 2e-4 for x in clamp_rows[:2]))
clamps = {
    "parts": {"MirrorLimbClamp": "MirrorStock 'LimbClamp_Mirrored' of LimbClamp (vol 3150.513 both)",
              "MirrorExtLimbClamp": "MirrorStock of ExtLimbClamp (vol 701.455 both)",
              "MirrorLimbClampSpacer": "MirrorStock of LimbClampSpacer (vol 619.761 both)",
              "slot": "LimbClamp Sketch1 D2 5.0 (walls at part y +-2.5), Boss-Extrude1 D1 20.0 long; 0.5 x 45 deg chamfers Chamfer1/2"},
    "mirror_planes_from_SolidWorks_transforms": mir,
    "mirror_note": "derived from the CAD-01 SolidWorks transforms (Load) of the original and mirrored instances, not from the "
                   "mirror features themselves (assemblies not opened in this task): cam side y 0.0000, limbs y -0.0500",
    "rows": clamp_rows,
    "reading": "right side: each MirrorLimbClamp slot is 0.1 mm off its limb along y (2 x 0.05) = 0.0905 across the limb and 0.0422 "
               "along it. One wall is 0.0905 inside the limb face over the 20 x 20 flat, the other 0.0905 clear; the clamp end is 0.0422 "
               "past the limb end. Left side: walls on the faces to 1e-4, end flush. The auditor's figures are confirmed",
    "m_sign": "m along the limb part's flat normal (-sin40, cos40, 0) mapped to B",
}

# ---------------------------------------------------------------- cross-check with CAD-09
# 2026-12-01_asbuilt_2.json was merged (CAD-09, 12:21) after this task's SolidWorks reads (10:13-11:00). Where it gives the
# same quantity it is cited and the two independent reads are compared here; nothing was re-read in SolidWorks.
h9 = AS2["string_seat"]["hook_C"]
pseg = cam["primary_track"]["pitch_curve_for_twin"]["segments_from_fixed_point"]
sk9 = {e["name"]: e for e in AS2["strings"]["Preload"]["primary_Sketch2"]}
cc11 = float(np.linalg.norm(np.array(pseg[0]["center"]) - np.array(pseg[2]["center"])))
cc09 = float(np.linalg.norm(np.array(sk9["Arc6"]["c_B"][:2]) - np.array(sk9["Arc7"]["c_B"][:2])))
str_rows = [{"CAD11_cam_segment": "%s %s" % (s["kind"], ("R%g" % s["radius"]) if s["kind"] == "arc" else ""),
             "CAD11_len_mm": s["len_mm"], "CAD09_string_entity": n, "CAD09_len_mm": round(sk9[n]["length"], 4),
             "CAD09_r": sk9[n].get("r"), "diff_mm": round(abs(s["len_mm"] - sk9[n]["length"]), 4)}
            for n, s in zip(("Arc6", "Line3", "Arc7", "Line4"), pseg[:4])]
check("CAD09_preload_string_sketch_runs_on_the_straight",
      all(x["diff_mm"] < 1e-3 for x in str_rows) and sk9["Arc6"]["r"] == 33.0 and sk9["Arc7"]["r"] == 6.0 and abs(cc11 - cc09) < 1e-3,
      rows=str_rows, R33_R6_centre_distance=[r(cc11), r(cc09)])
arc_d = max(float(np.linalg.norm(np.array(h9["lower_arc"]["centre_C"]) - ax0)),
            float(np.linalg.norm(np.array(h9["upper_arc"]["centre_C"]) - ax1)))
check("CAD09_hook_arcs_and_wall_equal", arc_d < 1e-3 and abs(h9["wall"]["tilt_from_C_z_deg"] - tilt_back) < 1e-2,
      arc_centre_diff_mm=r(arc_d, 5), tilt=[h9["wall"]["tilt_from_C_z_deg"], r(tilt_back, 3)])
cp9 = AS2["carriage_plate"]
check("CAD09_plate_bands_equal", np.allclose(cp9["PlateSliderV3-4"]["y_band"], yV3, atol=1e-4)
      and np.allclose(cp9["PlateSliderV3_M-2"]["y_band"], yM, atol=1e-4))
lc9_key = next(k for k in AS2["string_seat"] if k.startswith("latch_contact"))
lc9 = AS2["string_seat"][lc9_key]; ho9 = AS2["string_seat"]["handoff_C(-2.8, 19.5)"]
check("CAD09_seat_point_readings_agree",
      abs(ho9["along_wall_from_lower_centre_mm"] - seat_vs_channel["handoff_C"]["along_axis_from_bottom_mm"]) < 1e-3
      and abs(lc9["off_axis_toward_wall_mm"] - seat_vs_channel["latch_contact_C"]["off_axis_mm"]) < 0.01
      and abs(SEAT9["no_sliding"]["along_wall_from_lower_centre_mm"] - seat_vs_channel["no_sliding_seat_CAD09_C"]["along_axis_from_bottom_mm"]) < 1e-3
      and seat_vs_channel["no_sliding_seat_CAD09_C"]["off_axis_mm"] < 1e-3)
lt9 = AS2["limb_tip_clamp"]["limbs"]
left9 = {k: {"gaps": [f["gap_to_limb_face_mm"] for f in v["bearing_faces_on_the_limb"]], "clamp_ends_a": v["clamp_ends_a"]}
         for k, v in lt9.items()}
check("CAD09_left_clamps_equal",
      all(g == 0.0 for v in left9.values() for g in v["gaps"]) and all(v["clamp_ends_a"] == [-20.0, 0.0] for v in left9.values())
      and all(x["wall_minus_face_mm"] == [0.0, 0.0] and x["clamp_span_from_limb_end_towards_root_mm"] == [0.0, 20.0]
              for x in clamp_rows[:2]), CAD09=left9)
kr9 = AS2["strings"]["primary_kink_reference"]
cross9 = {
    "why": "2026-12-01_asbuilt_2.json (CAD-09) was merged at 12:21, after this task's part reads (10:13-11:00). Where it gives the "
           "same quantity it is cited; the two reads are independent (different scripts, same part documents) and are compared "
           "here. Nothing was re-read in SolidWorks for this",
    "cam_primary_track_vs_CAD09_Preload_string_sketch": {
        "rows": str_rows, "R33_to_R6_centre_distance_mm": {"CAD11_cam": r(cc11), "CAD09_string_sketch_B": r(cc09)},
        "reading": "the CAD's own Preload primary string (LoadPrimaryString^PX2 Sketch2, CAD-09 strings.Preload) wraps R33, the "
                   "6.879 flat, R6 for 5.018 mm (180 to 132.08 deg) and then runs along a 23.046 straight: the string modelled "
                   "in the CAD follows the straight groove, not the twin's R6 to 61.9 deg"},
    "hook_profile": {"lower_arc_centre_C": {"CAD11": r(ax0), "CAD09": h9["lower_arc"]["centre_C"]},
                     "upper_arc_centre_C": {"CAD11": r(ax1), "CAD09": h9["upper_arc"]["centre_C"]},
                     "wall_lean_deg": {"CAD11": r(tilt_back, 3), "CAD09": h9["wall"]["tilt_from_C_z_deg"]},
                     "max_diff_mm": r(arc_d, 5)},
    "plate_y_bands": {"CAD11": {"V3": r(yV3), "M": r(yM)}, "CAD09": {"V3": cp9["PlateSliderV3-4"]["y_band"],
                                                                     "M": cp9["PlateSliderV3_M-2"]["y_band"]}},
    "seats": {"adopted_from_CAD09": "friction_limit mu %.4f and the no-sliding seat C%s; this task's first text had only the "
                                    "channel-bottom seat ('a forward pull seats the cord at the notch bottom'), which holds "
                                    "below that mu only" % (AS2["string_seat"]["friction_limit"]["mu"], SEAT9["no_sliding"]["string_centre_C"]),
              "handoff_C_along_axis_mm": {"CAD11": seat_vs_channel["handoff_C"]["along_axis_from_bottom_mm"],
                                          "CAD09": ho9["along_wall_from_lower_centre_mm"]},
              "latch_contact": {"CAD11_point_C": seats["latch_contact_C"], "CAD11_source": "handoff_latch_geom_nut_frame.json "
                                "string - pinLower (x sign flipped)", "CAD11_off_axis_mm": seat_vs_channel["latch_contact_C"]["off_axis_mm"],
                                "CAD09_key": lc9_key, "CAD09_off_axis_mm": lc9["off_axis_toward_wall_mm"],
                                "reading": "two twin sources for the latch_contact seat, 0.05 mm apart; both put a Ø3 cord "
                                           "0.75 mm into the hook's front wall"}},
    "left_tip_clamps": {"CAD11_rows": [{k: x[k] for k in ("clamp", "wall_minus_face_mm", "clamp_span_from_limb_end_towards_root_mm")}
                                       for x in clamp_rows[:2]], "CAD09": left9,
                        "reading": "equal: walls on the limb faces, 20 long, flush with the limb end. CAD-09 did not read the "
                                   "right-hand clamps; tip_clamps_right here is the first read of them"},
    "nut_kink_reference": {"CAD09": "strings.primary_kink_reference: D3 1.5 from the NutV2 +y claw vertex at B y %.4f "
                                    "(corner at y 4.9)" % kr9["nut_vertex_B_saved_pose"][1],
                           "CAD11": "hooks.kink_construction.nut_CAD_string_sketch: tangent-line corner at face 3.4 + 1.5 (D3), "
                                    "arc R1.5 centre y 3.5236",
                           "agree": bool(abs(kr9["nut_vertex_B_saved_pose"][1] - 3.4) < 1e-3)},
}

# ---------------------------------------------------------------- assemble
snap = {
    "version": "2026-12-01_cam_grooves_hooks", "task": "CAD-11",
    "provenance": {"geometry": "CAD (sketch entities, feature dimensions, analytic faces of part documents; CAD-01 SolidWorks "
                               "transforms for placement)", "measured_values": 0, "mesh_used": False,
                   "derived": "angles, lengths, C-frame values and gaps are computed from that geometry by build_cad11.py"},
    "source": {"raw": "data/cad_exports/2026-12-01_CAD-11_raw/", "builder": "data/cad_exports/tools/build_cad11.py",
               "read_on": "2026-12-01, MSI, SolidWorks 33.5, part documents opened read-only one at a time and closed unsaved; "
                          "PX2.SLDASM not opened", "cited": ["2026-12-01_asbuilt.json (string_seat, y_extents, full_draw_pose, cam_and_string_z)",
                                                             "2026-12-01_asbuilt_2.json (CAD-09: string_seat friction limit and seats, "
                                                             "hook_C, carriage_plate, limb_tip_clamp, strings; see cross_check_CAD_09)",
                                                             "2026-11-30_v1/transforms.json", "HANDOFF section 2, CAD_CHANGES_2026-11-29"]},
    "units": "mm, deg", "frame": "B for world values; cam frame = LeftCam part x-y; C = carriage frame of HANDOFF section 2",
    "cam": cam, "hooks": hooks, "between_and_behind_hook_plates": between, "nock": nock, "tip_clamps_right": clamps,
    "cross_check_CAD_09": cross9,
    "checks": checks,
}

# ---------------------------------------------------------------- figures
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw_path(ax, path, **kw):
    for sg in path:
        if sg["kind"] == "line":
            ax.plot([sg["start"][0], sg["end"][0]], [sg["start"][1], sg["end"][1]], **kw)
        else:
            a0 = math.radians(sg["a_start_deg"]); sw = math.radians(sg["sweep_deg"])
            tt = np.linspace(a0, a0 + sw, 80)
            ax.plot(sg["centre"][0] + sg["R"] * np.cos(tt), sg["centre"][1] + sg["R"] * np.sin(tt), **kw)
        kw.pop("label", None)


fig, ax = plt.subplots(figsize=(8, 8))
draw_path(ax, prim, color="#1f5fa8", lw=2.2, label="primary groove pitch curve (CompCurve2)")
draw_path(ax, sec, color="#b5651d", lw=2.2, label="cable groove pitch curve (CompCurve1)")
c6 = R6["centre"]; tt = np.radians(np.linspace(61.9, r6_end, 50))
ax.plot(c6[0] + 6 * np.cos(tt), c6[1] + 6 * np.sin(tt), "k--", lw=1.4, label="twin R6 from 132.08 to 61.9 deg (no groove in the part)")
_c5 = np.array(R5["centre"]); _a5 = math.radians(r5_round["cord_seated_end_deg"])
for p, t in [(P_END, "primary groove end"), (prim[-1]["end"], "primary end (axle hub)"), ([3.95403, 19.95649], "cable sweep end (depth 0.33)"),
             (list(_c5 + 5.0 * np.array([math.cos(_a5), math.sin(_a5)])), "cable seated end %.2f deg" % r5_round["cord_seated_end_deg"]),
             (base_cam["primary_fixed_cam"], "primary fixed pt"), (base_cam["secondary_fixed_cam"], "cable fixed pt"),
             ([-30.5815, 11.8253], "R6 ends %.3f deg" % r6_end), (R28["end"] if R28["a_end_deg"] > 50 else R28["start"], "R28 ends %.2f deg" % r28_end)]:
    ax.plot(*p, "o", ms=4, color="k"); ax.annotate(t, p, fontsize=7, xytext=(4, 4), textcoords="offset points")
ax.plot(0, 0, "+", color="k", ms=10); ax.annotate("axle", (0, 0), fontsize=7, xytext=(4, -10), textcoords="offset points")
ax.set_aspect("equal"); ax.grid(alpha=0.3); ax.legend(fontsize=7, loc="lower left")
ax.set_title("LeftCam groove pitch curves, cam frame (mm). Groove 3 x 1.5, R1.49 bottom; cord centre on the curve", fontsize=9)
DOCS.mkdir(parents=True, exist_ok=True)
fig.savefig(DOCS / "cam_grooves_hooks_cam.png", dpi=110, bbox_inches="tight"); plt.close(fig)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 6))
def arc_pts(sgm, n=60):
    c = np.array(sgm["c_C"]); a0 = math.atan2(sgm["p0_C"][1] - c[1], sgm["p0_C"][0] - c[0]); a1e = math.atan2(sgm["p1_C"][1] - c[1], sgm["p1_C"][0] - c[0])
    if np.allclose(sgm["p0_C"], sgm["p1_C"], atol=1e-4):
        tt = np.linspace(0, 2 * math.pi, n)
    elif sgm["ccw"]:
        tt = np.linspace(a0, a0 + (a1e - a0) % (2 * math.pi), n)
    else:
        tt = np.linspace(a0, a0 - (a0 - a1e) % (2 * math.pi), n)
    return np.c_[c[0] + sgm["r"] * np.cos(tt), c[1] + sgm["r"] * np.sin(tt)]


poly_segs = []
for sgm in profile_C:
    pts = np.array([sgm["p0_C"], sgm["p1_C"]]) if sgm["kind"] == "line" else arc_pts(sgm)
    if sgm["kind"] == "arc" and np.allclose(sgm["p0_C"], sgm["p1_C"], atol=1e-4):
        a1.plot(pts[:, 0], pts[:, 1], color="#777", lw=0.8)  # holes
        continue
    a1.plot(pts[:, 0], pts[:, 1], "k-", lw=1.4)
    poly_segs += [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
z0 = ax0[1]
xs_cut = sorted(float(a_[0] + (z0 - a_[1]) * (b_[0] - a_[0]) / (b_[1] - a_[1])) for a_, b_ in poly_segs
                if (a_[1] - z0) * (b_[1] - z0) < 0)
a1.axhline(z0, color="#1f5fa8", lw=0.6, ls=":")
for k, col, ls in [("channel_bottom_C", "#1f5fa8", "-"), ("handoff_C", "#2a9d2a", "-"), ("no_sliding_seat_CAD09_C", "#7b3fa0", "--"),
                   ("latch_contact_C", "#c0392b", "-")]:
    p = np.array(seats[k]); tt = np.linspace(0, 2 * math.pi, 80)
    a1.plot(p[0] + 1.5 * np.cos(tt), p[1] + 1.5 * np.sin(tt), color=col, lw=1.2, ls=ls, label="Ø3 cord at %s %s" % (k, r(p, 3)))
a1.plot(spC_full[:, 0], spC_full[:, 1], ".", color="#888", ms=1, label="SliderSpacer outline points (between plates)")
a1.set_xlim(-14, 12); a1.set_ylim(8, 30); a1.set_aspect("equal"); a1.grid(alpha=0.3); a1.legend(fontsize=7, loc="lower right")
a1.set_title("Hook profile, PlateSliderV3 Sketch1 in carriage frame C (x fwd, z up)", fontsize=9)
# plan section at the channel bottom height: x_C vs y_B
xw0, xw1 = ax0[0] - 1.5 * abs(nfw[0]), ax0[0] + 1.5 * abs(nfw[0])
ivals = [(xs_cut[i], xs_cut[i + 1]) for i in range(0, len(xs_cut) - 1, 2)]
for s_ in (1, -1):
    for xa, xb in ivals:
        a2.fill([xa, xb, xb, xa], [s_ * 8.1, s_ * 8.1, s_ * 10.0, s_ * 10.0], color="#9aa", alpha=0.8)
for s in (1, -1):
    a2.fill([spC_full[:, 0].min(), spC_full[:, 0].max(), spC_full[:, 0].max(), spC_full[:, 0].min()], [-8.1, -8.1, 8.1, 8.1], color="#ddd", alpha=0.6)
xs = ax0[0]
a2.plot([xs, xs], [-10, 10], color="#1f5fa8", lw=3, solid_capstyle="butt", alpha=0.4)
for s in (1, -1):
    c = np.array([xw1, s * 10.0]); turn = math.radians(83)
    tt = np.linspace(math.pi, math.pi - turn, 30) if s > 0 else np.linspace(math.pi, math.pi + turn, 30)
    a2.plot(c[0] + 1.5 * np.cos(tt), c[1] + 1.5 * np.sin(tt), color="#1f5fa8", lw=1.5)
    e = c + 1.5 * np.array([math.cos(tt[-1]), math.sin(tt[-1])]); dvec = np.array([math.sin(turn), s * math.cos(turn)])
    a2.plot([e[0], e[0] + 8 * dvec[0]], [e[1], e[1] + 8 * dvec[1]], color="#1f5fa8", lw=1.5)
    a2.plot(*c, "x", color="k"); a2.annotate("sharp edge y %+.1f, cord arc R1.5" % (s * 10), c, fontsize=7, xytext=(5, -12 * s), textcoords="offset points")
a2.annotate("SliderSpacer y +-8.1 (C x %.2f..%.2f, z %.2f..%.2f)" % (spC_full[:, 0].min(), spC_full[:, 0].max(), spC_full[:, 1].min(), spC_full[:, 1].max()),
            (spC_full[:, 0].min(), 0), fontsize=7)
a2.set_xlim(-6, 14); a2.set_ylim(-14, 14); a2.set_aspect("equal"); a2.grid(alpha=0.3)
a2.set_xlabel("x_C (mm)"); a2.set_ylabel("y_B (mm)")
a2.set_title("Plan section at the channel bottom: plates, Ø3 cord, bend at the outer faces (turn 83 deg drawn, illustrative)", fontsize=9)
fig.savefig(DOCS / "cam_grooves_hooks_hook.png", dpi=110, bbox_inches="tight"); plt.close(fig)

snap["hooks"]["plate_x_C_intervals_at_channel_bottom_height"] = {"z_C": r(z0), "intervals": r(ivals), "source": "Sketch1 profile of PlateSliderV3 cut at z_C of the channel bottom"}
OUT.write_text(json.dumps(snap, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
bad = [k for k, v in checks.items() if not v["pass"]]
print("%d/%d checks pass" % (len(checks) - len(bad), len(checks)))
for k in bad:
    print("FAIL", k, checks[k])
sys.exit(1 if bad else 0)
