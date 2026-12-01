"""STR-14: today's cam and the proposed cams, sized to 0.77 % at full draw, 25 and 30 mm limbs, plus geometry.

Run through ``python -m px2_twin.sims.string_opt.cam_variants report``. Writes
docs/strings/cam_proposal_metrics.json (numbers and the machinable geometry).

Rework 1 (audit STR-14.1):
- F1: every row carries its brace x against the frozen catch seat (x -38.01) and ``valid`` rejects a brace that
  is not CATCH_MARGIN_MM behind it. Variant B of the first submission (primary x1.3) fails it and is kept only
  as a rejected row. The variants are one-track cams: today's primary, a cable circle on the axle.
- F2 / SUP 14:55 (b): the hand force of every row is the cocking value with the string on the hook plates (outer
  face y 10.0, the worse; inner face 8.1 beside it), over the whole travel to the rear stop. Widened rows are
  sized to the first of 517 N and 120 N at E 35 (0.77 % holds by construction: positions do not depend on E I)
  and say which binds, with peak, rear-stop force and hand force at E 30 / 35 / 40.
- F3: each cable track has its dead end drawn: a tangent lead from the track's fixed point to an R8 anchor hub
  with a full-circle groove (today's anchor feature, CAD Cut-Revolve2), checked against the bore of the cable
  layer, the grooved arc and the cable's free span over the whole draw, and placed on the cam body.
- SUP 14:55 (a) and (c): the rear-stop strain is stated beside the full-draw strain; the limb stack widening of
  each row is given against Gabriel's ~4.5 mm.

Rework 2 (audit STR-14.2):
- F1: the cable anchor is placed against the real LeftCam (export mesh 2026-11-30_v1, CAD-11's feature read).
  Today's Cut-Revolve2 boss (R8, full-circle groove, cable layer, centre H1 (-8.1149, 21.3320), hanging from the
  primary lobe, open on the cable face) is kept unchanged and becomes the cable's anchor: the lead runs from the
  circle's fixed point along the tangent through H1, and the cord's end eye goes over the boss as on today's part
  (``cable_anchor_on_boss``). Its Ø6.97 hole stays. Cut-Revolve1 (R6.45 boss in the primary layer, centre H2
  (16.351, -7.859)) stands on today's cable lobe; every concentric cable circle's free span crosses H2, so that
  support cannot stay; the geometry assumes the H2 boss and hole go with the lobe (purpose asked of CAD). A (R17)
  and C (R13) clash with the kept H1 boss (gap -2.18 / 1.82 mm, under the 2.1 mm a Ø2 end mill needs) and are kept
  as rejected rows. The variants are D (R11) and E (R12). The rework-1 anchor (``cable_anchor``, a new R8 hub) is
  kept for the record only.
- F2: a 30 mm row is labelled OUTSIDE the ~4.5 mm allowance (+5.0, 0.5 over), like every other row past it.
"""

from __future__ import annotations

import csv
import json
import math
import struct
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.sections import limb_second_moment
from px2_twin.sims.string_opt import cam_variants as cv

LEAD = -240.0  # polyline start of the cable circles (cam_variants.spec_cable)
# The variants: today's primary (CAD-11 read), a cable circle of radius h on the axle. dLs 0.
CASES = {
    "today": dict(spec=dict(kind="today"), dLs=0.0),
    "A": dict(spec=dict(kind="variant", s_p=1.0, h_s=17.0, h_e=17.0, lead_from=LEAD), dLs=0.0),
    "C": dict(spec=dict(kind="variant", s_p=1.0, h_s=13.0, h_e=13.0, lead_from=LEAD), dLs=0.0),
    "D": dict(spec=dict(kind="variant", s_p=1.0, h_s=11.0, h_e=11.0, lead_from=LEAD), dLs=0.0),
    "E": dict(spec=dict(kind="variant", s_p=1.0, h_s=12.0, h_e=12.0, lead_from=LEAD), dLs=0.0),  # rework 2
    # first submission's B, rejected on the catch (audit STR-14.1 F1); kept as a record
    "B_rejected": dict(spec=dict(kind="variant", s_p=1.3, h_s=13.0, h_e=13.0), dLs=0.0),
}
PROPOSED = ("D", "E")  # rework 2: A and C clash with today's H1 boss (audit STR-14.2 F1); rows kept, rejected
GEOMETRY_CASES = ("A", "C", "D", "E")  # anchor checks for all four, so the rejection is shown in numbers
# the one-track family at 30 mm, to show the trend and where it ends (bore wall, rotation)
FAMILY_H = (9.5, 10.5, 15.0)  # R11 = D, R12 = E, R13 = C, R17 = A
WIDTHS = ((25.0, "stadium"), (30.0, "stadium"))
ANCHOR_HUB_R = 8.0  # today's cable anchor hub (R8, full-circle groove), CAD
ANCHOR_LEAD_MIN = 10.0  # room on the lead for the eye's throat (assumed)
ANCHOR_WALL_DESIGN_MM = 2.5  # the lead is chosen for this wall (check: >= cam_variants.ANCHOR_WALL_MIN_MM)
LOBE_WALL_MM = 2.0  # cable-layer material outside the hub's annular groove (assumed, as the rule above)
WRAP_AT_BRACE = 10.0  # cable wrapped on the circle at brace, fixed point to leaving point (>= 3 mm, valid)
GROOVE_PAST_REAR_STOP = 6.0
FREE_SPAN_CLEAR_MIN = 1.0  # cord-to-cord clearance between the free cable and the hub's eye (assumed)
MESH = cv.REPO / "data" / "cad_exports" / "2026-11-30_v1" / "meshes" / "LeftCam__Default.stl"
MESH_Z_B = 23.278953  # transforms.json, LeftCam Load: z_B = z_part + T_z
# Rework 2 (audit STR-14.2 F1). LeftCam features (CAD-11 json other_grooves, unaudited; holes and boss pieces read
# here on the export mesh, sections at z_part -4.0 .. +4.0, scratch script in the report):
# - H1: Cut-Revolve2, full-circle groove round an R8 boss, cable layer (groove bottom R6.5). At the cable layer it is a
#   separate piece from the cable lobe; it joins the primary lobe at z_part 0. Ø6.97 hole through the whole part.
# - H2: Cut-Revolve1, full-circle groove round an R6.45 boss, primary layer (bottom R4.95). At the primary layer it is
#   a separate piece; it stands on today's cable lobe. Ø6.97 hole through the whole part.
H1_BOSS = dict(centre=(-8.1149, 21.3320), r=8.0, groove_bottom_r=6.5, hole_r=3.487)
H2_BOSS = dict(centre=(16.351, -7.859), r=6.45, groove_bottom_r=4.95, hole_r=3.487)
SLOT_MIN_MM = 2.1  # AUDIT_STANDARD E: Ø2 mm smallest end mill, inside corners >= R1.05, so an air gap >= 2.1 mm
EYE_LEG_CLEAR_MM = 1.0  # cord-surface clearance of the eye's legs to the disc's ungrooved rim (assumed)
STOW_CSV = Path(r"C:\Users\gabri\OneDrive\PX2\Handoff_2026-11-29\data\stow_path_frozen_design.csv")


def _job(args):
    name, case, width, mode = args
    cad = load_snapshot()
    base = load_preset(cv.PRESET)
    t = time.time()
    r = cv.size_strain(case["spec"], base, cad, width, mode, case["dLs"], hand=True)
    r["runtime_s"] = time.time() - t
    r["valid"], r["reject"] = cv.valid(r) if r.get("ok") else (False, r.get("error"))
    r["case"] = name
    return r


def _build_job(_):
    """Today's build as it stands (20 mm ripped, scaled_25mm, +20 / 0, 1.0 %), the reference row."""
    cad = load_snapshot()
    base = load_preset(cv.PRESET)
    r = cv.solve(dict(kind="today"), base, cad, 20.0, "scaled_25mm", 20.0, 0.0, hand=True)
    r["case"] = "today_build_1pct"
    r["valid"], r["reject"] = cv.valid(r)
    return r


def width_for_I(i_need: float) -> float:
    lo, hi = 5.0, 200.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if limb_second_moment(mid, 5.0, "stadium") < i_need:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def width_for(peak_n: float, width: float, target: float = cv.PEAK_NOMINAL_N) -> float:
    """Stadium width whose I gives `target` N where `width` gives `peak_n` (forces scale with E*I)."""
    return width_for_I(limb_second_moment(width, 5.0, "stadium") * target / peak_n)


def stack_label(width: float) -> dict:
    grow = width - cv.STOCK_WIDTH_MM
    if grow <= 0:
        lab = "no widening"
    elif grow <= cv.STACK_ALLOWANCE_MM + 1e-9:
        lab = "within Gabriel's ~4.5 mm"
    else:  # rework 2 (audit STR-14.2 F2): 30 mm included, SUP 14:55 (c)
        lab = f"OUTSIDE his allowance: +{grow:.1f} mm per limb against ~4.5 ({grow - cv.STACK_ALLOWANCE_MM:.1f} mm over)"
        if width <= 30.0 + 1e-9:
            lab += "; 30 mm asked for by name"
    return dict(widening_per_limb_mm=grow, label=lab)


def widened(r: dict) -> dict:
    """The 30 mm row widened (stadium, exact E I scaling) to the first of 517 N peak and 120 N hand at E 35."""
    k_peak = cv.PEAK_NOMINAL_N / r["peak_N"]
    k_hand = cv.HAND_TARGET_N / r["hand_N"]
    k = min(k_peak, k_hand)
    i30 = limb_second_moment(r["width"], 5.0, "stadium")
    w = width_for_I(i30 * k)
    binds = "hand force 120 N (hooks, outer face)" if k_hand < k_peak else "peak 517 N"
    inner = r[f"hooks_{cv.HOOK_KINK_Y[1]:g}"]
    out = dict(width_mm=w, scale_EI=k, binds=binds, other_cap_at_E35=(
        dict(peak_N=r["peak_N"] * k) if k_hand < k_peak else dict(hand_N=r["hand_N"] * k)),
        strain_total_full_pct=r["strain_total_full"], strain_rear_stop_pct=r["ov_strain_total"],
        stack=stack_label(w), at_E={})
    for e in cv.E_RANGE:
        f = k * e / 35.0
        out["at_E"][str(e)] = dict(
            peak_N=r["peak_N"] * f, dU_J=r["dU_J"] * f, latched_N=(r["latched_N"] or 0.0) * f,
            hand_hooks_N=r["hand_N"] * f, hand_hooks_inner_N=inner["hand_peak_N"] * f,
            rear_stop_N=(r["ov_peak_N"] or float("nan")) * f, Ts_full_N=r["Ts_full_N"] * f,
            Ts_rear_stop_N=(r["Ts_ov_max_N"] or float("nan")) * f,
            over_600_at_rear_stop=bool((r["ov_peak_N"] or 0.0) * f > cv.PEAK_OVERLOAD_N))
    return out


# ---------------------------------------------------------------------------------------------- the cam body
def _mesh_section(z_b: float) -> np.ndarray:
    """Segments of the LeftCam mesh (export 2026-11-30_v1, part frame = cam frame) cut at z_B."""
    b = MESH.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    v = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))["v"]
    v = v.astype(float)
    z0 = z_b - MESH_Z_B
    out = []
    for tri in v:
        d = tri[:, 2] - z0
        pts = []
        for i in range(3):
            j = (i + 1) % 3
            if (d[i] < 0) != (d[j] < 0):
                f = d[i] / (d[i] - d[j])
                pts.append(tri[i, :2] + f * (tri[j, :2] - tri[i, :2]))
        if len(pts) == 2:
            out.append(pts)
    return np.array(out)


def _ray_dist(p0, u, c) -> float:
    """Distance from point c to the ray p0 + t u, t >= 0."""
    d = np.asarray(c, float) - np.asarray(p0, float)
    t = max(0.0, float(d @ np.asarray(u, float)))
    return float(np.hypot(*(d - t * np.asarray(u, float))))


def cable_anchor(R: float, a_fix: float, a_end: float, states, bore_measured: float | None = None) -> dict:
    """Dead end of a cable circle R (about the axle) whose groove runs CCW from a_fix to a_end (deg, cam frame):
    a straight lead tangent at the fixed point, backwards, to an R8 hub (full-circle groove, today's feature).
    The lead is the shortest (>= ANCHOR_LEAD_MIN, 0.5 mm steps) that keeps ANCHOR_WALL_DESIGN_MM between the
    hub's eye and the bore of the cable layer (the auditor's R 5.983, the larger of the two reads).

    The cable layer of today's part is a lobe on the cable side only (cut back to about R 6-7 elsewhere; the
    primary layer above is the opposite lobe). The proposal re-cuts it: the disc of the circle (rim = pitch,
    groove 3.0 x 1.5 as today) and a lobe round the hub: the hull of the disc and a circle of radius
    rh + 1.5 + LOBE_WALL_MM about the hub, with the full-circle groove (the eye's channel) inside it and the lead
    groove on its edge. That is today's anchor feature moved."""
    rh = ANCHOR_HUB_R
    n = np.array([math.cos(math.radians(a_fix)), math.sin(math.radians(a_fix))])
    d = np.array([math.sin(math.radians(a_fix)), -math.cos(math.radians(a_fix))])  # backwards along the track
    bore = cv.CABLE_LAYER_BORE_R
    need = bore + ANCHOR_WALL_DESIGN_MM + rh + cv.CORD_R
    L = ANCHOR_LEAD_MIN
    while math.hypot(R - rh, L) < need - 1e-9:
        L += 0.5
    p_fix = R * n
    p_hub_t = p_fix + L * d
    c_hub = (R - rh) * n + L * d
    D = float(np.hypot(*c_hub))
    # clearance between the hub's eye (cord outer at rh + 1.5) and the cord on the grooved arc
    arc = np.radians(np.linspace(a_fix, a_end, 400))
    arc_pts = np.c_[R * np.cos(arc), R * np.sin(arc)]
    arc_gap = float(np.hypot(*(arc_pts - c_hub).T).min() - rh - 2 * cv.CORD_R)
    # free span over the whole draw: every state's leaving point and cable direction (cam frame)
    span_min = min(_ray_dist(p, u, c_hub) for p, u in states)
    span_gap = span_min - rh - 2 * cv.CORD_R
    r_lobe = rh + cv.CORD_R + LOBE_WALL_MM
    lobe_gap = span_min - r_lobe - cv.CORD_R  # free cable surface to the lobe's outline round the hub
    groove_wall = R - cv.GROOVE_DEPTH - bore
    rmax = D + r_lobe
    return dict(
        lead=dict(type="line", p0=[round(v, 4) for v in p_fix], p1=[round(v, 4) for v in p_hub_t], length=round(L, 3),
                  note="tangent to the circle at the fixed point and to the hub; the cord's end eye throat sits on it"),
        hub=dict(type="circle", centre=[round(v, 4) for v in c_hub], r=rh, groove="full circle, 3.0 x 1.5 as the track "
                 "(today's anchor hub feature, Cut-Revolve2)", centre_from_axle_mm=round(D, 3),
                 eye_wraps="CCW about the hub going toward the post, the same sense as on the circle (no reverse bend)"),
        checks=dict(
            bore_R_assumed=bore,
            wall_bore_to_track_groove_mm=round(groove_wall, 3),
            wall_bore_to_hub_eye_mm=round(D - rh - cv.CORD_R - bore, 3),
            bore_R_measured_mesh=None if bore_measured is None else round(bore_measured, 3),
            wall_on_measured_bore_track_hub_mm=None if bore_measured is None else [
                round(R - cv.GROOVE_DEPTH - bore_measured, 3), round(D - rh - cv.CORD_R - bore_measured, 3)],
            hub_eye_to_grooved_arc_cord_gap_mm=round(arc_gap, 3),
            hub_eye_to_free_cable_gap_mm=round(span_gap, 3),
            lobe_outline_r_about_hub_mm=r_lobe,
            lobe_to_free_cable_gap_mm=round(lobe_gap, 3),
            outer_radius_of_lobe_from_axle_mm=round(rmax, 3),
            ok=bool(groove_wall >= cv.ANCHOR_WALL_MIN_MM - 1e-9 and D - rh - cv.CORD_R - bore >= cv.ANCHOR_WALL_MIN_MM - 1e-9
                    and arc_gap >= 0.0 and span_gap >= FREE_SPAN_CLEAR_MIN and lobe_gap >= FREE_SPAN_CLEAR_MIN),
        ),
    )


def _seg_dist(p, q, c) -> float:
    """Distance from point c to the segment p-q."""
    p, q, c = (np.asarray(v, float) for v in (p, q, c))
    d = q - p
    t = float(np.clip((c - p) @ d / (d @ d), 0.0, 1.0))
    return float(np.hypot(*(p + t * d - c)))


def cable_anchor_on_boss(R: float, a_lead: float, s_lo: float, s_hi: float, s_end_max: float, states,
                         bore_measured: float | None = None) -> dict:
    """Rework 2 (audit STR-14.2 F1): the cable circle R (about the axle, groove CCW from its fixed point) anchored on
    today's Cut-Revolve2 boss at H1, unchanged.

    The cord's end eye goes over the boss (full-circle groove, open on the cable face: fitted axially, as on today's
    part). Under tension the eye is symmetric about the standing part, so the standing part points at the boss
    centre: the lead is the tangent to the circle that passes through H1, with H1 behind the fixed point. That sets
    the fixed point (a_fix). The eye's legs leave the boss's pitch circle (R8) tangentially and meet at the throat on
    the lead; the throat may sit no further from H1 than the distance at which the leg nearer the axle keeps
    EYE_LEG_CLEAR_MM to the disc's ungrooved rim. `a_lead` and s (arc length from a_lead) are the solver polyline's.

    Checks, each against the real part: the boss-to-disc air gap (>= SLOT_MIN_MM, Ø2 end mill), the cable wrapped on
    the circle at brace (>= 3 mm, the track rule of `valid`), the free cable against the boss and the eye over every
    solved state, the walls from the bore, and where the free cable passes H2 (Cut-Revolve1's boss stands on today's
    cable lobe there)."""
    h1 = np.array(H1_BOSS["centre"], float)
    h2 = np.array(H2_BOSS["centre"], float)
    rb, bore, cord = H1_BOSS["r"], cv.CABLE_LAYER_BORE_R, cv.CORD_R
    d1 = float(np.hypot(*h1))
    th1 = math.degrees(math.atan2(h1[1], h1[0]))
    a_fix = th1 + math.degrees(math.acos(R / d1))  # tangent at a_fix passes through H1; H1 lies behind (CW side)
    a_lo = a_lead + math.degrees(s_lo / R)
    while a_fix > a_lo:
        a_fix -= 360.0
    while a_fix + 360.0 < a_lo:
        a_fix += 360.0
    s_fix = math.radians(a_fix - a_lead) * R
    s_end = min(s_end_max, s_hi + GROOVE_PAST_REAR_STOP)
    a_end = a_lead + math.degrees(s_end / R)
    n = np.array([math.cos(math.radians(a_fix)), math.sin(math.radians(a_fix))])
    back = np.array([math.sin(math.radians(a_fix)), -math.cos(math.radians(a_fix))])  # CW tangent, toward H1
    p_fix = R * n
    L = float((h1 - p_fix) @ back)
    dv = h1 - p_fix
    off_line = float(abs(back[0] * dv[1] - back[1] * dv[0]))
    u = -back  # from H1 toward the fixed point
    # eye: throat at q from H1 on the lead; legs tangent to the R8 pitch circle
    q_ok, legs_at_q = None, None
    for q in np.arange(rb + cord + 0.5, L + 1e-9, 0.05):
        ang = math.acos(rb / q)
        gaps = []
        for sg in (1.0, -1.0):
            c, s_ = math.cos(sg * ang), math.sin(sg * ang)
            v = np.array([c * u[0] - s_ * u[1], s_ * u[0] + c * u[1]])
            gaps.append(_seg_dist(h1 + rb * v, h1 + q * u, np.zeros(2)) - R - cord)
        if min(gaps) >= EYE_LEG_CLEAR_MM:
            q_ok, legs_at_q = float(q), float(min(gaps))
    span_h1 = min(_ray_dist(p, uu, h1) for p, uu in states)
    span_h2 = min(_ray_dist(p, uu, h2) for p, uu in states)
    gap_disc = d1 - rb - R
    groove_wall = R - cv.GROOVE_DEPTH - bore
    wrap_brace = s_lo - s_fix
    checks = dict(
        bore_R_assumed=bore,
        wall_bore_to_track_groove_mm=round(groove_wall, 3),
        bore_R_measured_mesh=None if bore_measured is None else round(bore_measured, 3),
        wall_on_measured_bore_mm=None if bore_measured is None else round(R - cv.GROOVE_DEPTH - bore_measured, 3),
        boss_to_disc_air_gap_mm=round(gap_disc, 3),
        boss_to_disc_gap_min_mm=SLOT_MIN_MM,
        cable_wrapped_at_brace_mm=round(wrap_brace, 3),
        lead_fixed_point_to_boss_centre_mm=round(L, 3),
        lead_line_miss_of_boss_centre_mm=round(off_line, 6),
        eye_throat_max_from_boss_centre_mm=None if q_ok is None else round(q_ok, 2),
        eye_throat_min_from_fixed_point_mm=None if q_ok is None else round(L - q_ok, 2),
        eye_leg_gap_to_disc_at_that_throat_mm=None if legs_at_q is None else round(legs_at_q, 3),
        eye_legs_included_angle_at_that_throat_deg=None if q_ok is None else round(2 * math.degrees(math.asin(rb / q_ok)), 1),
        free_cable_to_boss_outline_gap_mm=round(span_h1 - rb - cord, 3),
        free_cable_to_eye_gap_mm=round(span_h1 - rb - 2 * cord, 3),
        free_cable_centreline_to_H2_centre_min_mm=round(span_h2, 3),
        H2_support_must_go=bool(span_h2 < H2_BOSS["r"] + cord + FREE_SPAN_CLEAR_MIN),
        hole_H1_to_boss_groove_bottom_wall_mm=round(H1_BOSS["groove_bottom_r"] - H1_BOSS["hole_r"], 3),
        outer_radius_of_cable_layer_from_axle_mm=round(max(R, d1 + rb), 3),
    )
    checks["ok"] = bool(gap_disc >= SLOT_MIN_MM - 1e-9 and wrap_brace >= 3.0 and groove_wall >= cv.ANCHOR_WALL_MIN_MM - 1e-9
                        and q_ok is not None and span_h1 - rb - 2 * cord >= FREE_SPAN_CLEAR_MIN)
    reasons = []
    if gap_disc < SLOT_MIN_MM - 1e-9:
        reasons.append(f"disc R{R:g} is {gap_disc:.2f} mm from today's H1 boss (needs >= {SLOT_MIN_MM}: Ø2 end mill)")
    if wrap_brace < 3.0:
        reasons.append(f"only {wrap_brace:.2f} mm wrapped at brace")
    if q_ok is None:
        reasons.append("no eye throat position keeps the legs off the disc")
    checks["reject"] = "; ".join(reasons)
    return dict(
        a_fix=a_fix, a_end=a_end, s_fix=s_fix, s_end=s_end,
        lead=dict(type="line", p0=[round(v, 4) for v in p_fix], p1=[round(v, 4) for v in h1], length=round(L, 3),
                  note="free cord, tangent to the circle at the fixed point, aimed at the boss centre H1; the eye's "
                       "throat sits on it, no further than eye_throat_max_from_boss_centre_mm from H1"),
        hub=dict(type="circle", centre=[round(v, 4) for v in h1], r=rb, centre_from_axle_mm=round(d1, 3),
                 feature="today's Cut-Revolve2 boss, unchanged: R8 outline, full-circle groove 3.0 x 1.5 (bottom R6.5), "
                         "cable layer, joined to the primary lobe at z_part 0, open on the cable face; Ø6.97 hole kept",
                 eye="the cord's end eye is slipped over the boss from the cable face, as on today's part"),
        checks=checks,
    )


def geometry(name: str, case: dict, r: dict, bore_measured: float | None = None) -> dict:
    """Machinable 2D geometry in the cam frame: primary unchanged, cable circle from its fixed point to its groove end,
    the lead and today's H1 boss as the anchor (rework 2)."""
    spec = case["spec"]
    R = spec["h_s"]
    pts, s_cum, _ = cv._chain_to_polyline(cv.spec_cable(spec))
    s_lo, s_hi = r["cab_s"]
    a_lead = spec["lead_from"]
    states = [(np.array(p, float), np.array(u, float)) for p, u in r["cable_states"]]
    anc = cable_anchor_on_boss(R, a_lead, s_lo, s_hi, float(s_cum[-1]), states, bore_measured)
    a_fix, a_end, s_fix, s_end = anc["a_fix"], anc["a_end"], anc["s_fix"], anc["s_end"]

    def at(a):
        return [round(R * math.cos(math.radians(a)), 4), round(R * math.sin(math.radians(a)), 4)]

    def to_b(p, axle, phi):
        a = math.radians(phi)
        return [round(axle[0] + p[0] * math.cos(a) - p[1] * math.sin(a), 3),
                round(axle[1] + p[0] * math.sin(a) + p[1] * math.cos(a), 3)]

    prim = []
    for seg in cv.primary_segments(1.0):
        if seg["type"] == "arc":
            prim.append(dict(type="arc", centre=[round(seg["c"][0], 4), round(seg["c"][1], 4)], r=round(seg["r"], 4),
                             a0_deg=seg["a0"], a1_deg=seg["a1"], direction="CW"))
        else:
            prim.append(dict(type="line", p0=[round(v, 4) for v in seg["p0"]], p1=[round(v, 4) for v in seg["p1"]]))
    lead_len = anc["lead"]["length"]
    return dict(
        frame="cam frame = LeftCam part x-y (origin on the axle; the export mesh is in this frame); pitch curves, "
              "cord centre on the outline (CAD-11 groove 3.0 wide x 1.5 deep, bottom Fillet R1.49)",
        axle_bore="unchanged (cam-frame origin)",
        to_frame_B="B = axle_B + Rot(phi) . p_cam; z unchanged (primary groove z_B 25.51, cable groove z_B 21.29)",
        primary=dict(segments=prim, fixed_point=list(cv.CAD11_PRIMARY["fixed"]),
                     note="today's primary track and its dead end, unchanged (CAD-11 read: groove to 108.264 mm, then "
                          "R10, line 9.386, R4, R7.5 axle hub, open end (0.5638, 7.4788))",
                     string_leaves_between_mm_from_fixed_point=[round(v, 2) for v in r["prim_s"]],
                     margin_to_groove_end_mm=round(cv.CAD11_PRIMARY_GUIDED_MM - r["prim_s"][1], 2)),
        cable=dict(
            track=dict(type="arc", centre=[0.0, 0.0], r=R, a0_deg=round(a_fix, 3), a1_deg=round(a_end, 3),
                       direction="CCW from the fixed point", fixed_point=at(a_fix), groove_end=at(a_end),
                       length=round(math.radians(a_end - a_fix) * R, 3)),
            leaves_between_mm_from_fixed_point=[round(s_lo - s_fix, 2), round(s_hi - s_fix, 2)],
            groove_past_last_leaving_point_mm=round(s_end - s_hi, 2),
            normal_deg_range=[round(v, 2) for v in r["cab_normal_deg"]],
            lead=anc["lead"], anchor_hub=anc["hub"], checks=anc["checks"],
            cable_layer=("the disc of the circle (outline = pitch R, groove 3.0 x 1.5 from the fixed point to the groove "
                         "end, ungrooved rim elsewhere) and today's H1 boss (Cut-Revolve2), unchanged. Everything else "
                         "on the cable layer goes: the R28 track and R5 corner, the R8 corner about (12.8355, -11.4146) "
                         "and the dead end past today's fixed point (line, R10, the R7.5 axle-hub groove to its open end "
                         "(-3.1519, 6.8056)), the lobe with its two pockets, and the lobe's material under H2"),
            keeps=dict(
                H1=("Cut-Revolve2 boss and its Ø6.97 hole at (-8.1149, 21.3320), unchanged; it hangs from the primary "
                    "lobe, which is unchanged, and becomes the cable's anchor"),
                H2=("Cut-Revolve1 boss (R6.45, primary layer) and its Ø6.97 hole at (16.351, -7.859): ASSUMED REMOVED. It "
                    "stands on today's cable lobe, and the free cable of this circle passes "
                    f"{anc['checks']['free_cable_centreline_to_H2_centre_min_mm']:.2f} mm from its centre, so that "
                    "support cannot stay. Its purpose is not in the export or CAD-11's read (request to CAD); if it is "
                    "needed, it must move to where the free cable does not sweep"),
            ),
            pitch_length_post_to_fixed_point_mm=round(r["Ls"] - s_fix, 3),
            pitch_length_post_to_hub_mm=round(r["Ls"] - s_fix + lead_len, 3),
        ),
        at_full_draw_B=dict(axle_B=[round(v, 3) for v in r["full_axle"]], phi_deg=round(r["full_phi"], 3),
                            cable_fixed_point_B=to_b(at(a_fix), r["full_axle"], r["full_phi"]),
                            hub_centre_B=to_b(anc["hub"]["centre"], r["full_axle"], r["full_phi"])),
        at_brace_B=dict(axle_B=[round(v, 3) for v in r["brace_axle"]], phi_deg=round(r["brace_phi"], 3)),
    )


def plate_sweep(brace_xs: dict) -> dict:
    """Audit STR-14.1 appendix 1: the frozen stow plate (snapshot plate_outer_C) along the handoff's frozen stow
    path against a Ø3 string at each brace x (z 25.5). Read-only use of the handoff CSV; diagnostic only."""
    if not STOW_CSV.exists():
        return dict(note=f"{STOW_CSV} not found; not run")
    from shapely.geometry import Point, Polygon

    poly = np.array(load_snapshot().plate_outer_C, float)
    poly = poly[np.r_[True, np.hypot(*np.diff(poly, axis=0).T) > 1e-9]]
    rows = list(csv.DictReader(STOW_CSV.open(encoding="utf-8")))
    res = {}
    for name, bx in brace_xs.items():
        s = Point(bx, 25.5).buffer(1.5, 64)
        clr, hits = 1e9, 0
        for rr in rows:
            th = math.radians(float(rr["tilt_deg"]))
            rot = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
            pg = Polygon(np.array([float(rr["rear_pin_x"]), 6.0]) + poly @ rot.T)
            if abs(float(rr["tilt_deg"])) > 2.0:
                clr = min(clr, pg.distance(s))
                hits += int(pg.intersection(s).area > 0)
        res[name] = dict(brace_x=bx, plate_clearance_mm=round(clr, 3), hits=hits)
    return res


def run(procs: int):
    t = time.time()
    jobs = [(n, c, w, m) for n, c in CASES.items() for (w, m) in WIDTHS]
    jobs += [(f"family_h{h:g}", dict(spec=dict(kind="variant", s_p=1.0, h_s=h, h_e=h, lead_from=LEAD), dLs=0.0),
              30.0, "stadium") for h in FAMILY_H]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        rows = list(ex.map(_job, jobs)) + list(ex.map(_build_job, [0]))
    cab = _mesh_section(21.29)
    bore_meas = float(np.hypot(cab[:, :, 0], cab[:, :, 1]).min())  # LeftCam bore at the cable groove's z
    res = dict(note="STR-14 rework 1. Every force, energy and strain is simulated (draw_force 1.3.0, whole system at "
                    "every position); E assumed 35 GPa, forces and energies scale with E (x 30/35, x 40/35). Strings "
                    "sized so that the full-draw strain (CAD Load kink y 3.5236), bending + membrane, is 0.77 %. Hand "
                    "force: the cocking value, string on the hook plates (kink y 10.0 outer, 8.1 inner), whole travel "
                    "to the rear stop, carriage_statics with preset asbuilt_2026_12_01 (grip R 216.77, assumed).",
               cases={k: v["spec"] | dict(dLs=v["dLs"]) for k, v in CASES.items()},
               constants=dict(catch_seat_x_B=cv.CATCH_SEAT_X_B, catch_margin_mm=cv.CATCH_MARGIN_MM,
                              hook_kink_y=list(cv.HOOK_KINK_Y), cable_layer_bore_R=cv.CABLE_LAYER_BORE_R,
                              anchor_wall_min_mm=cv.ANCHOR_WALL_MIN_MM, anchor_hub_r=ANCHOR_HUB_R,
                              wrap_at_brace_mm=WRAP_AT_BRACE, stack_allowance_mm=cv.STACK_ALLOWANCE_MM,
                              brace_T_min_N_at_E30=cv.BRACE_T_MIN_N, rot_limit_deg=cv.CAM_ROT_LIMIT_DEG),
               rows=[], widened={}, geometry={})
    for r in rows:
        if r.get("ok"):
            inner = r.get(f"hooks_{cv.HOOK_KINK_Y[1]:g}", {})
            r["E_scaled"] = {str(e): dict(
                peak_N=r["peak_N"] * e / 35, dU_J=r["dU_J"] * e / 35, latched_N=(r["latched_N"] or 0) * e / 35,
                hand_N=r.get("hand_N", float("nan")) * e / 35,
                hand_inner_N=inner.get("hand_peak_N", float("nan")) * e / 35,
                rear_stop_N=(r["ov_peak_N"] or float("nan")) * e / 35, Ts_full_N=r["Ts_full_N"] * e / 35)
                for e in cv.E_RANGE}
            r["stack"] = stack_label(r["width"])
        # the draw curve [draw mm, hook N, Tp, Ts, phi, strain %] at E 35 stays in the row
        cs = r.pop("cable_states", None)
        if r.get("case") in GEOMETRY_CASES and r.get("width") == 30.0 and r.get("ok"):
            r["_states"] = cs
        res["rows"].append(r)
    for r in res["rows"]:
        if r.get("ok") and r.get("width") == 30.0 and r["case"] in ("today", *GEOMETRY_CASES, "B_rejected"):
            res["widened"][r["case"]] = widened(r)
        if r.get("ok") and r.get("width") == 30.0 and r["case"] in GEOMETRY_CASES:
            r["cable_states"] = r.pop("_states")
            res["geometry"][r["case"]] = geometry(r["case"], CASES[r["case"]], r, bore_meas)
            r.pop("cable_states")
    res["catch_plate_sweep"] = plate_sweep({r["case"]: r["brace_x"] for r in res["rows"]
                                            if r.get("ok") and r.get("width") == 30.0 and "brace_x" in r})
    for r in res["rows"]:  # rework 2: the anchor against the real part (positions, so every width alike)
        g = res["geometry"].get(r.get("case"))
        if g is not None:
            r["anchor_ok"], r["anchor_reject"] = g["cable"]["checks"]["ok"], g["cable"]["checks"]["reject"]
    res["proposed"] = list(PROPOSED)
    (cv.OUT_DIR / "cam_proposal_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    figure(res)
    print(f"report: {len(rows)} rows, {time.time() - t:.0f} s")
    for r in res["rows"]:
        if r.get("ok"):
            print(r["case"], r["width"], round(r["peak_N"], 1), round(r["dU_J"], 2), round(r["fill"], 4),
                  round(r["strain_total_full"], 4), round(r.get("hand_N", float("nan")), 1), round(r["brace_x"], 2),
                  r["valid"], r["reject"])
        else:
            print(r.get("case"), r.get("width"), "FAIL", r.get("error"))
    for k, w in res["widened"].items():
        print("widened", k, round(w["width_mm"], 2), w["binds"], round(w["at_E"]["35.0"]["dU_J"], 2), w["stack"]["label"])
    for k, g in res["geometry"].items():
        print("anchor", k, g["cable"]["lead"]["length"], g["cable"]["checks"])
    print(res["catch_plate_sweep"])


# reference categorical palette, slots 1-4 in order (dataviz skill references/palette.md; documented to pass the
# adjacent-pair CVD and normal-vision gates in light mode). Text stays in text inks; slots 2-4 sit under 3:1 on
# white, so every line also carries a direct label and the doc has the tables.
FIG_SERIES = (("D", 30.0, "D, cable R11, 30 mm, 0.77 %", "#257de0", 0),
              ("E", 30.0, "E, cable R12, 30 mm, 0.77 %", "#f47230", 0),
              ("today", 30.0, "today's cam, 30 mm, 0.77 % (slack at brace)", "#00b894", -9),
              ("today_build_1pct", 20.0, "today's build, 20 mm, 1.0 % (reference)", "#f2a600", 9))


def figure(res: dict, path: Path | None = None) -> Path:
    """Hook force against draw (E 35, simulated) and the same curves divided by their peak and stroke."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path = path or (cv.OUT_DIR / "cam_proposal_curves.png")
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.0), dpi=130)
    for ax in axs:
        ax.grid(True, color=grid, linewidth=0.8, linestyle="-")
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(ink2)
        ax.tick_params(colors=ink2, labelsize=9)
    for case, width, label, col, dy in FIG_SERIES:
        r = next(x for x in res["rows"] if x.get("case") == case and x.get("width") == width and x.get("ok"))
        c = np.array(r["curve"], float)
        x, f = c[:, 0], c[:, 1]
        axs[0].plot(x, f, color=col, linewidth=2.0, solid_capstyle="round", label=label)
        axs[0].plot(x[-1], f[-1], "o", ms=7, color=col, mec="white", mew=2.0)
        axs[0].annotate(f"{case if case != 'today_build_1pct' else 'build'}  {f[-1]:.0f} N, {r['dU_J']:.1f} J",
                        (x[-1], f[-1]), xytext=(6, dy), textcoords="offset points", va="center", fontsize=8.5,
                        color=ink)
        axs[1].plot(x / x[-1], f / f.max(), color=col, linewidth=2.0, solid_capstyle="round",
                    label=f"{label}: fill {r['fill']:.3f}")
    axs[0].set_xlabel("draw from brace, mm", color=ink2)
    axs[0].set_ylabel("hook force at E 35, N (simulated)", color=ink2)
    axs[0].set_title("Hook force over the draw", color=ink, fontsize=11, loc="left")
    axs[0].set_xlim(0, 175)
    axs[1].set_xlabel("draw / stroke", color=ink2)
    axs[1].set_ylabel("hook force / peak", color=ink2)
    axs[1].set_title("Same curves, normalised (fill = mean / peak)", color=ink, fontsize=11, loc="left")
    axs[1].legend(loc="upper left", fontsize=8.5, frameon=False, labelcolor=ink)
    fig.suptitle("STR-14 cam proposal: strings sized to 0.77 % at full draw (CAD Load kink); simulated, E 35 assumed",
                 color=ink, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def _conv_job(args):
    """One variant at 30 mm, at its sized strings, with every solver step divided by k (audit standard D)."""
    name, k = args
    m = json.loads((cv.OUT_DIR / "cam_proposal_metrics.json").read_text(encoding="utf-8"))
    r0 = next(r for r in m["rows"] if r.get("case") == name and r.get("width") == 30.0)
    base = load_preset(cv.PRESET)
    sv = base.solver
    sv.draw_step_mm, sv.elastica_rk4_steps = sv.draw_step_mm / k, sv.elastica_rk4_steps * k
    sv.cam_polyline_step_mm, sv.carriage_samples = sv.cam_polyline_step_mm / k, sv.carriage_samples * k
    t = time.time()
    r = cv.solve(r0["spec"], base, load_snapshot(), 30.0, "stadium", r0["dLp"], r0["dLs"], hand=True)
    inner = r[f"hooks_{cv.HOOK_KINK_Y[1]:g}"]
    return dict(case=name, k=k, draw_step_mm=sv.draw_step_mm, rk4=sv.elastica_rk4_steps,
                polyline_step_mm=sv.cam_polyline_step_mm, carriage_samples=sv.carriage_samples,
                peak_N=r["peak_N"], dU_J=r["dU_J"], strain_total_full=r["strain_total_full"], brace_Tp=r["brace_Tp"],
                brace_Ts=r["brace_Ts"], brace_x=r["brace_x"], hand_N=r["hand_N"], hand_inner_N=inner["hand_peak_N"],
                rear_stop_N=r["ov_peak_N"], strain_rear_stop=r["ov_strain_total"], W_minus_dU=r["W_minus_dU"],
                runtime_s=time.time() - t)


def convergence(procs: int):
    """Writes docs/strings/cam_proposal_convergence.json: the proposed variants at 30 mm, steps / 1, 2, 4."""
    jobs = [(n, k) for k in (1, 2, 4) for n in PROPOSED]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        rows = list(ex.map(_conv_job, jobs))
    (cv.OUT_DIR / "cam_proposal_convergence.json").write_text(json.dumps(dict(
        note="STR-14 rework 1, audit standard D: every solver step divided by k = 1, 2, 4 (draw step, RK4 steps, "
             "cam polyline step, carriage samples) at the sized strings of cam_proposal_metrics.json. simulated, "
             "E 35 assumed.", rows=rows), indent=1), encoding="utf-8", newline="\n")
    for r in rows:
        print(r["case"], r["k"], " ".join(f"{k}={r[k]:.5f}" for k in ("peak_N", "dU_J", "brace_Tp", "brace_x",
                                                                         "hand_N", "hand_inner_N", "rear_stop_N")))

