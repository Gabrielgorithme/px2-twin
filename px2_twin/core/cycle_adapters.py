"""Adapters from each existing sim to the cycle timeline contract, and the composition.

One adapter per sim (``adapt_<sim>``). Each reads that sim's output dict (as stored in
``TwinResult.sims``) and returns native tracks. Nothing here reruns or edits a sim: building a
timeline cannot change a sim result. ``CycleModel`` composes the tracks into the nine phases
of ``px2_twin.core.cycle`` and samples any u in [0, 1].

Composition rules are listed in ``docs/core/cycle_contract.md`` section 4.
"""

from __future__ import annotations

import bisect
import math
from dataclasses import dataclass, field
from typing import Any, Callable

from px2_twin.core.cycle import (
    AXIS_XY,
    AXIS_XZ,
    CONTRACT_VERSION,
    PHASES,
    Contact,
    CycleEvent,
    CycleSample,
    CycleTimeline,
    Force,
    LineContact,
    Missing,
    PartInfo,
    PointResult,
    RigidPose,
    Scalar,
    Seam,
    Segment,
    Shape,
    provenance_of,
)
from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.core.string_seat import Seat, seat, seat_for
from px2_twin.core import bolt_carriage
from px2_twin.core import cycle_smooth as cs_mod
from px2_twin.core import string_handover as SH

# ---------------------------------------------------------------------------
# Interpolation on native tracks
# ---------------------------------------------------------------------------


def _lerp_val(a: Any, b: Any, f: float, key: str = "") -> Any:
    if f == 0.0:
        return a
    if f == 1.0:
        return b
    if a is None or b is None or isinstance(a, (bool, str)) or isinstance(b, (bool, str)):
        return a if f < 0.5 else b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if key.endswith("phi_deg"):
            d = ((b - a + 540.0) % 360.0) - 180.0
            return a + d * f
        return a + (b - a) * f
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b):
        return [_lerp_val(x, y, f, key) for x, y in zip(a, b)]
    return a if f < 0.5 else b


def _lerp_row(a: dict[str, Any], b: dict[str, Any], f: float) -> dict[str, Any]:
    if f == 0.0:
        return a
    if f == 1.0:
        return b
    return {k: _lerp_val(a[k], b.get(k), f, k) for k in a}


@dataclass
class Track:
    """Rows sorted by a strictly or weakly ascending key; linear interpolation between rows."""

    name: str
    keys: list[float]
    rows: list[dict[str, Any]]

    @property
    def lo(self) -> float:
        return self.keys[0]

    @property
    def hi(self) -> float:
        return self.keys[-1]

    def in_range(self, k: float, tol: float = 1e-9) -> bool:
        return self.lo - tol <= k <= self.hi + tol

    def at(self, k: float) -> dict[str, Any]:
        """Row at key k (clamped to the track's range). Exact sim row when k is a native key."""
        if k <= self.keys[0]:
            return self.rows[0]
        if k >= self.keys[-1]:
            return self.rows[-1]
        i = bisect.bisect_right(self.keys, k) - 1
        if self.keys[i] == k:
            return self.rows[i]
        k0, k1 = self.keys[i], self.keys[i + 1]
        f = (k - k0) / (k1 - k0) if k1 != k0 else 0.0
        return _lerp_row(self.rows[i], self.rows[i + 1], f)


def _index_track(name: str, rows: list[dict[str, Any]]) -> Track:
    return Track(name, [float(i) for i in range(len(rows))], rows)


# ---------------------------------------------------------------------------
# One adapter per sim
# ---------------------------------------------------------------------------


def cable_end_past_brace(post: tuple[float, float], axle: tuple[float, float],
                         brace: dict[str, Any]) -> tuple[float, float]:
    """Where the cable leaves its round disc on the cam when the bow is past brace (STRING-RUB), left side, plan view.

    The sims solve this point down to brace only; kept there while the cam goes on with the bow it lay up to 1.1 mm inside
    the groove. Here it is the tangent from the cable's post to the same circle about the cam's axle now: the radius
    is the brace state's own, the side the one the brace point is on. ``brace``: draw_force's brace row. Drawing only."""
    t0, c0 = brace["secondary_tangent_xy"], brace["axle_xy"]
    r = math.dist(t0, c0)
    dx, dy = float(post[0]) - float(axle[0]), float(post[1]) - float(axle[1])
    d = math.hypot(dx, dy)
    if d <= r:
        return float(t0[0]), float(t0[1])
    side = math.copysign(1.0, (post[0] - c0[0]) * (t0[1] - c0[1]) - (post[1] - c0[1]) * (t0[0] - c0[0]))
    a = math.atan2(dy, dx) + side * math.acos(r / d)
    return float(axle[0]) + r * math.cos(a), float(axle[1]) + r * math.sin(a)


@dataclass
class DrawForceTracks:
    by_string: Track  # key = -string_x_B (ascending with draw), brace row first
    brace_x_B: float
    full_draw_string_x_B: float
    cam_primary_local_xy: list[list[float]]
    cam_secondary_local_xy: list[list[float]]
    kink_y_B: float | None = None  # STR-SEAT: where `points` bend (their holder), for the string-shape note
    kink_r_mm: float | None = None
    # TWIN-GAB5: draw_force's over-travel points (string past full draw toward the rear stop), key = -string_x_B;
    # only the limb strain is read from it (the cams and limbs stay drawn at full draw there, as before)
    overtravel: Track | None = None
    stretch: dict[str, Any] | None = None  # STRETCH-ON: draw_force's string_stretch when its strings stretch

    def strings_J(self, tp: float, ts: float) -> float:
        """Elastic energy of the strings above brace at these tensions (0 for strings of fixed length)."""
        if self.stretch is None:
            return 0.0
        from px2_twin.sims.draw_force.stretch import StretchState

        st, b = StretchState.model_validate(self.stretch), self.by_string.rows[0]
        return st.energy_J(tp, ts) - st.energy_J(float(b["Tp_N"]), float(b["Ts_N"]))


def adapt_draw_force(df: dict[str, Any]) -> DrawForceTracks:
    """draw_force: quasi-static draw curve keyed by string position, brace (draw 0) included."""
    b = df["brace"]
    brace_row = {
        "string_x_B": b["x_B"],
        "draw_mm": 0.0,
        "hook_N": 0.0,
        "u_primary": None,  # no hook pin at brace
        **{k: b[k] for k in (
            "Tp_N", "Ts_N", "Fx_N", "Fy_N", "axle_xy", "phi_deg", "sigma_MPa", "strain_pct", "U_J",
            "tip_deg", "primary_tangent_xy", "secondary_tangent_xy", "limb_xy",
        )},
    }
    rows = [brace_row]
    for p in df["points"]:
        rows.append({k: p.get(k) for k in brace_row})
    rows.sort(key=lambda r: -r["string_x_B"])
    keys = [-r["string_x_B"] for r in rows]
    return DrawForceTracks(
        by_string=Track("draw_force", keys, rows),
        brace_x_B=float(b["x_B"]),
        full_draw_string_x_B=float(min(r["string_x_B"] for r in rows)),
        cam_primary_local_xy=df.get("cam_primary_local_xy", []),
        cam_secondary_local_xy=df.get("cam_secondary_local_xy", []),
        kink_y_B=df.get("kink_y_B"), kink_r_mm=df.get("kink_r_mm"),
        overtravel=_overtravel_track(df), stretch=df.get("string_stretch"),
    )


def _overtravel_track(df: dict[str, Any]) -> Track | None:
    pts = [p for p in df.get("overtravel_points") or [] if p.get("strain_pct") is not None]
    if len(pts) < 2:
        return None
    # TWIN-REVIEW-FIX: draw and hook force too, so the curves draw the stretch to the rear stop (cocking peak)
    rows = sorted(({"string_x_B": float(p["string_x_B"]), "strain_pct": float(p["strain_pct"]),
                    "draw_mm": float(p["draw_mm"]), "hook_N": float(p["hook_N"])} for p in pts),
                  key=lambda r: -r["string_x_B"])
    keys = [-r["string_x_B"] for r in rows]
    if any(b <= a for a, b in zip(keys, keys[1:])):
        return None
    return Track("draw_force overtravel", keys, rows)


def _carriage_overtravel_track(cs: dict[str, Any]) -> Track | None:
    """TWIN-REVIEW-FIX: carriage_statics' over-travel points (solved on draw_force's over-travel, string on the hook
    plates), keyed by -string_x_B like the draw_force over-travel track; only the hand force is read from it."""
    pts = cs.get("overtravel_points") or []
    if len(pts) < 2:
        return None
    rows = sorted(({"string_x_B": float(p["string_x_B"]), "hand_N": float(p["hand_N"])} for p in pts),
                  key=lambda r: -r["string_x_B"])
    keys = [-r["string_x_B"] for r in rows]
    if any(b <= a for a, b in zip(keys, keys[1:])):
        return None
    return Track("carriage_statics overtravel", keys, rows)


def adapt_carriage_statics(cs: dict[str, Any]) -> Track:
    """carriage_statics: slot, midarm and hand forces keyed by rear-pin position (key = -xR_B)."""
    rows = sorted(cs["points"], key=lambda r: -r["xR_B"])
    return Track("carriage_statics", [-r["xR_B"] for r in rows], rows)


@dataclass
class StowTracks:
    by_progress: Track  # 0 = catch (upright), 1 = stowed
    catch_rear_pin_x_B: float
    plate_local_with_bridge_C: list[list[float]]


def adapt_stow_kinematics(sk: dict[str, Any]) -> StowTracks:
    """stow_kinematics: carriage path between catch (progress 0) and stowed (progress 1)."""
    rows = sorted(sk["samples"], key=lambda r: r["progress"])
    return StowTracks(
        by_progress=Track("stow_kinematics", [r["progress"] for r in rows], rows),
        catch_rear_pin_x_B=float(sk["catch_rear_pin_x_B"]),
        plate_local_with_bridge_C=sk.get("plate_local_with_bridge_C", []),
    )


@dataclass
class LatchTracks:
    close: Track       # approach + rear_stop frames, by frame index
    pull_away: Track   # rear_stop + pull_away frames
    trigger_pull: Track
    release: Track     # last trigger_pull frame + fire frames
    entry: dict[str, Any]
    pull_end: dict[str, Any]
    fire_end: dict[str, Any]
    F_string_N: float
    geometry: dict[str, Any]
    engagement: dict[str, Any] = field(default_factory=dict)  # TWIN-CHK: latch_contact's corner values at latch


def latch_frame_has_force_info(fr: dict[str, Any]) -> bool:
    """True when a latch_contact frame carries the nut -> sear -> trigger equilibrium.

    latch_contact evaluates it only once its nut is latched (sim.py move_to: ``if lt_spec and
    self.latched``), for the frame it appends after pull_away, and in every trigger_pull frame. A
    frame it did not evaluate holds placeholders: no contact point and 0.0 for the three forces.
    The frame's phase name does not tell the two apart (the first pull_away frames are not
    evaluated), so the data decides.
    """
    return (fr.get("contact_ns_B") is not None or fr.get("contact_st_B") is not None
            or any(float(fr.get(k) or 0.0) != 0.0 for k in ("N_ns_N", "N_st_N", "F_trigger_N")))


def _track_evaluated(track: "Track", c: float) -> bool:
    """Force info at track coordinate c: at a frame, that frame; between two frames, both."""
    n = len(track.rows) - 1
    c = min(float(n), max(0.0, c))
    i, j = int(math.floor(c)), int(math.ceil(c))
    return latch_frame_has_force_info(track.rows[i]) and latch_frame_has_force_info(track.rows[j])


def _bushings_in_c(frames: list[dict[str, Any]]) -> tuple[list[list[list[float]]], float]:
    """Carriage bushing outlines in frame C, and how rigidly they follow the contract's carriage pose.

    latch_contact exports its bushing outlines in B per frame (``bushings_B``). They are taken into
    C from the approach / rear_stop / pull_away frame with the smallest carriage tilt. The second
    value is the largest distance (mm) between a bushing vertex placed with the contract's carriage
    pose and the same vertex in the sim's frame, over all those frames: about the sim's rounding
    (0.001) when the bushings are rigid with the carriage, larger when the sim lets them follow the
    slots separately (cad_baseline).
    """
    fs = [f for f in frames if f.get("phase") in ("approach", "rear_stop", "pull_away") and f.get("bushings_B")]
    if not fs:
        return [], 0.0

    def to_c(f: dict[str, Any]) -> list[list[tuple[float, float]]]:
        rx, rz = f["rear_pin_B"]
        a = math.radians(f["carriage_tilt_deg"])
        ca, sa = math.cos(a), math.sin(a)
        return [[((x - rx) * ca + (z - rz) * sa, -(x - rx) * sa + (z - rz) * ca) for x, z in poly]
                for poly in f["bushings_B"]]

    ref = to_c(min(fs, key=lambda f: abs(f["carriage_tilt_deg"])))
    dev = 0.0
    for f in fs:
        for pa, pb in zip(to_c(f), ref):
            if len(pa) == len(pb):
                dev = max(dev, max(math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(pa, pb)))
    return [[[round(x, 4), round(z, 4)] for x, z in poly] for poly in ref], dev


def adapt_latch_contact(lc: dict[str, Any]) -> LatchTracks:
    """latch_contact: quasi-static frame sequence, split by the sim's own phase labels."""
    frames = lc["frames"]

    def ph(*names: str) -> list[dict[str, Any]]:
        return [f for f in frames if f["phase"] in names]

    close = ph("approach", "rear_stop")
    rear_stop = close[-1]
    pull = [rear_stop, *ph("pull_away")]
    trig = ph("trigger_pull") or [pull[-1]]
    fire = [trig[-1], *ph("fire")]
    geometry = {
        "nut_pivot_B": lc["nut_pivot_B"],
        "sear_pivot_B": lc["sear_pivot_B"],
        "trigger_pivot_B": lc["trigger_pivot_B"],
        "nut_poly_rel_B": lc["nut_poly_rel_B"],
        "sear_poly_rel_B": lc["sear_poly_rel_B"],
        "trigger_poly_rel_B": lc["trigger_poly_rel_B"],
        "slider_poly_C": lc.get("slider_poly_C", []),
        # TWIN-CHK item 8: a forked sear meets the nut on rings that are not its outline (sear_poly_rel_B); None when
        # the sear is one plate (the outline is what the nut meets)
        "sear_vs_nut_rings_rel_B": lc.get("sear_vs_nut_rings_rel_B"),
    }
    geometry["bushings_C"], geometry["bushings_C_max_dev_mm"] = _bushings_in_c(frames)
    return LatchTracks(
        close=_index_track("latch_contact", close),
        pull_away=_index_track("latch_contact", pull),
        trigger_pull=_index_track("latch_contact", trig),
        release=_index_track("latch_contact", fire),
        entry=close[0],
        pull_end=pull[-1],
        fire_end=fire[-1],
        F_string_N=float(lc["F_string_N"]),
        geometry=geometry,
        engagement={k: lc.get(k) for k in ("corner_R1_latch_mm", "corner_measure_R1", "corner_R3_latch_mm",
                                           "corner_R4_mm", "corner_measure_R3_R4")},
    )


def adapt_slider_beam(sb: dict[str, Any]) -> dict[str, Any]:
    """slider_beam: one pose only (the draw position it evaluates). Returned as a point result.

    Everything it resolves except the y profiles (``y_mm``, ``w_mm``, ``q_Nmm``, ``M_Nmm``): the
    loads it took from carriage_statics, the bending of each dowel, and the flank contacts along y.
    D1 is the front pin dowel (load N1), D2 the rear pin dowel (load N2, with the midarm).
    """
    src = "slider_beam"
    vals = {
        "evaluated_draw_mm": Scalar(value=sb["evaluated_draw_mm"], unit="mm", source=src),
        "evaluated_F_N": Scalar(value=sb["evaluated_F_N"], unit="N", source=src),
    }
    for k in ("evaluated_C_N", "evaluated_N1_N", "evaluated_N2_N"):
        if k in sb:
            vals[k] = Scalar(value=sb[k], unit="N", source=src)
    lines: list[LineContact] = []
    for d, pin in (("D1", "front_pin"), ("D2", "rear_pin")):
        dr = sb[d]
        for k, unit in (("total_normal_N", "N"), ("M_max_Nmm", "N*mm"), ("sigma_bend_MPa", "MPa")):
            if k in dr:
                vals[f"{d}_{k}"] = Scalar(value=dr[k], unit=unit, source=src)
        for fl in dr.get("flanks", []):
            lines.append(LineContact(
                id=f"{d}_{fl['name']}", bodies=("carriage", "plates"), on_pin=pin, cad_part=str(fl.get("part", "")),
                y_range_B=(float(fl["flank_y_range"][0]), float(fl["flank_y_range"][1])),
                load_N=float(fl["load_N"]), p_mean_MPa=float(fl["p_mean_MPa"]),
                p_peak_MPa=float(fl["p_peak_MPa"]), p_bore_peak_MPa=float(fl["p_bore_peak_MPa"]), source=src))
    for k, unit in (("worst_flank_peak_MPa", "MPa"), ("worst_bore_peak_MPa", "MPa"), ("worst_bend_MPa", "MPa"),
                    ("midarm_slider_overlap_mm", "mm")):
        if k in sb:
            vals[k] = Scalar(value=sb[k], unit=unit, source=src)
    return {"draw_mm": float(sb["evaluated_draw_mm"]), "values": vals, "line_contacts": lines}


@dataclass
class PerSliderTrack:
    """SLIDE-CHK: slider_beam's per-slider flank values along carriage_statics `points`, keyed like the carriage
    forces (key = -xR_B), so a sample gets them at the same rear-pin x and with the same interpolation."""

    track: Track
    meta: list[dict[str, Any]]
    speed_mps: float
    source: str


PS_FIELDS = ("load_N", "net_N", "p_mean_MPa", "p_peak_MPa")


def adapt_per_slider(sb: dict[str, Any]) -> PerSliderTrack | None:
    """slider_beam.per_slider, path `points` (the carriage_statics list the cycle's carriage forces come from)."""
    ps = sb.get("per_slider")
    path = next((p for p in (ps or {}).get("paths", []) if p["path"] == "points"), None)
    if not path or not path["xR_B"]:
        return None
    meta = [{k: s[k] for k in ("id", "on_pin", "cad_part", "y_range_B", "dowel_d_mm")} for s in path["sliders"]]
    rows = []
    for i, x in enumerate(path["xR_B"]):
        r: dict[str, Any] = {"xR_B": float(x)}
        for s in path["sliders"]:
            for f in PS_FIELDS:
                r[f"{s['id']}|{f}"] = float(s[f][i])
        rows.append(r)
    rows.sort(key=lambda r: -r["xR_B"])
    v = float(ps["speed_mps"])
    src = (f"{ps['source']}: simulated; pv_MPa_mps = p_mean x {v:g} m/s, an assumed cocking speed (not modelled), "
           f"igus W300 dry pv limit {ps['pv_limit_MPa_mps']:g} MPa m/s")
    return PerSliderTrack(Track("slider_beam.per_slider", [-r["xR_B"] for r in rows], rows), meta, v, src)


SHOT_MODES = ("timeline", "dry_fire")


@dataclass
class ShotTracks:
    """shot_dynamics' timeline for the launch and after_shot segments (TWIN-5), keyed by time_s.

    ``launch``: release (t = 0) to the bolt's departure, the samples with time_s <= t_exit (the row's t_exit_ms,
    the last separation). ``after_shot``: the samples after it, to the end of the sim's run. Dry fire: the sim
    stops at the nock's brace crossing, so every sample is launch and after_shot has none.
    ``ring_keys`` (TWIN-RING): when the output carries the run past BAL-03's end (``ringdown`` for the timeline bolt,
    ``dry_fire_ringdown``), its samples, all after BAL-03's audited end, appended to the same track; ``ring`` its
    summary. Empty / None otherwise (as before). DRYFIRE-RING: a dry fire's ring samples also carry
    ``string_tangent_xy_B``, where the string leaves the cam for that nock.
    """

    mode: str
    track: Track
    launch_keys: list[float]
    after_keys: list[float]
    t_exit_s: float
    row: dict[str, Any]
    bolt_gr: float | None
    out: dict[str, Any]
    ring_keys: list[float] = field(default_factory=list)
    ring: dict[str, Any] | None = None


def adapt_shot_dynamics(sd: dict[str, Any], mode: str = "timeline") -> ShotTracks:
    """shot_dynamics: timeline samples as they are (never recomputed), split at the bolt's departure."""
    if mode == "timeline":
        samples = list(sd.get("timeline") or [])
        gr = float(sd["timeline_bolt_gr"])
        row = next((r for r in sd["rows"] if float(r["bolt_gr"]) == gr), None)
        if row is None:
            raise ValueError(f"shot_dynamics has no row for its timeline bolt {gr} gr")
    elif mode == "dry_fire":
        samples = list(sd.get("dry_fire_timeline") or [])
        gr, row = None, sd["dry_fire"]
    else:
        raise ValueError(f"shot must be one of {SHOT_MODES} or None, got {mode!r}")
    if len(samples) < 2:
        raise ValueError(f"shot_dynamics output has no {mode} timeline (a run older than shot_dynamics 1.2.0?)")
    keys = [float(r["time_s"]) for r in samples]
    if any(b <= a for a, b in zip(keys, keys[1:])):
        raise ValueError("shot_dynamics timeline is not strictly ascending in time_s")
    t_exit = float(row["t_exit_ms"]) * 1e-3
    launch_keys, after_keys = [k for k in keys if k <= t_exit], [k for k in keys if k > t_exit]
    ring = sd.get("dry_fire_ringdown" if mode == "dry_fire" else "ringdown")
    ring_keys: list[float] = []
    if ring and ring["samples"]:  # a ring-down with no sample past BAL-03's end adds nothing but its summary
        rs = list(ring["samples"])
        ring_keys = [float(r["time_s"]) for r in rs]
        if not ring_keys or ring_keys[0] <= keys[-1] or any(b <= a for a, b in zip(ring_keys, ring_keys[1:])):
            raise ValueError("shot_dynamics ring-down samples must follow the timeline, strictly ascending in time_s")
        samples, keys = samples + rs, keys + ring_keys
    return ShotTracks(mode=mode, track=Track("shot_dynamics", keys, samples), launch_keys=launch_keys,
                      after_keys=after_keys, t_exit_s=t_exit, row=row, bolt_gr=gr, out=sd, ring_keys=ring_keys,
                      ring=(ring["summary"] if ring else None))


ADAPTERS: dict[str, Callable[[dict[str, Any]], Any]] = {
    "draw_force": adapt_draw_force,
    "carriage_statics": adapt_carriage_statics,
    "stow_kinematics": adapt_stow_kinematics,
    "latch_contact": adapt_latch_contact,
    "slider_beam": adapt_slider_beam,
    "shot_dynamics": adapt_shot_dynamics,
}
REQUIRED_SIMS = ("draw_force", "carriage_statics", "stow_kinematics", "latch_contact")

# ---------------------------------------------------------------------------
# Kinematic closure (same formula and branch as carriage_statics and stow_kinematics)
# ---------------------------------------------------------------------------


def lever_joint(pivot: tuple[float, float], r: float, L: float, q: tuple[float, float]) -> tuple[float, float]:
    """Crank/midarm joint for rear pin q: circle-circle intersection, branch with the smaller z."""
    dx, dz = q[0] - pivot[0], q[1] - pivot[1]
    d = math.hypot(dx, dz)
    a = (r * r - L * L + d * d) / (2.0 * d)
    h = math.sqrt(max(r * r - a * a, 0.0))
    ex, ez = dx / d, dz / d
    nx, nz = -ez, ex
    c1 = (pivot[0] + a * ex + h * nx, pivot[1] + a * ez + h * nz)
    c2 = (pivot[0] + a * ex - h * nx, pivot[1] + a * ez - h * nz)
    return c1 if c1[1] < c2[1] else c2


# ---------------------------------------------------------------------------
# Composition
# ---------------------------------------------------------------------------

# Seams smaller than this are not reported: latch_contact rounds its frames to 0.001 mm / deg.
SEAM_TOL = 1e-3

HOLDER_MAP = {"slider": "carriage", "nut": "nut", "free": "free", "brace": "brace"}

# A carriage tilt above this (deg) while carriage_statics forces are attached gets a per-sample note:
# carriage_statics solves the carriage at tilt 0. latch_contact rounds its tilt to 0.001 deg.
TILT_NOTE_TOL = 1e-3

# A per-sample note is written when draw_force's string force at the contract nock and the string
# force carriage_statics solved with differ by more than this (N).
FORCE_NOTE_TOL = 0.05

# Default u spans. Presentation only: the contract is defined by the native coordinate of each
# segment; u is a convenience scale for a scrubber. Values chosen 2026-12-01 (CORE-04).
DEFAULT_SPANS: list[tuple[str, str, float]] = [
    ("return", "rest", 0.02),
    ("catch", "unstow", 0.10),
    ("draw", "draw", 0.26),
    ("latch", "close", 0.12),
    ("latch", "pull_away", 0.10),
    ("stow", "return_cocked", 0.08),
    ("stow", "tilt", 0.10),
    ("trigger_pull", "trigger_pull", 0.08),
    ("release", "release", 0.04),
    ("launch", "launch", 0.05),
    ("after_shot", "after_shot", 0.05),
]


# TWIN-RING: share of after_shot's u span that after_shot.ring_down takes with a bolt (presentation only, as
# DEFAULT_SPANS). Taken from after_shot alone so that no sample before it moves in u: BAL-03's after_shot (0.4 ms)
# keeps a fifth, the ring-down (~140 ms) the rest
RING_SHARE = 0.8


@dataclass
class _State:
    """What a segment knows at one native coordinate, before assembly into a CycleSample."""

    rear_pin: tuple[float, float]
    tilt_deg: float
    carriage_src: str
    joint: tuple[float, float]
    joint_src: str
    string: tuple[float, float] | None
    string_src: str
    holder: str | None
    latch: dict[str, Any] | None
    cs_row: dict[str, Any] | None = None
    # Whether latch_contact evaluated the trigger-group equilibrium here. None: decide from the frame.
    latch_evaluated: bool | None = None
    # latch_contact bushing outlines (frame B, XZ) at this point; only where its carriage is the one shown.
    bushings_B: list[list[list[float]]] | None = None
    # False when latch_contact names its own (parked) carriage as holder while the contract shows the
    # carriage stowed: the hook contact then has no place on the contract's carriage.
    hooks_placed: bool = True
    # Basis of each group of values (cycle.Basis): the carriage pose, the lever joint, the string
    # nock point and holder, the trigger group. "sim" only where that group's sim solved this point.
    carriage_basis: str = "sim"
    joint_basis: str = "sim"
    string_basis: str = "sim"
    latch_basis: str = "sim"
    extra: dict[str, Scalar] = field(default_factory=dict)
    # TWIN-5: the shot_dynamics timeline row at this point (launch, after_shot), None elsewhere
    shot: dict[str, Any] | None = None
    notes: list[str] = field(default_factory=list)
    missing: list[Missing] = field(default_factory=list)


# TWIN-TRUTH-FIX (docs/trigger_hw/nut_start.py): the nut has no spring. latch_contact cocks right from a nut 28 deg open or
# more; at 27 deg and under the string, coming back with the carriage, closes the nut ahead of itself and is squeezed 2.4 mm
NUT_OPEN_STEP = ("before cocking, by hand: roll the nut fully open (it has no spring). Under about 28 deg open, the string "
                 "closes it on the way back and is crushed (simulated, latch_contact)")


@dataclass
class _Seg:
    meta: Segment
    keys: list[float]  # native coordinates where a sim sample exists
    state: Callable[[float], _State]


def _v3(xz: tuple[float, float] | list[float], y: float = 0.0) -> tuple[float, float, float]:
    return (float(xz[0]), float(y), float(xz[1]))


def _unit(x: float, y: float) -> tuple[float, float] | None:
    m = math.hypot(x, y)
    return (x / m, y / m) if m > 0 else None


def _pv(basis: str, inputs: str = "simulated") -> dict[str, str]:
    """basis and the provenance that goes with it, as keyword arguments."""
    return {"basis": basis, "provenance": provenance_of(basis, inputs)}


HELD_NOTE = "shown outside the window its sim solved: basis held, provenance assumed"


class CycleModel:
    """The cycle timeline for one TwinResult. ``sample(u)`` gives the machine at any u in [0, 1]."""

    def __init__(
        self,
        sims: dict[str, dict[str, Any]],
        design: DesignSpec,
        cad: CadSnapshot,
        preset_name: str = "",
        sim_versions: dict[str, str] | None = None,
        spans: list[tuple[str, str, float]] | None = None,
        input_provenance: dict[str, str] | None = None,
        shot: str | None = None,
        smooth: bool = False,
        gaps: Any = None,
    ) -> None:
        # Provenance in force of the design inputs the adapter itself reads and names in a note
        # (today plates_sliders.mu). Empty = uncalibrated run: the preset's inputs, 'assumed'.
        self.input_provenance = dict(input_provenance or {})
        missing = [s for s in REQUIRED_SIMS if s not in sims]
        if missing:
            raise ValueError(f"cycle timeline needs sims {missing}; run the full DAG")
        self.design = design
        self.cad = cad
        from px2_twin.sims.draw_force.sim import limb_frame_cad  # noqa: PLC0415

        # LIMB-TWIN: the limb frame draw_force solves (TipGrip on root_model 'crown_tpu': axle (10, 7.86) from the
        # s 212 end); the snapshot's limb otherwise
        self.limb_frame = limb_frame_cad(design, cad).limb
        self.preset_name = preset_name or design.name
        self.sim_versions = dict(sim_versions or {})
        self.df = adapt_draw_force(sims["draw_force"])
        self.cs = adapt_carriage_statics(sims["carriage_statics"])
        self.cs_ot = _carriage_overtravel_track(sims["carriage_statics"])  # TWIN-REVIEW-FIX: hand force to the rear stop
        self.sk = adapt_stow_kinematics(sims["stow_kinematics"])
        _skd = sims["stow_kinematics"]  # TWIN-COCK: the front arc and the closer-rod path, for the cushions (smooth)
        self._sk_arc = (tuple(_skd["front_arc_center_B"]), float(_skd["front_arc_radius_mm"]))
        self._sk_closer_path = None  # the closer-rod path as an (n, 2) array, built at the first smooth sample
        self.lc = adapt_latch_contact(sims["latch_contact"])
        _lcd = sims["latch_contact"]
        # STR-HAND: the hand-over table (px2_twin.core.string_handover) a build put on latch_contact, else None
        self.ho = _lcd.get("handover") if isinstance(_lcd, dict) else getattr(_lcd, "handover", None)
        self.sb = adapt_slider_beam(sims["slider_beam"]) if "slider_beam" in sims else None
        self.ps = adapt_per_slider(sims["slider_beam"]) if "slider_beam" in sims else None
        # TWIN-5: shot None keeps launch and after_shot unsimulated (contract 1.1.0 behaviour); "timeline" (the
        # sim's timeline bolt) or "dry_fire" fills them from shot_dynamics' timeline.
        if shot is not None and shot not in SHOT_MODES:
            raise ValueError(f"shot must be one of {SHOT_MODES} or None, got {shot!r}")
        if shot is not None and "shot_dynamics" not in sims:
            raise ValueError("shot mode needs the shot_dynamics sim in the run")
        self.shot = adapt_shot_dynamics(sims["shot_dynamics"], shot) if shot is not None else None
        # TIMELINE-GAPS (px2_twin/twin/timeline_gaps.py, set by the twin service for the smooth answer): the cocking
        # stroke's bow and lever loads to the rear stop and back, the nut and sear on the shot's clock. None = as before.
        self.gaps = gaps if smooth and self.shot is not None else None
        spans = list(spans or DEFAULT_SPANS)
        if self.gaps is not None:
            self.gaps.prepare(self)
            spans = self.gaps.spans(spans)
        self.segs = self._build_segments(self._ring_spans(spans))
        if self.gaps is not None:
            self.gaps.describe(self.segs)
        # TWIN-SMOOTH (opt-in, display only, px2_twin/core/cycle_smooth.py): no jumps between stages, the bolt on the
        # rail before the shot and in flight after it. Needs a shot; off = every sample as before, byte for byte.
        self.smooth = bool(smooth) and self.shot is not None
        self._sm_cache: dict[str, Any] = {}

    @classmethod
    def from_result(cls, res: Any, cad: CadSnapshot | None = None, engine: Any = None,
                    shot: str | None = None, smooth: bool = False, gaps: Any = None) -> "CycleModel":
        """shot: None (default, launch and after_shot not simulated), "timeline" (shot_dynamics' timeline bolt)
        or "dry_fire" (its dry-fire timeline, no bolt)."""
        from px2_twin.core.cad_import import load_snapshot

        if cad is None:
            cad = load_snapshot(res.cad_version)
        versions: dict[str, str] = {}
        if engine is not None:
            versions = {n: s.version for n, s in engine.sims.items() if n in res.sims}
        # A calibrated run (CORE-03) carries the label in force of each item it applied.
        cal_items = (res.summary.get("calibration") or {}).get("items", {})
        inputs = {k: row["provenance"] for k, row in cal_items.items()}
        return cls(res.sims, res.design, cad, preset_name=res.preset_name, sim_versions=versions,
                   input_provenance=inputs, shot=shot, smooth=smooth, gaps=gaps)

    # ---- segments -------------------------------------------------------

    def _ring_spans(self, spans: list[tuple[str, str, float]]) -> list[tuple[str, str, float]]:
        """TWIN-RING: with a ring-down in the shot, the segment after_shot.ring_down is added at the end and takes its
        u from after_shot's own span only (bolt: RING_SHARE of it, BAL-03's after_shot keeps the rest; dry fire: all of
        it, in place of the unsimulated placeholder), so that every segment before it keeps its u exactly. Without one
        the spans are as given."""
        if self.shot is None or not self.shot.ring_keys or any(n == "ring_down" for _, n, _ in spans):
            return list(spans)
        out: list[tuple[str, str, float]] = []
        for p, n, w in spans:
            if (p, n) != ("after_shot", "after_shot"):
                out.append((p, n, w))
            elif self.shot.mode == "dry_fire":
                out.append(("after_shot", "ring_down", w))
            else:
                out += [(p, n, w * (1.0 - RING_SHARE)), ("after_shot", "ring_down", w * RING_SHARE)]
        return out

    def _build_segments(self, spans: list[tuple[str, str, float]]) -> list[_Seg]:
        dsg = self.design
        cg, lv = dsg.carriage, dsg.lever
        piv = (float(lv.pivot_B[0]), float(lv.pivot_B[1]))
        r_c, l_m = lv.crank_radius_mm, lv.midarm_length_mm
        sk, lc, cs = self.sk, self.lc, self.cs
        stowed = sk.by_progress.rows[-1]
        stowed_rp = (stowed["rear_pin_x_B"], stowed["rear_pin_z_B"])
        x_catch = sk.catch_rear_pin_x_B
        x_entry = float(lc.entry["rear_pin_B"][0])
        x_pull_end = float(lc.pull_end["rear_pin_B"][0])
        brace = (self.df.brace_x_B, cg.zs)

        def closure(rp: tuple[float, float]) -> tuple[float, float]:
            return lever_joint(piv, r_c, l_m, (rp[0] + cg.qx, rp[1] + cg.qz))

        def cs_at(x_r: float, st: _State) -> None:
            if cs.in_range(-x_r):
                st.cs_row = cs.at(-x_r)
            else:
                st.missing.append(Missing(
                    item="carriage forces (slot normals, midarm, hand)",
                    reason=f"rear pin x {x_r:.3f} outside carriage_statics range "
                    f"[{-cs.hi:.3f}, {-cs.lo:.3f}]",
                    owner="carriage_statics",
                ))

        def st_stow(row: dict[str, Any], string, string_src, holder, latch, *, basis: str = "sim",
                    string_basis: str = "sim", latch_basis: str = "sim") -> _State:
            pv = _pv(basis)
            src = "stow_kinematics" if basis == "sim" else "stow_kinematics (stowed pose, held)"
            extra = {
                "carriage_to_string_clearance_mm": Scalar(
                    value=row["plate_to_string_clr_mm"], unit="mm",
                    source="stow_kinematics (plate vs string at brace, raw per sample; its catch check "
                    "min_return_clearance_mm only counts |tilt| > 2 deg, where the hooks have not seated)", **pv),
                "front_pin_x_B": Scalar(value=row["front_pin_x_B"], unit="mm", source=src, **pv),
                "front_pin_z_B": Scalar(value=row["front_pin_z_B"], unit="mm", source=src, **pv),
                "closer_rod_x_B": Scalar(value=row["closer_rod_x_B"], unit="mm", source=src, **pv),
                "closer_rod_z_B": Scalar(value=row["closer_rod_z_B"], unit="mm", source=src, **pv),
            }
            return _State(extra=extra,
                rear_pin=(row["rear_pin_x_B"], row["rear_pin_z_B"]), tilt_deg=row["tilt_deg"],
                carriage_src=src, joint=tuple(row["lever_joint_B"]), joint_src=src,
                string=string, string_src=string_src, holder=holder, latch=latch,
                carriage_basis=basis, joint_basis=basis, string_basis=string_basis, latch_basis=latch_basis,
            )

        entry_note = ("nut, sear, trigger: latch_contact's first frame (its start state, nut open at its "
                      f"upper limit), {HELD_NOTE}")
        latched_note = ("nut, sear, trigger, string and the draw_force state at that string x: last "
                        f"latch_contact pull_away frame, {HELD_NOTE}")
        stowed_note = "carriage, lever, midarm: stow_kinematics' stowed pose, " + HELD_NOTE

        def s_rest(_c: float) -> _State:
            st = st_stow(stowed, brace, "draw_force (brace)", "brace", lc.entry, latch_basis="held")
            st.notes.append("rest state: carriage stowed, lever forward, string at brace")
            st.notes.append(entry_note)
            return st

        def s_unstow(c: float) -> _State:
            st = st_stow(sk.by_progress.at(c), brace, "draw_force (brace)", "brace", lc.entry, latch_basis="held")
            st.notes.append(entry_note)
            return st

        def s_draw(x_r: float) -> _State:
            rp = (x_r, cg.zR)
            st = _State(
                rear_pin=rp, tilt_deg=0.0, carriage_src="carriage_statics (slot translation, tilt 0)",
                joint=closure(rp), joint_src="carriage_statics", string=(x_r + cg.hx, cg.zs),
                string_src="carriage_statics (seat = rear pin + carriage.hx, z = carriage.zs)",
                holder="carriage", latch=lc.entry, latch_basis="held", joint_basis="derived",
            )
            st.joint_src = "cycle closure (crank/midarm, same branch as carriage_statics)"
            st.notes.append(entry_note)
            cs_at(x_r, st)
            if st.cs_row is not None:
                st.joint = tuple(st.cs_row["lever_joint_B"])
                st.joint_src, st.joint_basis = "carriage_statics", "sim"
            return st

        def s_latch(track) -> Callable[[float], _State]:
            def f(c: float) -> _State:
                fr = track.at(c)
                rp = tuple(fr["rear_pin_B"])
                st = _State(
                    rear_pin=rp, tilt_deg=fr["carriage_tilt_deg"], carriage_src="latch_contact",
                    joint=closure(rp), joint_src="cycle closure (crank/midarm, same branch as carriage_statics)",
                    string=tuple(fr["string_B"]), string_src="latch_contact",
                    holder=HOLDER_MAP.get(fr["holder"], None), latch=fr, joint_basis="derived",
                    latch_evaluated=_track_evaluated(track, c), bushings_B=fr.get("bushings_B") or None,
                )
                if st.holder == "carriage":
                    cs_at(rp[0], st)
                else:
                    st.notes.append("carriage_statics forces not attached: they assume the string on the hooks, "
                                    f"latch_contact says the string is held by {st.holder}")
                return st
            return f

        def s_return_cocked(x_r: float) -> _State:
            rp = (x_r, cg.zR)
            st = _State(
                rear_pin=rp, tilt_deg=0.0, carriage_src="cycle (straight rear slot z = carriage.zR, tilt 0)",
                joint=closure(rp), joint_src="cycle closure (crank/midarm, same branch as carriage_statics)",
                string=tuple(lc.pull_end["string_B"]), string_src="latch_contact (last pull_away frame, held)",
                holder=HOLDER_MAP.get(lc.pull_end["holder"]), latch=lc.pull_end,
                carriage_basis="adapter", joint_basis="derived", string_basis="held", latch_basis="held",
            )
            st.notes.append("carriage path written by the cycle adapter (straight rear slot, tilt 0): no sim "
                            "computes the unloaded return stroke; basis adapter, provenance assumed. Lever and "
                            "midarm follow it by closure")
            st.notes.append(latched_note)
            st.missing.append(Missing(item="carriage motion and hand force on the return stroke",
                                      reason="no sim computes it; the pose shown is the adapter's straight-slot path",
                                      owner="carriage_statics / stow_kinematics"))
            return st

        def s_tilt(c: float) -> _State:
            st = st_stow(sk.by_progress.at(c), tuple(lc.pull_end["string_B"]),
                         "latch_contact (last pull_away frame, held)", HOLDER_MAP.get(lc.pull_end["holder"]),
                         lc.pull_end, string_basis="held", latch_basis="held")
            st.notes.append(latched_note)
            return st

        def s_trig(track) -> Callable[[float], _State]:
            def f(c: float) -> _State:
                fr = track.at(c)
                st = st_stow(stowed, tuple(fr["string_B"]), "latch_contact", HOLDER_MAP.get(fr["holder"]), fr,
                             basis="held")
                st.latch_evaluated = _track_evaluated(track, c)
                if st.holder == "carriage":
                    st.hooks_placed = False
                    st.notes.append("latch_contact reports the string back on its own carriage, which it parks "
                                    f"at rear pin x {fr['rear_pin_B'][0]:.2f}; the contract shows the carriage "
                                    "stowed, so hook_string is not placed and no carriage forces are attached")
                st.notes.append(stowed_note + "; latch_contact parks its own carriage at rear pin x "
                                f"{fr['rear_pin_B'][0]:.2f}, not used")
                if fr.get("phase") == "fire":
                    st.notes.append("release is latch_contact's quasi-static frame sequence: no time, no "
                                    "inertia; the order of events is the sim's, the speeds are not")
                return st
            return f

        def s_unsim(phase: str, owner: str, reason: str = "") -> Callable[[float], _State]:
            def f(_c: float) -> _State:
                st = st_stow(stowed, None, "", None, lc.fire_end, basis="held", string_basis="held",
                             latch_basis="held")
                st.notes.append(stowed_note)
                st.notes.append(f"nut, sear, trigger: last latch_contact fire frame, {HELD_NOTE}")
                st.missing.append(Missing(item="string, cams, limbs",
                                          reason=reason or f"{phase} is not simulated yet", owner=owner))
                return st
            return f

        shot = self.shot

        def s_shot(c: float) -> _State:
            # TWIN-5: the shot_dynamics timeline row at time c (exact at its samples, linear between them). The
            # carriage, lever and trigger group keep their held state: no sim moves them during the shot.
            row = shot.track.at(c)
            nb = row["nock_B"]
            st = st_stow(stowed, (nb[0], nb[2]), "shot_dynamics (nock_B)", "free", lc.fire_end, basis="held",
                         string_basis="sim", latch_basis="held")
            st.shot = row
            st.notes.append(stowed_note)
            st.notes.append(f"nut, sear, trigger: last latch_contact fire frame, {HELD_NOTE}")
            return st

        def s_ring(c: float) -> _State:
            # TWIN-RING: the run past BAL-03's end; same reading as s_shot, marked past the audited end
            st = s_shot(c)
            rg = shot.ring
            if c <= rg["audited_end_ms"] * 1e-3:  # the segment's start: BAL-03's own last sample
                return st
            st.extra["past_audited_end"] = Scalar(
                value=True, source=(f"shot_dynamics ringdown: past BAL-03's audited end ({rg['audited_end_what']}, "
                                    f"t {rg['audited_end_ms']:.4f} ms)"))
            st.notes.append(f"past BAL-03's audited end (t {rg['audited_end_ms']:.4f} ms): {rg['model']}; "
                            f"{rg['provenance']}")
            # Gabriel 12-05: a sample whose bow sits past the audited past-brace poses is extrapolated geometry
            # (DRYFIRE-RING: not on solved past-brace poses)
            b_aud = float(rg.get("beta_audited_mm", -1.6))
            if float(st.shot["beta_mm"]) < b_aud and rg.get("past_brace_poses") != "solved":
                st.extra["extrapolated_geometry"] = Scalar(
                    value=True, source=(f"shot_dynamics ringdown: beta {float(st.shot['beta_mm']):.2f} mm, past the "
                                        f"past-brace poses audited to beta {b_aud:g} mm (BAL-03.1): linear "
                                        f"extrapolation"))
                st.notes.append(f"extrapolated geometry: beta {float(st.shot['beta_mm']):.2f} mm is past the audited "
                                f"{b_aud:g} mm (BAL-03.1)")
            if rg.get("open_finding"):
                st.notes.append(rg["open_finding"])
            return st

        draw_keys = sorted(
            {float(r["xR_B"]) for r in cs.rows if x_entry <= r["xR_B"] <= x_catch}
            | {float(r["string_x_B"] - cg.hx) for r in self.df.by_string.rows
               if x_entry <= r["string_x_B"] - cg.hx <= x_catch}
            | {x_catch, x_entry},
            reverse=True,
        )
        stow_keys = list(sk.by_progress.keys)
        lc_n = lambda t: float(len(t.keys) - 1)  # noqa: E731
        idx = lambda t: list(t.keys)  # noqa: E731

        table: dict[tuple[str, str], tuple] = {
            ("return", "rest"): ("dwell", "-", 0.0, 1.0, ["stow_kinematics", "draw_force", "latch_contact"],
                                 True, [0.0, 1.0], s_rest,
                                 "Lever stowed forward, carriage stowed, string at brace."),
            ("catch", "unstow"): ("stow_progress", "-", 1.0, 0.0, ["stow_kinematics", "draw_force", "latch_contact"],
                                  True, stow_keys[::-1], s_unstow,
                                  "Carriage leaves the stowed pose; its hooks rise to the string at brace "
                                  "(stow_kinematics run backwards)."),
            ("draw", "draw"): ("rear_pin_x_B", "mm", x_catch, x_entry,
                               ["carriage_statics", "draw_force", "latch_contact"], True, draw_keys, s_draw,
                               "Carriage drags the string rearward along the slots, up to the start of the "
                               "latch_contact window."),
            ("latch", "close"): ("latch_frame", "frame", 0.0, lc_n(lc.close),
                                 ["latch_contact", "draw_force", "carriage_statics"], True, idx(lc.close),
                                 s_latch(lc.close), "Last 40 mm to the rear stop: the carriage bushing closes "
                                 "the nut, the sear drops behind it (latch_contact approach + rear_stop)."),
            ("latch", "pull_away"): ("latch_frame", "frame", 0.0, lc_n(lc.pull_away),
                                     ["latch_contact", "draw_force", "carriage_statics"], True,
                                     idx(lc.pull_away), s_latch(lc.pull_away),
                                     "Carriage moves forward off the stop; the string transfers to the nut."),
            ("stow", "return_cocked"): ("rear_pin_x_B", "mm", x_pull_end, x_catch,
                                        [], False, [x_pull_end, x_catch],
                                        s_return_cocked, "Carriage returns forward along the straight slots "
                                        "to the catch position; the nut holds the string. Not simulated: the "
                                        "carriage path is written by the adapter, the latched state is held."),
            ("stow", "tilt"): ("stow_progress", "-", 0.0, 1.0, ["stow_kinematics", "latch_contact"], True,
                               stow_keys, s_tilt, "Carriage slides on and tilts nose-down below the string path."),
            ("trigger_pull", "trigger_pull"): ("latch_frame", "frame", 0.0, lc_n(lc.trigger_pull),
                                               ["latch_contact", "stow_kinematics", "draw_force"], True,
                                               idx(lc.trigger_pull), s_trig(lc.trigger_pull),
                                               "Trigger pulled in steps up to the sear break."),
            ("release", "release"): ("latch_frame", "frame", 0.0, lc_n(lc.release),
                                     ["latch_contact", "stow_kinematics", "draw_force"], True, idx(lc.release),
                                     s_trig(lc.release), "Sear breaks, nut opens, string leaves the nut "
                                     "(latch_contact fire frames, quasi-static)."),
            ("launch", "launch"): ("progress", "-", 0.0, 1.0, [], False, [0.0, 1.0],
                                   s_unsim("launch", "BAL-03"),
                                   "String free of the nut to bolt departure. Not simulated: BAL-03."),
            ("after_shot", "after_shot"): ("progress", "-", 0.0, 1.0, [], False, [0.0, 1.0],
                                           s_unsim("after_shot", "BAL-04"),
                                           "Limbs, cams and strings settle after departure. Not simulated: BAL-04."),
        }
        if shot is not None:
            lk, ak = shot.launch_keys, shot.after_keys
            src = ["shot_dynamics"]
            if shot.mode == "timeline":
                table[("launch", "launch")] = (
                    "time_s", "s", lk[0], lk[-1], src, True, lk, s_shot,
                    f"Sear release to the bolt's departure ({shot.bolt_gr:g} gr, t_exit "
                    f"{shot.t_exit_s * 1e3:.4f} ms): shot_dynamics timeline samples, re-indexed.")
                table[("after_shot", "after_shot")] = (
                    "time_s", "s", lk[-1], ak[-1], src, True, ak, s_shot,
                    f"Departure to the end of shot_dynamics' run (t_end {shot.row['t_end_ms']:.4f} ms, the stop "
                    "included): its timeline samples, re-indexed. Ring-down past t_end is not simulated.")
            else:
                table[("launch", "launch")] = (
                    "time_s", "s", lk[0], lk[-1], src, True, lk, s_shot,
                    f"Dry fire, no bolt: sear release to the nock's brace crossing (t {shot.t_exit_s * 1e3:.4f} ms); "
                    "shot_dynamics' dry-fire timeline samples, re-indexed, the last one the last record before "
                    "the crossing.")
                table[("after_shot", "after_shot")] = (
                    "progress", "-", 0.0, 1.0, [], False, [0.0, 1.0],
                    s_unsim("after_shot", "BAL-04", "dry fire: shot_dynamics stops at the nock's brace crossing; "
                            "the motion after it is the ring-down run's (ask for the timeline with ringdown)"),
                    "Dry fire past the brace crossing: not in this answer (the ring-down run carries it, ringdown: "
                    "true).")
        if shot is not None and shot.ring_keys:
            rg, rk = shot.ring, shot.ring_keys
            t0 = (shot.after_keys or shot.launch_keys)[-1]
            settled = (f"settled at {rg['settled_t_ms']:.1f} ms" if rg["settled"] else "not settled")
            table[("after_shot", "ring_down")] = (
                "time_s", "s", t0, rk[-1], ["shot_dynamics"], True, rk, s_ring,
                f"Past BAL-03's audited end ({rg['audited_end_what']}, t {rg['audited_end_ms']:.4f} ms) to "
                f"{rg['run_end_ms']:.2f} ms: limbs, cams, string and cables ringing down, simulated, not audited. "
                f"Ended by {rg['stop_reason_text']}; {settled}. {rg['model']}."
                + (f" {rg['open_finding'][0].upper()}{rg['open_finding'][1:]}." if rg.get("open_finding") else ""))
        if self.gaps is not None:
            self.gaps.add_segments(table)
        total = sum(w for _, _, w in spans)
        u = 0.0
        segs: list[_Seg] = []
        for i, (phase, name, w) in enumerate(spans):
            coord, unit, c0, c1, srcs, simulated, keys, fn, desc = table[(phase, name)]
            u1 = 1.0 if i == len(spans) - 1 else u + w / total
            segs.append(_Seg(
                meta=Segment(phase=phase, name=name, u0=u, u1=u1, coord_name=coord, coord_unit=unit,
                             coord_start=c0, coord_end=c1, sources=srcs, simulated=simulated,
                             n_native=len(keys), description=desc),
                keys=keys, state=fn,
            ))
            u = u1
        return segs

    # ---- sampling -------------------------------------------------------

    def _seg_at(self, u: float) -> _Seg:
        u = min(1.0, max(0.0, u))
        for s in self.segs:
            if s.meta.u0 <= u < s.meta.u1:
                return s
        return self.segs[-1]

    def _coord_of(self, seg: _Seg, u: float) -> float:
        m = seg.meta
        p = (u - m.u0) / (m.u1 - m.u0)
        p = min(1.0, max(0.0, p))
        if p == 0.0:
            return m.coord_start
        if p == 1.0:
            return m.coord_end
        return m.coord_start + (m.coord_end - m.coord_start) * p

    def _u_of(self, seg: _Seg, c: float) -> float:
        m = seg.meta
        if m.coord_end == m.coord_start:
            return m.u0
        return m.u0 + (c - m.coord_start) / (m.coord_end - m.coord_start) * (m.u1 - m.u0)

    def sample(self, u: float) -> CycleSample:
        """The machine at cycle coordinate u in [0, 1]."""
        seg = self._seg_at(u)
        return self.sample_segment(seg, self._coord_of(seg, u), u=min(1.0, max(0.0, u)))

    def sample_segment(self, seg: _Seg, c: float, u: float | None = None) -> CycleSample:
        if u is None:
            u = self._u_of(seg, c)
        # TIMELINE-GAPS: the release segment is the instant of the break, everything at its first frame
        st = seg.state(seg.meta.coord_start if self.gaps is not None and seg.meta.phase == "release" else c)
        s = self._assemble(seg, c, u, st)
        if self.gaps is not None:
            self.gaps.apply(self, s)
        if self.smooth:
            self._smooth(seg, c, s)
        return s

    # ---- assembly -------------------------------------------------------

    def _assemble(self, seg: _Seg, c: float, u: float, st: _State) -> CycleSample:
        m = seg.meta
        dsg, cad = self.design, self.cad
        lv = dsg.lever
        piv = (float(lv.pivot_B[0]), float(lv.pivot_B[1]))
        prog = (u - m.u0) / (m.u1 - m.u0) if m.u1 > m.u0 else 0.0
        s = CycleSample(
            u=u, phase=m.phase, segment=m.name, phase_progress=min(1.0, max(0.0, prog)),
            coord_name=m.coord_name, coord_value=c, coord_unit=m.coord_unit, simulated=m.simulated,
            string_holder=st.holder, notes=list(st.notes), missing=list(st.missing),
        )
        P, S = s.poses, s.scalars
        S.update(st.extra)

        # Lever, midarm, carriage (XZ plane)
        j = st.joint
        q = (st.rear_pin[0] + dsg.carriage.qx, st.rear_pin[1] + dsg.carriage.qz)
        car_pv = _pv(st.carriage_basis)
        jnt_pv = _pv(st.joint_basis, inputs=car_pv["provenance"])
        P["lever"] = RigidPose(origin_B=_v3(piv), axis_B=AXIS_XZ,
                               angle_deg=math.degrees(math.atan2(j[1] - piv[1], j[0] - piv[0])),
                               source=st.joint_src, **jnt_pv)
        P["midarm"] = RigidPose(origin_B=_v3(j), axis_B=AXIS_XZ,
                                angle_deg=math.degrees(math.atan2(q[1] - j[1], q[0] - j[0])),
                                source=st.joint_src, **jnt_pv)
        P["carriage"] = RigidPose(origin_B=_v3(st.rear_pin), axis_B=AXIS_XZ, angle_deg=float(st.tilt_deg),
                                  source=st.carriage_src, **car_pv)
        S["lever_joint_x_B"] = Scalar(value=j[0], unit="mm", source=st.joint_src, **jnt_pv)
        S["lever_joint_z_B"] = Scalar(value=j[1], unit="mm", source=st.joint_src, **jnt_pv)

        # Trigger group (XZ plane). latch_contact angles are in its N frame (x rearward): B angle = -N angle.
        g = self.lc.geometry
        fr = st.latch
        if fr is not None:
            lpv = _pv(st.latch_basis)
            lsrc = "latch_contact" if st.latch_basis == "sim" else f"latch_contact ({fr.get('phase')} frame, held)"
            for part, key, pkey in (("nut", "nut_deg", "nut_pivot_B"), ("sear", "sear_deg", "sear_pivot_B"),
                                    ("trigger", "trigger_deg", "trigger_pivot_B")):
                if fr.get(key) is None:
                    s.missing.append(Missing(item=part, reason="latch_contact frame has no angle", owner="TRIG"))
                    continue
                P[part] = RigidPose(origin_B=_v3(g[pkey]), axis_B=AXIS_XZ, angle_deg=-float(fr[key]),
                                    source=lsrc, **lpv)
            S["latch_t_mm"] = Scalar(value=fr["t_mm"], unit="mm", source=lsrc, **lpv)
            # latch_contact evaluates the nut -> sear -> trigger equilibrium (contact forces and the
            # finger force that balances the trigger) only once its nut is latched, and in its
            # trigger_pull frames. A frame without it holds placeholders (0.0, no contact point): the
            # frame data decides, not the phase name (latch_frame_has_force_info).
            lphase = fr.get("phase")
            # TWIN-CHK item 7: sear engagement depth. Sear on the trigger: latch_contact's per-frame true-feature
            # measure (TRIG-20 corner_true_st_mm: distance along the trigger blade's flat from the contact to the edge
            # break; the sear lets go when it reaches the break), in the frames where the sim computes it (trigger
            # pull). Nut on the sear: the sim gives one value, at latch (corner_R1_latch_mm, measure
            # corner_measure_R1); shown held while the nut holds the string with the sear engaged.
            if fr.get("corner_true_st_mm") is not None:
                S["sear_trigger_engagement_mm"] = Scalar(
                    value=float(fr["corner_true_st_mm"]), unit="mm",
                    source=f"{lsrc} (corner_true_st_mm, true feature {fr.get('corner_true_st_at')}; rule R4 >= 0.3 mm "
                    "held up to 50 % of the break, latch_corner_contact)", **lpv)
            r1 = self.lc.engagement.get("corner_R1_latch_mm")
            if (r1 is not None and lphase in ("trigger_pull", "fire") and fr.get("holder") == "nut"
                    and float(fr.get("N_ns_N") or 0.0) > 0.0):
                S["nut_sear_engagement_mm"] = Scalar(
                    value=float(r1), unit="mm",
                    source=f"latch_contact corner_R1_latch_mm (at latch, measure {self.lc.engagement.get('corner_measure_R1')}; "
                    "rule R1 >= 1.0 mm), held: the sim computes it at latch only (the nut-sear contact moves under "
                    "0.02 mm over the pull)", **_pv("held"))
            evaluated = st.latch_evaluated if st.latch_evaluated is not None else latch_frame_has_force_info(fr)
            f_trig = float(fr.get("F_trigger_N", 0.0) or 0.0)
            pulling = lphase == "trigger_pull" and st.latch_basis == "sim"
            if evaluated and pulling:
                # The finger is on the trigger: the force acts.
                S["trigger_finger_force_N"] = Scalar(value=f_trig, unit="N", source=lsrc, **lpv)
                if f_trig > 0:
                    s.forces.append(Force(
                        id="trigger_finger", on="trigger", value_N=f_trig, source=lsrc, **lpv,
                        note=f"at the finger radius {dsg.latch.trigger_finger_radius_mm} mm from the trigger "
                        "pivot, normal to that radius; point and direction not exported by the sim"))
            elif evaluated:
                # Nobody touches the trigger: this is the pull that would start to move it, not a load.
                S["trigger_breakaway_force_N"] = Scalar(
                    value=f_trig, unit="N",
                    source=f"{lsrc}: finger force that would balance the trigger at this state; not applied", **lpv)
            elif st.latch_basis == "sim":
                why = (f"latch_contact does not evaluate the trigger-group equilibrium here ({lphase} frame): it "
                       "does so only once its nut is latched with the sear engaged, and in its trigger_pull "
                       "frames; its frame holds placeholders (0 N, no contact point)")
                if st.holder == "nut":
                    # TWIN-FIX4 item 1: latch_contact names the nut as holder once the string touches it (gap < 0.06
                    # mm), while the carriage bushing is still turning the nut shut and the sear still rides it; the
                    # hand-over model (STR-HAND) has the carriage teeth carrying the whole string there (nut 0 N).
                    why += (". The string touches the nut here, but the nut is not latched yet (still being turned "
                            "shut, the sear not engaged) and the carriage teeth carry the string (STR-HAND hand-over: "
                            f"{fr.get('F_nut_string_N', 0.0) or 0.0:.1f} N on the nut): the sear and the trigger carry "
                            "no load, so the 0 N contacts are the physical state; a latched sear reaction and break-away pull "
                            "are not computed for this frame because the nut is not latched yet")
                s.missing.append(Missing(
                    item="trigger finger / break-away force; nut_sear and sear_trigger contact forces",
                    reason=why, owner="latch_contact (TRIG)"))
            # latch_contact's fn_ns_B is the normal force of the nut on the sear, fn_st_B of the sear on
            # the trigger (sim.py _eval_trigger_forces): both act on the second body.
            for cid, bodies, pk, nk, fk in (("nut_sear", ("nut", "sear"), "contact_ns_B", "fn_ns_B", "N_ns_N"),
                                            ("sear_trigger", ("sear", "trigger"), "contact_st_B", "fn_st_B", "N_st_N")):
                pt, nv = fr.get(pk), fr.get(nk)
                s.contacts.append(Contact(
                    id=cid, bodies=bodies, active=evaluated and pt is not None, evaluated=evaluated,
                    normal_on=bodies[1],
                    point_B=_v3(pt) if (evaluated and pt is not None) else None,
                    normal_B=_v3(nv) if (evaluated and nv is not None) else None,
                    # not evaluated: the sim's placeholder 0.0 (never a value interpolated toward an
                    # evaluated neighbour frame)
                    normal_force_N=float(fr.get(fk, 0.0)) if evaluated else 0.0, source=lsrc, **lpv,
                ))

        # Carriage bushings as latch_contact places them (the one that closes the nut is not round).
        if st.bushings_B:
            for i, poly in enumerate(st.bushings_B):
                s.shapes[f"carriage_bushing_{i}"] = Shape(
                    points_B=[_v3(p) for p in poly], source="latch_contact (bushings_B)",
                    note="closed outline in the XZ plane, y not modelled; rides the carriage "
                    "(parts[carriage].geometry_ref.bushings_C is the same outline in frame C)")

        # String (nock point in XZ) and the draw_force state at that string position
        sh = st.shot
        ring_free = sh is not None and "past_audited_end" in st.extra  # TWIN-RING: the bolt has flown off
        if sh is not None and self.shot.mode == "timeline" and (not ring_free or self.smooth):
            # TWIN-SMOOTH: in the ring-down the bolt keeps flying at the ring-down run's own bolt_x_B
            self._bolt_state(s, sh)
            if ring_free:
                s.notes.append("bolt in free flight off the crossbow: shot_dynamics ringdown bolt_x_B (nock end) along "
                               "+X at the nock's z; gravity and drag not modelled (drop under 3 mm within 1 m)")
        else:
            S["bolt"] = Scalar(value=None, source="none", provenance="assumed", basis="adapter")
            if ring_free and self.shot.mode == "timeline":
                s.missing.append(Missing(item="bolt", reason="past BAL-03's end the bolt is in free flight, off the "
                                         "crossbow; the ring-down follows the bow and the string only",
                                         owner="shot_dynamics"))
            elif sh is not None:
                s.missing.append(Missing(item="bolt", reason="dry fire: no bolt on the string", owner="shot_dynamics"))
            else:
                s.missing.append(Missing(item="bolt", reason="no bolt model yet", owner="BAL-03/BAL-05"))
        spv = _pv(st.string_basis)
        row = st.cs_row
        # STR-SEAT: what holds the string in this sample (px2_twin.core.string_seat), its width and kink
        seat = (seat_for(m.phase, st.holder)
                if self._on_seats() and st.string is not None and st.shot is None else None)
        if self._on_seats():
            self._seat_channel(s, seat, st.string_src or "none", spv)
        if st.string is not None:
            sx, sz = float(st.string[0]), float(st.string[1])
            S["string_x_B"] = Scalar(value=sx, unit="mm", source=st.string_src, **spv)
            S["string_z_B"] = Scalar(value=sz, unit="mm", source=st.string_src, **spv)
            holder = st.holder
            hooked = holder == "carriage" and st.hooks_placed
            hook = Contact(id="hook_string", bodies=("carriage", "string"), active=hooked,
                           normal_on="carriage",
                           point_B=_v3((sx, sz)) if hooked else None, source=st.string_src, **spv)
            s.contacts.append(hook)
            s.contacts.append(Contact(id="nut_string", bodies=("nut", "string"), active=holder == "nut",
                                      point_B=_v3((sx, sz)) if holder == "nut" else None,
                                      normal_force_N=self.lc.F_string_N if holder == "nut" else None,
                                      source="latch_contact (its constant F_string_N)", **spv))
            # The draw_force state is a function of the nock x while something holds the string there.
            draw_basis = "sim" if (st.string_basis == "sim" and holder in ("carriage", "nut", "brace")) else "held"
            if sh is not None:
                self._shot_state(s, sh)
                dr = None
            elif holder == "free":
                s.notes.append("string is free: cams, limbs, string legs and axle forces are draw_force's static "
                               "state at latch_contact's quasi-static string x, not a simulation of the moving "
                               "string (basis held, provenance assumed); nothing holds the nock. BAL-03 replaces this")
            if sh is None:
                dr = self._draw_state(s, sx, sz, holder, draw_basis,
                                      hooks_from_draw_force=row is None and st.hooks_placed, seat=seat)
            if dr is not None and hooked:
                hook.normal_force_N = float(dr["hook_N"])
                hook.normal_B = (1.0, 0.0, 0.0)  # force on the carriage (bodies[0]): the string pulls it forward
        S["string_holder"] = Scalar(value=st.holder, source=st.string_src or "none", **spv)

        # Carriage forces from carriage_statics: the complete set it solves, so the listed forces on the
        # carriage balance (sum Fx, sum Fz and moment about the rear pin are zero at its samples).
        if row is not None:
            ps = dsg.plates_sliders
            mu, hw = float(ps.mu), float(ps.slot_width_mm) / 2.0
            mu_prov = self.input_provenance.get("plates_sliders.mu", "assumed")
            rp = st.rear_pin
            fp = (rp[0] + dsg.carriage.dx, dsg.carriage.zF)
            uc = row["u_coupler"]
            cs = "carriage_statics"
            if abs(float(st.tilt_deg)) > TILT_NOTE_TOL:
                a = math.radians(float(st.tilt_deg))
                lx, lz = dsg.carriage.dx, dsg.carriage.zF - dsg.carriage.zR
                fpt = (rp[0] + lx * math.cos(a) - lz * math.sin(a), rp[1] + lx * math.sin(a) + lz * math.cos(a))
                s.notes.append(
                    f"carriage forces are carriage_statics' solve at this rear-pin x for a carriage at tilt 0; the "
                    f"carriage pose shown is {st.carriage_src}'s, tilted {float(st.tilt_deg):.3f} deg. Force and "
                    f"contact points are on the untilted pins: the front pin of the pose shown is at "
                    f"({fpt[0]:.3f}, {fpt[1]:.3f}), carriage_statics has it at ({fp[0]:.3f}, {fp[1]:.3f}) "
                    f"({fpt[0] - fp[0]:+.3f}, {fpt[1] - fp[1]:+.3f} mm). No sim solves the forces on the tilted carriage")
            for k, unit in (("F_N", "N"), ("hand_N", "N"), ("C_N", "N"), ("N1_N", "N"), ("N2_N", "N"),
                            ("p1_MPa", "MPa"), ("p2_MPa", "MPa"), ("sb1_MPa", "MPa"), ("sb2_MPa", "MPa"),
                            ("lever_angle_deg", "deg"), ("jam", "")):
                S[f"carriage_{k}"] = Scalar(value=row[k], unit=unit, source=cs)
            S["carriage_string_x_B"] = Scalar(value=row["string_x_B"], unit="mm",
                                              source="carriage_statics (its string seat: rear pin + carriage.hx)")
            seat = (float(row["string_x_B"]), float(dsg.carriage.zs))
            f_cs = float(row["F_N"])
            note = "the string force carriage_statics solved with (its F_N, at its seat)"
            f_df = S["string_force_N"].value if "string_force_N" in S else None
            if f_df is not None and abs(float(f_df) - f_cs) > FORCE_NOTE_TOL:
                msg = (f"two string forces in this sample: string_force_N {float(f_df):.2f} N is draw_force at the "
                       f"contract nock x {S['string_x_B'].value:.3f}; carriage_F_N {f_cs:.2f} N is what "
                       f"carriage_statics solved the carriage forces with, at its own seat x {seat[0]:.3f}. "
                       "Forces on the carriage and the hand force go with carriage_F_N")
                s.notes.append(msg)
                note += f"; draw_force gives {float(f_df):.2f} N at the contract nock x"
            s.forces.append(Force(id="string_on_hooks", on="carriage", value_N=f_cs, point_B=_v3(seat),
                                  direction_B=(1.0, 0.0, 0.0), source=cs, note=note))
            s.forces.append(Force(id="midarm_on_carriage", on="carriage", value_N=float(row["C_N"]),
                                  point_B=_v3(q), direction_B=(-uc[0], 0.0, -uc[1]), source=cs,
                                  note="midarm tension pulls the rear pin toward the lever joint"))
            s.forces.append(Force(id="hand_on_lever", on="lever", value_N=float(row["hand_N"]), source=cs,
                                  note=f"at grip radius {lv.grip_radius_mm} mm, normal to the lever; point and "
                                  "direction not exported by the sim"))
            for cid, pin, nk in (("front_pin_slot", fp, "N1_N"), ("rear_pin_slot", rp, "N2_N")):
                n = float(row[nk])
                sgn = 1.0 if n >= 0 else -1.0
                # carriage_statics: the slider bears on the slot flank at z = pin z - sign(N) * half slot
                # width; the wall pushes the carriage with N along z and friction mu*|N| along +X (against
                # the rearward draw motion).
                pt = (pin[0], pin[1] - sgn * hw)
                wall = "lower" if sgn > 0 else "upper"
                s.contacts.append(Contact(id=cid, bodies=("carriage", "plates"), active=True, point_B=_v3(pt),
                                          normal_B=(0.0, 0.0, sgn), normal_on="carriage", normal_force_N=abs(n),
                                          friction_force_N=mu * abs(n), friction_direction_B=(1.0, 0.0, 0.0),
                                          source=cs))
                s.forces.append(Force(id=f"{cid}_normal", on="carriage", value_N=abs(n), point_B=_v3(pt),
                                      direction_B=(0.0, 0.0, sgn), source=cs, note=f"{wall} slot wall"))
                s.forces.append(Force(id=f"{cid}_friction", on="carriage", value_N=mu * abs(n), point_B=_v3(pt),
                                      direction_B=(1.0, 0.0, 0.0), source=cs,
                                      note=f"Coulomb friction mu {mu} ({mu_prov} input) on the {wall} slot wall, "
                                      "opposing the rearward draw motion"))
            self._slider_contacts(s, float(row["xR_B"]))
        return s

    def _on_seats(self) -> bool:
        """STR-SEAT: True when this build's draw_force `points` were solved on the nut seat of
        px2_twin.core.string_seat (a build definition with a ``string_seat`` entry, e.g. p2_pick). The engine's frozen
        presets keep their legacy holders (STR-SEAT decision 2), so their samples keep the legacy hook-pin drawing and
        carry no seat channel: a seat there would claim a geometry their sims did not use."""
        ky, kr = self.df.kink_y_B, self.df.kink_r_mm
        if ky is None or kr is None:
            return False
        nk = seat("nut").kink
        return abs(float(ky) - nk[0]) < 1e-9 and abs(float(kr) - nk[1]) < 1e-9

    def _seat_channel(self, s: CycleSample, seat: Seat | None, src: str, spv: dict[str, str]) -> None:
        """STR-SEAT: the per-sample seat channel. string_seat is "sliders", "nut" or None (brace, free, shot)."""
        S = s.scalars
        what = ("px2_twin.core.string_seat.seat_for(phase, holder): sliders while the carriage holds the string, the "
                f"nut once latch_contact hands it over; holder from {src}")
        # basis derived: the adapter decides it from the sim's holder through the seat function (no sim outputs it)
        S["string_seat"] = Scalar(value=None if seat is None else seat.name, source=what,
                                  **_pv("derived", spv["provenance"]))
        if seat is None:
            return
        geo = {"basis": "derived", "provenance": "assumed"}
        g = f"string_seat {seat.name}: {seat.source}"
        S["string_seat_width_mm"] = Scalar(value=seat.width_mm, unit="mm", source=g, **geo)
        S["string_seat_edge_y_B"] = Scalar(value=seat.edge_y_B, unit="mm", source=g, **geo)
        S["string_seat_kink_y_B"] = Scalar(value=seat.kink_y_B, unit="mm", source=g, **geo)
        S["string_seat_kink_r_mm"] = Scalar(value=seat.kink_r_mm, unit="mm", source=g, **geo)

    def _slider_contacts(self, s: CycleSample, x_r: float) -> None:
        """SLIDE-CHK: the 8 slider flanks at rear-pin x x_r (slider_beam per_slider on carriage_statics `points`)."""
        pt = self.ps
        if pt is None or not pt.track.in_range(-x_r):
            return
        r = pt.track.at(-x_r)
        for m in pt.meta:
            g = lambda f: float(r[f"{m['id']}|{f}"])  # noqa: E731
            pm, pk, net = g("p_mean_MPa"), g("p_peak_MPa"), g("net_N")
            s.line_contacts.append(LineContact(
                id=m["id"], bodies=("carriage", "plates"), on_pin=m["on_pin"], cad_part=m["cad_part"],
                y_range_B=tuple(m["y_range_B"]), load_N=g("load_N"), p_mean_MPa=pm, p_peak_MPa=pk,
                p_bore_peak_MPa=pk * float(self.design.plates_sliders.slider_flat_mm) / float(m["dowel_d_mm"]),
                pv_MPa_mps=pm * pt.speed_mps, wall="upper" if net >= 0.0 else "lower", net_N=net, source=pt.source))

    def _draw_state(self, s: CycleSample, sx: float, sz: float, holder: str | None, basis: str = "sim",
                    hooks_from_draw_force: bool = True, seat: Seat | None = None, row: dict[str, Any] | None = None,
                    row_src: str = "") -> dict[str, Any] | None:
        """Cams, limb tips, limbs, string legs and draw forces from draw_force at string position sx.

        STR-SEAT: the string is drawn on the seat's kink arc (`seat`, px2_twin.core.string_seat). The values stay those
        of draw_force `points` at this string x, as before (see the shape's note).

        TIMELINE-GAPS: `row` (with its source text) replaces the `points` row at this string x."""
        df, cad, dsg = self.df, self.cad, self.design
        tr = df.by_string
        S, P, Sh = s.scalars, s.poses, s.shapes
        if row is None and not tr.in_range(-sx, tol=1e-6):
            ot = df.overtravel
            if ot is not None and ot.in_range(-sx, tol=1e-6):
                # TWIN-GAB5: the limb strain of draw_force's solved over-travel state at this string x (the FE limb colours
                # follow it to the rear stop); the drawn limbs and cams stay at full draw, as the missing item says. Its own
                # name, not limb_strain_pct: the effort rows, their peaks and the HUD keep main's range-gap hold here.
                r_ot = ot.at(-sx)
                S["limb_strain_overtravel_pct"] = Scalar(value=float(r_ot["strain_pct"]), unit="%",
                                              source="draw_force overtravel_points (string past full draw, toward the "
                                              "rear stop)", **_pv("sim"))
                # TWIN-REVIEW-FIX: the draw, the string force on the hooks and the hand force of the same solved
                # over-travel states, under their own names (as the strain), so the curves draw the cocking peak
                S["draw_mm_overtravel"] = Scalar(value=float(r_ot["draw_mm"]), unit="mm",
                                                 source="draw_force overtravel_points (draw_mm)", **_pv("sim"))
                S["string_force_overtravel_N"] = Scalar(value=float(r_ot["hook_N"]), unit="N",
                                                        source="draw_force overtravel_points (hook_N, string on the "
                                                        "hook plates)", **_pv("sim"))
                cot = getattr(self, "cs_ot", None)
                if cot is not None and cot.in_range(-sx, tol=1e-6):
                    S["carriage_hand_overtravel_N"] = Scalar(value=float(cot.at(-sx)["hand_N"]), unit="N",
                                                             source="carriage_statics overtravel_points (hand_N)",
                                                             **_pv("sim"))
            s.missing.append(Missing(
                item="cams, limb tips, limbs, string legs, string force",
                reason=f"string x {sx:.3f} outside draw_force range [{df.full_draw_string_x_B:.3f}, "
                f"{df.brace_x_B:.3f}]",
                owner="draw_force (STR)",
            ))
            return None
        r = tr.at(-sx) if row is None else row
        held = basis != "sim"
        src = row_src or ("draw_force" if not held else "draw_force (static state at this string x, held)")
        mir = "draw_force (mirrored: left/right symmetry assumed)"
        pv = _pv(basis)                      # left side and scalars
        dpv = _pv("derived", pv["provenance"]) if not held else pv   # polyline built here from sim points
        mpv = _pv("mirrored")                # right side
        for k, unit, name in (("draw_mm", "mm", "draw_mm"), ("hook_N", "N", "string_force_N"), ("Tp_N", "N", "Tp_N"),
                              ("Ts_N", "N", "Ts_N"), ("sigma_MPa", "MPa", "limb_sigma_MPa"),
                              ("strain_pct", "%", "limb_strain_pct"), ("U_J", "J", "limb_energy_J"),
                              ("tip_deg", "deg", "limb_tip_deg"), ("phi_deg", "deg", "cam_phi_deg")):
            S[name] = Scalar(value=r[k], unit=unit, source=src, **pv)
        if holder == "carriage" and r["hook_N"] > 0 and hooks_from_draw_force:
            s.forces.append(Force(id="string_on_hooks", on="carriage", value_N=float(r["hook_N"]),
                                  point_B=(sx, 0.0, sz), direction_B=(1.0, 0.0, 0.0), source=src, **pv,
                                  note="draw_force at the contract nock x (no carriage_statics row here)"))
        elif holder == "nut":
            s.forces.append(Force(id="string_on_nut", on="nut", value_N=float(r["hook_N"]), point_B=(sx, 0.0, sz),
                                  direction_B=(1.0, 0.0, 0.0), source=src, **pv,
                                  note=f"draw_force at this string x; latch_contact itself applies "
                                  f"{self.lc.F_string_N} N"))
        ax, ay = r["axle_xy"]
        z_ax = cad.cam.axle_z_B
        P["cam_left"] = RigidPose(origin_B=(ax, ay, z_ax), axis_B=AXIS_XY, angle_deg=float(r["phi_deg"]),
                                  source=src, **pv)
        P["cam_right"] = RigidPose(origin_B=(ax, -ay, z_ax), axis_B=AXIS_XY, angle_deg=-float(r["phi_deg"]),
                                   source=mir, **mpv)
        # Limb-tip frame: the clamp assembly on the limb tips (clamps, spacers, axle) moves with the
        # last limb point and the tip angle, not with the cam angle.
        tx, ty = r["limb_xy"][-1]
        P["limb_tip_left"] = RigidPose(origin_B=(tx, ty, z_ax), axis_B=AXIS_XY, angle_deg=float(r["tip_deg"]),
                                       source=src, **pv)
        P["limb_tip_right"] = RigidPose(origin_B=(tx, -ty, z_ax), axis_B=AXIS_XY, angle_deg=-float(r["tip_deg"]),
                                        source=mir, **mpv)
        fx, fy = float(r["Fx_N"]), float(r["Fy_N"])
        fm = math.hypot(fx, fy)
        if fm > 0:
            s.forces.append(Force(id="strings_on_axle_left", on="cam_left", value_N=fm, point_B=(ax, ay, z_ax),
                                  direction_B=(fx / fm, fy / fm, 0.0), source=src, **pv,
                                  note="resultant of primary and secondary string on the left axle (= load on the limb tips)"))
            s.forces.append(Force(id="strings_on_axle_right", on="cam_right", value_N=fm, point_B=(ax, -ay, z_ax),
                                  direction_B=(fx / fm, -fy / fm, 0.0), source=mir, **mpv))
        zc = list(cad.limb.z_centres_B)
        names = ["upper", "lower"] if len(zc) == 2 else [f"z{i}" for i in range(len(zc))]
        for nm, z in zip(names, zc):
            Sh[f"limb_left_{nm}"] = Shape(points_B=[(p[0], p[1], z) for p in r["limb_xy"]], source=src, **pv)
            Sh[f"limb_right_{nm}"] = Shape(points_B=[(p[0], -p[1], z) for p in r["limb_xy"]], source=mir, **mpv)
        zp, zs2 = cad.cam.primary_track_z_B, cad.cam.secondary_track_z_B
        ptx, pty = r["primary_tangent_xy"]
        pin_y, pin_r = float(cad.hook_pin_y_B), float(cad.hook_pin_r_mm)
        # Primary string in two halves from the nock centre (y = 0) to each cam tangent point. The left
        # half is draw_force's; the right half is its mirror. Polylines built here from sim points.
        up = r.get("u_primary")
        if seat is not None and holder in ("carriage", "nut") and up is not None:
            # STR-SEAT: the served cord's centreline on its seat (px2_twin.core.string_seat): centre run at x = string
            # x out to the seat's kink, an arc of the seat's kink radius about (string x + r, +-kink y) round the
            # edge where the cord leaves the sliders or the nut, then the leg to the cam tangent point (the sim's
            # u_primary and tangent point of `points` at this string x).
            ky, kr = float(seat.kink_y_B), float(seat.kink_r_mm)
            un = math.hypot(up[0], up[1]) or 1.0
            a_end = math.atan2(-up[0] / un, up[1] / un)  # direction arc centre -> tangent point (u[1], -u[0])
            arc = []
            n_arc = 6
            for i in range(n_arc + 1):
                a = math.pi + (a_end - math.pi) * i / n_arc
                arc.append((sx + kr + kr * math.cos(a), ky + kr * math.sin(a)))
            half = [*arc, (ptx, pty)]
            snote = (f"on the {seat.name} seat (string_seat: edge |y| {seat.edge_y_B:g}, {seat.width_mm:g} mm wide; "
                     f"centreline arc r {kr:g} about y {ky:g}, served cord): centre run, {n_arc}-step arc, straight legs "
                     f"to the cam tangent points; cam wrap not drawn. Legs and values: draw_force `points`, solved with "
                     f"the string bent at y {df.kink_y_B} (arc r {df.kink_r_mm if df.kink_r_mm is not None else pin_r}); "
                     "on the sliders the hook-held values are draw_force hook_points / overtravel_points (not shown "
                     "per sample)")
        elif holder == "carriage" and up is not None:
            # draw_force's model: centre run at x = string x between the two hook pins, then an arc on
            # each pin (centre (string x + r, +-pin_y), radius r) up to the tangent point of the leg.
            un = math.hypot(up[0], up[1]) or 1.0
            a_end = math.atan2(-up[0] / un, up[1] / un)  # direction pin centre -> tangent point (u[1], -u[0])
            arc = []
            n_arc = 6
            for i in range(n_arc + 1):
                a = math.pi + (a_end - math.pi) * i / n_arc
                arc.append((sx + pin_r + pin_r * math.cos(a), pin_y + pin_r * math.sin(a)))
            half = [*arc, (ptx, pty)]
            snote = (f"centre run between the hook pins, {n_arc}-step arc on each pin (r {pin_r} mm, draw_force's "
                     "model), straight legs to the cam tangent points; cam wrap not drawn")
        elif holder == "brace":
            half = [(ptx, pty)]
            snote = "straight between the cam tangent points (brace); cam wrap not drawn"
        else:
            half = [(sx, pin_y), (ptx, pty)]
            snote = (f"legs kinked at y +-{pin_y}: draw_force models the string on the carriage hook pins at every "
                     f"draw; while the string is held by '{holder}' the shape near the nock is not modelled")
        x_mid = ptx if holder == "brace" else sx
        last = len(half) - 1
        for side, sg, spv_, ssrc in (("left", 1.0, dpv, src), ("right", -1.0, mpv, mir)):
            pts = [(x_mid, 0.0, sz)] + [(x, sg * y, zp if k == last else sz) for k, (x, y) in enumerate(half)]
            Sh[f"string_primary_{side}"] = Shape(points_B=pts, source=ssrc, note=snote, **spv_)
        post = dsg.limbs_strings.secondary_post_B
        stx, sty = r["secondary_tangent_xy"]
        Sh["cable_secondary_left"] = Shape(points_B=[(post[0], post[1], zs2), (stx, sty, zs2)], source=src, **pv)
        Sh["cable_secondary_right"] = Shape(points_B=[(post[0], -post[1], zs2), (stx, -sty, zs2)], source=mir, **mpv)
        # TWIN-5: string and cable tension on the cam (value draw_force's, direction along the leg of the shape
        # above, plan view: basis derived), the cam's load on its axle pin and the tip assembly's load on the limb
        # (draw_force's Fx, Fy: quasi-static, so both equal the strings on the cam).
        lp = Sh["string_primary_left"].points_B
        prev = (lp[-2][0], lp[-2][1])
        self._tension_forces(s, float(r["Tp_N"]), float(r["Ts_N"]), (ptx, pty), _unit(prev[0] - ptx, prev[1] - pty),
                             (stx, sty), _unit(post[0] - stx, post[1] - sty),
                             src + " (value); direction along the leg of the shape, plan view", dpv,
                             mir + " (value); direction along the leg of the shape, plan view")
        qs = ("quasi-static (draw_force Fx_N, Fy_N): the cam on its axle pin equals the strings on the cam "
              "(strings_on_axle_left)")
        self._pin_tip_forces(s, (fx, fy), (fx, fy), (ax, ay), (tx, ty), src, pv, mir,
                             qs, "quasi-static: the tip assembly passes the pin load to the limb unchanged (no "
                             "inertia in draw_force)")
        return r

    # ---- TWIN-5: forces as arrows, the shot -----------------------------

    def _tension_forces(self, s: CycleSample, tp: float, ts: float, pt: tuple[float, float],
                        up: tuple[float, float] | None, st_: tuple[float, float], us: tuple[float, float] | None,
                        src: str, pv: dict[str, str], mir: str) -> None:
        """string_tension_<side> and cable_tension_<side>: force of the primary half / the cable on the cam, at
        its tangent point, along the leg (plan view). Right side: the left mirrored."""
        zp, zs2 = self.cad.cam.primary_track_z_B, self.cad.cam.secondary_track_z_B
        mpv = _pv("mirrored")
        for fid, val, p, u, z, what in (("string_tension", tp, pt, up, zp, "primary half"),
                                        ("cable_tension", ts, st_, us, zs2, "secondary cable")):
            note = f"{what} on the cam at its tangent point, per side, plan view"
            s.forces.append(Force(id=f"{fid}_left", on="cam_left", value_N=val, point_B=(p[0], p[1], z),
                                  direction_B=(u[0], u[1], 0.0) if u else None, source=src, note=note, **pv))
            s.forces.append(Force(id=f"{fid}_right", on="cam_right", value_N=val, point_B=(p[0], -p[1], z),
                                  direction_B=(u[0], -u[1], 0.0) if u else None, source=mir, note=note, **mpv))

    def _pin_tip_forces(self, s: CycleSample, pin: tuple[float, float], tip: tuple[float, float],
                        axle: tuple[float, float], clamp: tuple[float, float], src: str, pv: dict[str, str],
                        mir: str, pin_note: str, tip_note: str) -> None:
        """pin_load_<side> (the cam on its axle pin, carried by the limb-tip assembly) and tip_on_limb_<side>
        (the tip assembly on the limb at the clamp, the two limbs of a side together). Plan view."""
        z = self.cad.cam.axle_z_B
        mpv = _pv("mirrored")
        for fid, on, (fx, fy), p, note in (("pin_load", "limb_tip", pin, axle, pin_note),
                                           ("tip_on_limb", "limbs", tip, clamp, tip_note)):
            m = math.hypot(fx, fy)
            d = (fx / m, fy / m) if m > 0 else None
            on_l, on_r = (f"{on}_left", f"{on}_right") if on == "limb_tip" else (on, on)
            s.forces.append(Force(id=f"{fid}_left", on=on_l, value_N=m, point_B=(p[0], p[1], z),
                                  direction_B=(d[0], d[1], 0.0) if d else None, source=src, note=note, **pv))
            s.forces.append(Force(id=f"{fid}_right", on=on_r, value_N=m, point_B=(p[0], -p[1], z),
                                  direction_B=(d[0], -d[1], 0.0) if d else None, source=mir, note=note,
                                  **_pv("mirrored")))

    def _bolt_state(self, s: CycleSample, sh: dict[str, Any]) -> None:
        """The bolt during the shot: shot_dynamics' bolt_x_B (nock end of the bolt), at the nock's z."""
        S, src = s.scalars, "shot_dynamics"
        z = float(sh["nock_B"][2])
        s.poses["bolt"] = RigidPose(origin_B=(float(sh["bolt_x_B"]), 0.0, z), axis_B=AXIS_XZ, angle_deg=0.0,
                                    source=src + " (bolt_x_B, the nock end of the bolt; z = the nock's)")
        S["bolt"] = Scalar(value="rigid", source=src)
        S["bolt_x_B"] = Scalar(value=sh["bolt_x_B"], unit="mm", source=src)
        S["bolt_gr"] = Scalar(value=self.shot.bolt_gr, unit="gr", source=src + " (timeline_bolt_gr, the bolt it ran)")
        S["v_bolt_mps"] = Scalar(value=sh["v_bolt_mps"], unit="m/s", source=src)
        S["bolt_on_string"] = Scalar(value=sh["contact"], source=src + " (contact)")

    # ---- TWIN-SMOOTH: display layer (px2_twin/core/cycle_smooth.py) ------

    def _raw(self, seg: _Seg, c: float) -> CycleSample:
        """The sample as the adapter assembles it without the display layer."""
        flag, self.smooth = self.smooth, False
        try:
            return self.sample_segment(seg, c)
        finally:
            self.smooth = flag

    def _sm_ref(self, key: str) -> Any:
        """Reference states of the display layer, computed once: the latched state (first release frame), the shot at
        t = 0, the last shot sample and latch_contact's frame where the nut lets the string go."""
        if key not in self._sm_cache:
            rel = next(g for g in self.segs if g.meta.phase == "release")
            lau = next(g for g in self.segs if g.meta.phase == "launch")
            if key == "rel0":
                v: Any = self._raw(rel, rel.meta.coord_start)
                if v.poses.get("nut") is not None:
                    self._sm_handover(v, nut_ref=v.poses["nut"])  # TWIN-SNAP: the held latched drawing on the nut seat
            elif key == "shot0":
                v = self._raw(lau, lau.meta.coord_start)
                self._sm_jaws(v)
            elif key == "end":
                last = self.segs[-1]
                v = self._raw(last, last.meta.coord_end)
            elif key == "c_free" and self.gaps is not None:
                v = float(rel.meta.coord_start)  # TIMELINE-GAPS: nothing moves in the segment, all of it is the blend
            elif key == "c_free":
                rows = self.lc.release.rows
                k = next((i for i, r in enumerate(rows) if r.get("holder") == "free"), len(rows) - 1)
                v = float(list(self.lc.release.keys)[k])
            else:
                raise KeyError(key)
            self._sm_cache[key] = v
        return self._sm_cache[key]

    def _smooth(self, seg: _Seg, c: float, s: CycleSample) -> None:
        self._smooth_parts(seg, c, s)
        self._sm_cushions(s)

    def _sm_cushions(self, s: CycleSample) -> None:
        """TWIN-COCK: the iglidur cushions on their pins, along the slot (cycle_smooth.cushion_poses); after every
        other display step, so they follow the carriage as drawn (blends included)."""
        car = s.poses.get("carriage")
        if car is None:
            return
        cg = self.design.carriage
        path = self._sk_closer_path
        if path is None:  # FIX-FETEX: built once, not at every smooth sample
            import numpy as np
            path = self._sk_closer_path = np.array(
                [(float(r["closer_rod_x_B"]), float(r["closer_rod_z_B"])) for r in self.sk.by_progress.rows], dtype=float)
        (ac, ar) = self._sk_arc
        got = cs_mod.cushion_poses((car.origin_B[0], car.origin_B[2]), car.angle_deg,
                                   (float(cg.dx), float(cg.zF - cg.zR)), tuple(cg.closer_rod_C), ac, ar, path)
        basis = "derived" if car.basis == "sim" else car.basis
        for pid, ((x, z), a) in got.items():
            s.poses[pid] = RigidPose(
                origin_B=(float(x), 0.0, float(z)), axis_B=AXIS_XZ, angle_deg=float(a),
                source=f"TWIN-COCK display: on the carriage's {cs_mod.CUSHIONS[pid]} ({car.source}), long axis along "
                "its slot's tangent there (straight slots +X; front arc and closer-rod path of stow_kinematics)",
                **_pv(basis, inputs=car.provenance))

    def _smooth_parts(self, seg: _Seg, c: float, s: CycleSample) -> None:
        ph, nm = seg.meta.phase, seg.meta.name
        drawn = self._sm_handover(s) if ph in cs_mod.HANDOVER_PHASES else None
        if ph == "release":
            self._sm_release(seg, c, s)
        elif (ph, nm) == ("return", "rest"):
            self._sm_loop(c, s)
        elif ph == "launch":
            self._sm_jaws(s)
        elif ph == "trigger_pull" or (ph, nm) == ("stow", "tilt"):
            car = s.poses.get("carriage")  # BOLT-CARRIAGE: on the rail only where the carriage is under the bolt
            if ph == "trigger_pull" or (car is not None and bolt_carriage.clearance_mm(
                    car.origin_B[0], car.origin_B[2], car.angle_deg) >= 0.0):
                if drawn is not None:
                    self._sm_bolt_rail(s, (drawn[0], 0.0, drawn[1]), "the drawn string point of this sample (TWIN-SNAP)")
                else:
                    sx, sz = s.scalars.get("string_x_B"), s.scalars.get("string_z_B")
                    if sx is not None and sz is not None:
                        self._sm_bolt_rail(s, (float(sx.value), 0.0, float(sz.value)), "the string point of this sample")

    def _sm_handover(self, s: CycleSample, nut_ref: RigidPose | None = None) -> tuple[float, float] | None:
        """TWIN-SNAP: the primary string drawn on the seat that holds it (px2_twin/core/cycle_smooth.py, hand-over).

        Sliders seat: the carriage's string seat (frame C (hx, zs - zR), the point carriage_statics and the draw use)
        carried by the carriage pose. Nut seat: shot_dynamics' latched string point (the shot's start) carried by the nut
        pose relative to the latched nut (first release frame). The string is pulled forward: the more rearward seat
        holds it; the other seat's kink arc is wrapped while it lies under the cord. Returns the drawn (x, z) of the
        centre run, or None where the string is not on a seat here (free, shot, no carriage pose)."""
        if not self._on_seats() or s.string_holder not in ("carriage", "nut"):
            return None
        car = s.poses.get("carriage")
        if car is None:
            return None
        dsg, cad = self.design, self.cad
        xc, _, zc = cs_mod.pose_apply(car, (float(dsg.carriage.hx), 0.0, float(dsg.carriage.zs - dsg.carriage.zR)))
        nut = s.poses.get("nut")
        xn = zn = None
        if nut is not None:
            t0 = self._sm_ref("shot0")
            ref = nut_ref if nut_ref is not None else self._sm_ref("rel0").poses.get("nut")
            if ref is not None:
                xn, _, zn = cs_mod.pose_move(nut, ref, (float(t0.scalars["string_x_B"].value), 0.0,
                                                        float(t0.scalars["string_z_B"].value)))
        # A seat is under the cord only at its own working level: the carriage upright (its seat at the draw's z; not
        # once it tilts away in the stow), the nut closed (its seat near the latched string point: |dz| <= HANDOVER_Z_MM,
        # about +-3 deg of nut turn). Both there: the more rearward one stops the string (it is pulled forward).
        z_up = float(cs_mod.pose_apply(car.model_copy(update={"angle_deg": 0.0}),
                                       (float(dsg.carriage.hx), 0.0, float(dsg.carriage.zs - dsg.carriage.zR)))[2])
        car_up = abs(zc - z_up) <= cs_mod.HANDOVER_Z_MM
        nut_up = xn is not None and abs(zn - float(self._sm_ref("shot0").scalars["string_z_B"].value)) <= cs_mod.HANDOVER_Z_MM
        if not (car_up or nut_up):
            return None
        sn, st_car = seat("nut"), SH.teeth_seat()
        old = s.shapes.get("string_primary_left")
        if old is not None and len(old.points_B) >= 2:
            tx, ty, zp = old.points_B[-1]
            bl, br = old.basis, s.shapes["string_primary_right"].basis if "string_primary_right" in s.shapes else "mirrored"
            legs = "the cam tangent points of this sample's draw_force state"
        else:  # draw_force out of range (overtravel to the rear stop): the cams are held at the full-draw state
            r = self.df.by_string.at(-self.df.full_draw_string_x_B)
            (tx, ty), zp = r["primary_tangent_xy"], float(cad.cam.primary_track_z_B)
            bl = br = "held"
            legs = ("draw_force's full-draw tangent points (this string x is past its range, the cams are held at full "
                    "draw)")
        # STR-HAND: the hand-over model's geometry (px2_twin.core.string_handover.drawn_half) on this sample's poses:
        # the CAR-W teeth as built and the nut seat; the more rearward stops the centre run, the other is wrapped while
        # it turns the cord; the centre run sits in the nut groove's play; straight in z to the cam track.
        dh = SH.drawn_half(xc if car_up else None, zc, xn if nut_up else None, zn, (tx, ty), zp, car=st_car, nut=sn)
        on_nut = dh["set"][0] == "nut"
        held_by = sn if on_nut else st_car
        x_h, z_h = dh["centre"]
        note = (f"STR-HAND drawing (string_handover.drawn_half): contact {'+'.join(dh['set'])}; centre run at x "
                f"{x_h:.3f}, z {z_h:.3f}; teeth seat (CAR-W as built: edge |y| {st_car.edge_y_B:g}, kink arc r "
                f"{st_car.kink_r_mm:g} about y {st_car.kink_y_B:g}) at x {xc:.3f} (carriage pose), nut seat at x "
                f"{'-' if xn is None else f'{xn:.3f}'} (nut pose, shot start); taut cord to {legs}")
        for side, sg, basis in (("left", 1.0, bl), ("right", -1.0, br)):
            pts = [(x, sg * y, z) for (x, y, z) in dh["points"]]
            src = "STR-HAND hand-over drawing (px2_twin.core.string_handover on the carriage and nut poses)"
            s.shapes[f"string_primary_{side}"] = Shape(points_B=pts, source=src, note=note, **_pv(basis))
        self._seat_channel(s, held_by, "STR-HAND: the support that holds the centre run (string_handover)",
                           _pv("derived"))
        self._sm_handover_channel(s, xc, dh["set"])
        want = "nut" if on_nut else "carriage"
        if s.string_holder != want and self.gaps is None:  # TIMELINE-GAPS names the holder from the same model
            s.notes.append(f"STR-HAND: latch_contact names '{s.string_holder}' as holder here; the hand-over model "
                           f"puts the centre run on the {held_by.name} seat (teeth seat x {xc:.3f}, nut seat x "
                           f"{'-' if xn is None else f'{xn:.3f}'}; contact {'+'.join(dh['set'])})")
        return (x_h, z_h)

    def _sm_jaws(self, s: CycleSample) -> None:
        """STRING-JAW: the shot's string drawn round the nut's jaws until the release model's nut lets it go, no further
        forward at the jaws than that nut's horn allows, then eased onto the sim's own line (cycle_smooth.jaw_half)."""
        left = s.shapes.get("string_primary_left")
        if self.gaps is None or left is None or s.scalars.get("time_s") is None:
            return
        rel = self.gaps.release(self)
        nock, T = left.points_B[0], left.points_B[-1]
        x0 = float(self.shot.out["dry_fire_timeline" if self.shot.mode == "dry_fire" else "timeline"][0]["nock_B"][0])
        k = cs_mod.jaw_weight(nock[0] - x0, rel.string_x(rel.events["string_clear_ms"]))
        if k <= 0.0:
            return
        opening = rel.at(float(s.scalars["time_s"].value) * 1e3)[0]
        n = seat("nut")
        pts = cs_mod.jaw_half(nock, min(nock[0], x0 + rel.horn_x(opening)), T, n.kink_y_B, n.kink_r_mm, k)
        note = (f"STRING-JAW drawing: round the nut's jaws until they let the string go (weight {k:.3f}), then the sim's "
                "straight line from the nock to the cam's tangent point; nock, bolt and forces are the sim's; cam wrap not drawn")
        for side, sg in (("left", 1.0), ("right", -1.0)):
            sh = s.shapes[f"string_primary_{side}"]
            s.shapes[f"string_primary_{side}"] = sh.model_copy(update={"points_B": [(x, sg * y, z) for x, y, z in pts], "note": note})

    def _sm_handover_channel(self, s: CycleSample, xc: float, cset: list[str]) -> None:
        """STR-HAND: the hand-over channel: contact set, tension and the force on each support, the nut's string
        torque, from the build's hand-over table (latch_contact.handover) at this carriage x in the forward stroke
        (latch.pull_away), latched in stow and trigger_pull; in the backward stroke the carriage holds it (draw_force's
        hook draw: forces not repeated here)."""
        S = s.scalars
        src = "px2_twin.core.string_handover (latch_contact.handover table)"
        S["string_contact_set"] = Scalar(value="+".join(cset), source=src, **_pv("derived"))
        if not self.ho:
            return
        seg = str(getattr(s, "segment", "") or "")
        if "pull_away" in seg or seg == "ease_off":  # ease_off: TIMELINE-GAPS, the carriage still on the rear stop
            r = SH.at(self.ho, xc)
        elif s.phase in ("stow", "trigger_pull"):
            r = self.ho["poses"][-1]
        else:
            return
        S["string_handover_phase"] = Scalar(value=r["phase"], source=src, **_pv("sim"))
        S["string_Tp_N"] = Scalar(value=float(r["Tp_N"]), unit="N", source=src, **_pv("sim"))
        S["string_on_carriage_N"] = Scalar(value=float(r["F_carriage_N"]), unit="N", source=src, **_pv("sim"))
        S["string_on_nut_N"] = Scalar(value=float(r["F_nut_N"]), unit="N", source=src, **_pv("sim"))
        S["nut_string_torque_Nmm"] = Scalar(value=float(r["nut_torque_Nmm"]), unit="N.mm", source=src,
                                            **_pv("sim"))

    def _sm_bolt_rail(self, s: CycleSample, origin: tuple[float, float, float], where: str,
                      basis: str = "adapter") -> None:
        """The bolt nocked on the string, on the rail, before the shot (no sim moves it there: a display placement)."""
        if self.shot.mode != "timeline":
            return  # dry fire: no bolt
        src = (f"TWIN-SMOOTH display: the {self.shot.bolt_gr:g} gr bolt nocked on the string, on the rail (nock end at "
               f"{where}, along +X); placed, not simulated: shot_dynamics moves it from release on")
        s.poses["bolt"] = RigidPose(origin_B=origin, axis_B=AXIS_XZ, angle_deg=0.0, source=src, **_pv(basis))
        s.scalars["bolt"] = Scalar(value="rigid", source=src, **_pv(basis))
        s.scalars["bolt_gr"] = Scalar(value=self.shot.bolt_gr, unit="gr", source="shot_dynamics (timeline_bolt_gr, "
                                      "the bolt it runs)")
        s.missing = [m for m in s.missing if m.item != "bolt"]

    def _sm_mark(self, s: CycleSample, w: float, what: str) -> None:
        s.scalars["blend_window"] = Scalar(value=w, unit="-", source=f"TWIN-SMOOTH blend window: {what}; drawing only, "
                                           "the values shown are this sample's own", **_pv("adapter"))
        s.notes.append(f"TWIN-SMOOTH blend window (weight {w:.3f}): {what}")

    def _sm_draw(self, s: CycleSample, a: CycleSample, b: CycleSample, w: float, src: str,
                 poses: tuple[str, ...]) -> None:
        """Draw state of s = a blended toward b by w (poses, the draw shapes). w 0: a's, held; w 1: b's exactly."""
        for k in poses:
            pa, pb = a.poses.get(k), b.poses.get(k)
            if pa is None or pb is None:
                continue
            if w <= 0.0:
                s.poses[k] = pa.model_copy(update={"source": f"{pa.source}; {src}", **_pv("held")})
            elif w >= 1.0:
                s.poses[k] = pb.model_copy(update={"source": f"{pb.source}; {src}", **_pv("adapter")})
            else:
                s.poses[k] = RigidPose(**cs_mod.blend_pose(pa, pb, w), source=src, **_pv("adapter"))
        for k in [k for k in s.shapes if cs_mod.is_draw_shape(k)]:
            del s.shapes[k]
        for k, sa in a.shapes.items():
            sb = b.shapes.get(k)
            if not cs_mod.is_draw_shape(k) or sb is None:
                continue
            pts = cs_mod.blend_polyline(sa.points_B, sb.points_B, w)
            s.shapes[k] = Shape(points_B=pts, source=src, note=(sa.note if w < 0.5 else sb.note),
                                **_pv("held" if w <= 0.0 else "adapter"))

    def _sm_release(self, seg: _Seg, c: float, s: CycleSample) -> None:
        r0, t0 = self._sm_ref("rel0"), self._sm_ref("shot0")
        c_free, c_end = self._sm_ref("c_free"), seg.meta.coord_end
        w = cs_mod.smoothstep((c - c_free) / (c_end - c_free)) if c_end > c_free and c > c_free else 0.0
        S = s.scalars
        sim_x = S.get("string_x_B")
        if sim_x is not None and r0.scalars.get("string_x_B") is not None and sim_x.value != r0.scalars["string_x_B"].value:
            s.notes.append(f"latch_contact's quasi-static string x in this frame: {float(sim_x.value):.3f} mm (holder "
                           f"{s.string_holder}); not drawn, see the TWIN-SMOOTH note")
        s.notes.append(cs_mod.RELEASE_WHY if self.gaps is None else self.gaps.RELEASE_NOTE)
        # values of the drawn state: the latched state's, held (one sample's numbers, never blended)
        for k in cs_mod.DRAW_SCALARS:
            if k in r0.scalars:
                v = r0.scalars[k]
                S[k] = v.model_copy(update={"source": f"{v.source} (latched state, first release frame, held: "
                                                      "TWIN-SMOOTH)", **_pv("held")})
        s.forces = [f for f in s.forces if not f.id.startswith(cs_mod.DRAW_FORCES)] + [
            f.model_copy(update={"source": f"{f.source} (latched state, held: TWIN-SMOOTH)", **_pv("held")})
            for f in r0.forces if f.id.startswith(cs_mod.DRAW_FORCES)]
        what = ((f"from latch_contact's frame {c_free:g} (the nut lets the string go) to the end of release: "
                 if self.gaps is None else "at the instant the sear breaks: ") + "draw_force's "
                f"static latched state (string x {float(r0.scalars['string_x_B'].value):.3f}, z "
                f"{float(r0.scalars['string_z_B'].value):.3f}) -> shot_dynamics at t = 0 (latched x "
                f"{float(t0.scalars['string_x_B'].value):.3f}, z {float(t0.scalars['string_z_B'].value):.3f}): two models "
                "of the same latched bow (kink basis, latched x and nock z)")
        src = ("draw_force latched state (first release frame), held: TWIN-SMOOTH" if w <= 0.0 else
               f"TWIN-SMOOTH blend {w:.3f}: draw_force latched state -> shot_dynamics t = 0")
        self._sm_draw(s, r0, t0, w, src, cs_mod.DRAW_POSES)
        if w > 0.0:
            self._sm_mark(s, w, what)
        p0 = (float(r0.scalars["string_x_B"].value), 0.0, float(r0.scalars["string_z_B"].value))
        pb = t0.poses.get("bolt")
        origin = tuple(cs_mod._lerp(p0, pb.origin_B, w)) if (pb is not None and w > 0.0) else p0
        self._sm_bolt_rail(s, origin, "the drawn string point (latched, held; blended to shot_dynamics' bolt_x_B at t = 0 "
                           "in the window)", basis="held" if w <= 0.0 else "adapter")

    def _sm_loop(self, c: float, s: CycleSample) -> None:
        """return.rest: from the last shot sample (u 1) to the rest state, over the dwell (the loop back)."""
        e = self._sm_ref("end")
        w = cs_mod.smoothstep(c)
        if w >= 1.0:
            return
        what = (f"loop back: the last shot sample ({e.phase}.{e.segment}, t "
                f"{float(e.scalars['time_s'].value) * 1e3:.2f} ms; nut, sear, trigger as fired) -> the rest state "
                "(string at brace, nut open at latch_contact's start), over the rest dwell; no sim covers the reset "
                "between two shots")
        self._sm_draw(s, e, s.model_copy(deep=True), w, f"TWIN-SMOOTH blend {w:.3f}: {what}",
                      cs_mod.DRAW_POSES + cs_mod.TRIGGER_POSES)
        self._sm_mark(s, w, what)

    def _shot_state(self, s: CycleSample, sh: dict[str, Any]) -> None:
        """Cams, limb tips, limbs, string legs, tensions and loads from one shot_dynamics timeline row."""
        cad, dsg, sd = self.cad, self.design, self.shot
        S, P, Sh = s.scalars, s.poses, s.shapes
        src = "shot_dynamics"
        mir = "shot_dynamics (mirrored: left/right symmetry assumed)"
        pv, mpv = _pv("sim"), _pv("mirrored")
        dpv = _pv("derived")
        past = float(sh["beta_mm"]) < 0.0
        held_pv = _pv("held")
        t_xy = sh.get("string_tangent_xy_B")  # DRYFIRE-RING: a dry fire past the brace crossing
        if past:
            s.notes.append("bow past brace (beta < 0): " + (
                "cam axle, cam and tip angles from the solved past-brace poses; the drawing keeps" if t_xy else
                "shot_dynamics extrapolates the cam axle, cam and tip angles linearly in beta and keeps")
                           + f" the brace limb shape{'' if t_xy else ', string tangent point'} and limb stress (held); the cable's end is the "
                           "tangent to its disc at the cam's place; "
                           "the limb-tip origin is placed from the axle and the tip angle")
        if t_xy and float(sh["Tp_N"]) <= 0.0:
            s.notes.append("the string is slack here (no tension): drawn straight, a drawing and not a result")
        S["time_s"] = Scalar(value=sh["time_s"], unit="s", source=src)
        for k, unit, name in (("Tp_N", "N", "Tp_N"), ("Ts_N", "N", "Ts_N"), ("beta_mm", "mm", "beta_mm"),
                              ("tip_deg", "deg", "limb_tip_deg"), ("cam_phi_deg", "deg", "cam_phi_deg")):
            S[name] = Scalar(value=sh[k], unit=unit, source=src, **pv)
        # TWIN-CHK item 5: the nock's speed is shot_dynamics' own v_nock_mps column (exported since 1.2.1). Before, the
        # dry fire showed v_bolt_mps, 0 with no bolt. A run without the column (older cache) says so, no value.
        if sh.get("v_nock_mps") is not None:
            S["v_nock_mps"] = Scalar(value=sh["v_nock_mps"], unit="m/s",
                                     source=src + " (v_nock_mps: the nock's speed, forward positive"
                                     + ("; dry fire, no bolt)" if sd.mode == "dry_fire" else ")"), **pv)
        elif sd.mode == "dry_fire":
            s.missing.append(Missing(item="v_nock_mps", reason="this shot_dynamics run predates the v_nock_mps "
                                     "export (version < 1.2.1)", owner="shot_dynamics"))
        for k, unit in (("limb_sigma_MPa", "MPa"), ("limb_strain_pct", "%")):
            if sh.get(k) is not None:
                S[k] = Scalar(value=sh[k], unit=unit, source=src + (" (brace value, held)" if past else ""),
                              **(held_pv if past else pv))
        s.missing.append(Missing(item="string force on the nock / bolt, energy items per sample",
                                 reason="shot_dynamics exports Tp, Ts and the loads on the cam and the limb per "
                                 "sample; the force on the nock and the energy partition are per shot only (rows)",
                                 owner="shot_dynamics (BAL-03)"))
        ax, ay = sh["axle_xy_B"]
        z_ax = cad.cam.axle_z_B
        P["cam_left"] = RigidPose(origin_B=(ax, ay, z_ax), axis_B=AXIS_XY, angle_deg=float(sh["cam_phi_deg"]),
                                  source=src, **pv)
        P["cam_right"] = RigidPose(origin_B=(ax, -ay, z_ax), axis_B=AXIS_XY, angle_deg=-float(sh["cam_phi_deg"]),
                                   source=mir, **mpv)
        tip = float(sh["tip_deg"])
        limb = sh["limb_xy_B"]
        if past:
            ox, oy = self.limb_frame.axle_offset_local
            a = math.radians(tip)
            tx, ty = ax - (ox * math.cos(a) - oy * math.sin(a)), ay - (ox * math.sin(a) + oy * math.cos(a))
            tsrc, tpv = src + " (origin from the axle and the tip angle, axle_offset_local of draw_force's limb frame)", dpv
        else:
            tx, ty = limb[-1]
            tsrc, tpv = src, pv
        P["limb_tip_left"] = RigidPose(origin_B=(tx, ty, z_ax), axis_B=AXIS_XY, angle_deg=tip, source=tsrc, **tpv)
        P["limb_tip_right"] = RigidPose(origin_B=(tx, -ty, z_ax), axis_B=AXIS_XY, angle_deg=-tip, source=mir, **mpv)
        zc = list(cad.limb.z_centres_B)
        names = ["upper", "lower"] if len(zc) == 2 else [f"z{i}" for i in range(len(zc))]
        lsrc = src + (" (brace shape, held past brace)" if past else "")
        for nm, z in zip(names, zc):
            Sh[f"limb_left_{nm}"] = Shape(points_B=[(p[0], p[1], z) for p in limb], source=lsrc,
                                          **(held_pv if past else pv))
            Sh[f"limb_right_{nm}"] = Shape(points_B=[(p[0], -p[1], z) for p in limb], source=mir, **mpv)
        x, ky, z = (float(v) for v in sh["nock_B"])
        ptan, stan = sh.get("primary_tangent_xy_B"), sh.get("secondary_tangent_xy_B")
        zp, zs2 = cad.cam.primary_track_z_B, cad.cam.secondary_track_z_B
        post = dsg.limbs_strings.secondary_post_B
        spv_ = held_pv if past else dpv
        u_p, u_what = tuple(sh["u_primary_xy"]) if sh.get("u_primary_xy") else None, None
        if t_xy and ptan is not None:
            ptan = tuple(t_xy)
            d = (x - ptan[0], ky - ptan[1])
            u_p = (d[0] / math.hypot(*d), d[1] / math.hypot(*d))
            u_what = (" (value; drawn along the string: the cam loads use the static bow's string direction, their peaks "
                      "within about 10 %)")
        if ptan is not None and stan is not None:
            note = (f"nock centre (y 0) -> nock kink (y {ky:g}, shot_dynamics' nock) -> the static family's cam "
                    "tangent point at this beta; cam wrap not drawn; the string's stretch is in Tp, not in the shape"
                    + ("; past brace the tangent point is the brace one (held)" if past else "")) if not t_xy else (
                    f"nock centre (y 0) -> nock kink (y {ky:g}) -> where the string leaves the cam for this nock and bow "
                    "state; drawn straight, slack included; cam wrap not drawn")
            # STRING-RUB: the cable's drawn end follows the cam past brace; its force below keeps the sim's point
            cab = cable_end_past_brace(post, (ax, ay), self.df.by_string.rows[0]) if past else stan
            for side, sg, pv_s, ssrc in (("left", 1.0, spv_, src), ("right", -1.0, mpv, mir)):
                Sh[f"string_primary_{side}"] = Shape(
                    points_B=[(x, 0.0, z), (x, sg * ky, z), (ptan[0], sg * ptan[1], zp)], source=ssrc, note=note,
                    **pv_s)
                Sh[f"cable_secondary_{side}"] = Shape(
                    points_B=[(post[0], sg * post[1], zs2), (cab[0], sg * cab[1], zs2)], source=ssrc,
                    note="past brace: tangent from the post to the cable's disc at the cam's place now" if past else "",
                    **pv_s)
            tsrc2 = src + (u_what or " (value and direction: the u_primary / u_secondary its loads use)")
            self._tension_forces(s, float(sh["Tp_N"]), float(sh["Ts_N"]), tuple(ptan), u_p,
                                 tuple(stan), tuple(sh["u_secondary_xy"]), tsrc2, pv, mir)
        else:
            s.missing.append(Missing(item="string legs, string_tension, cable_tension arrows",
                                     reason="the shot_dynamics output predates 1.2.0: no tangent points or load "
                                     "directions in its timeline", owner="shot_dynamics"))
        self._pin_tip_forces(
            s, tuple(sh["pin_load_xy_N"]), tuple(sh["clamp_load_xy_N"]), (ax, ay), (tx, ty), src, pv, mir,
            "the cam on its axle pin: strings on the cam less the cam's inertia (shot_dynamics pin_load_xy_N)",
            "the tip assembly on the limb at the clamp: the pin load less the tip rest's inertia (shot_dynamics "
            "clamp_load_xy_N); both limbs of the side together")

    # ---- timeline -------------------------------------------------------

    def parts(self) -> list[PartInfo]:
        g, dsg = self.lc.geometry, self.design
        lv = dsg.lever
        return [
            PartInfo(id="lever", label="Cocking lever (crank)", kind="rigid_xz",
                     reference="angle 0 = crank line pivot->midarm joint along +X",
                     geometry_ref={"pivot_B": lv.pivot_B, "crank_radius_mm": lv.crank_radius_mm,
                                   "grip_radius_mm": lv.grip_radius_mm}, source="design.lever"),
            PartInfo(id="midarm", label="Midarm", kind="rigid_xz",
                     reference="origin = lever joint; angle 0 = joint->rear pin along +X",
                     geometry_ref={"length_mm": lv.midarm_length_mm}, source="design.lever"),
            PartInfo(id="carriage", label="Carriage (slider)", kind="rigid_xz",
                     reference="frame C: origin rear pin, upright, x forward, z up (frames.c_to_b)",
                     geometry_ref={"front_pin_C": (dsg.carriage.dx, dsg.carriage.zF - dsg.carriage.zR),
                                   "closer_rod_C": dsg.carriage.closer_rod_C,
                                   "string_seat_C": (dsg.carriage.hx, dsg.carriage.zs - dsg.carriage.zR),
                                   "slider_poly_C": g["slider_poly_C"],
                                   "bushings_C": g["bushings_C"],
                                   "bushings_C_max_dev_mm": round(g["bushings_C_max_dev_mm"], 4),
                                   "plate_local_with_bridge_C": self.sk.plate_local_with_bridge_C},
                     source="design.carriage, latch_contact, stow_kinematics"),
            PartInfo(id="nut", label="Nut", kind="rigid_xz",
                     reference="nut_poly_rel_B about nut_pivot_B at angle 0 (sim pivot z 17.0; CAD pivot z 16.0 is "
                     "open item CAD-02)",
                     geometry_ref={"pivot_B": g["nut_pivot_B"], "poly_rel_B": g["nut_poly_rel_B"],
                                   "nut_pivot_cad_B": self.cad.latch.nut_pivot_cad_B}, source="latch_contact"),
            PartInfo(id="sear", label="Sear", kind="rigid_xz",
                     reference="sear_poly_rel_B about sear_pivot_B at angle 0"
                     + ("; sear_vs_nut_rings_rel_B: the closed rings of the forked sear that the nut meets (latch_contact "
                        "geometry['sear_vs_nut']), same pivot and pose; the nut-sear contact point lies on them, not "
                        "on poly_rel_B" if g.get("sear_vs_nut_rings_rel_B") else ""),
                     geometry_ref={"pivot_B": g["sear_pivot_B"], "poly_rel_B": g["sear_poly_rel_B"],
                                   **({"sear_vs_nut_rings_rel_B": g["sear_vs_nut_rings_rel_B"]}
                                      if g.get("sear_vs_nut_rings_rel_B") else {})},
                     source="latch_contact"),
            PartInfo(id="trigger", label="Trigger", kind="rigid_xz",
                     reference="trigger_poly_rel_B about trigger_pivot_B at angle 0",
                     geometry_ref={"pivot_B": g["trigger_pivot_B"], "poly_rel_B": g["trigger_poly_rel_B"]},
                     source="latch_contact"),
            PartInfo(id="cam_left", label="LeftCam (+Y)", kind="rigid_xy",
                     reference="cam local profile placed by frames.cam_to_b(axle, phi)",
                     geometry_ref={"primary_local_xy": self.df.cam_primary_local_xy,
                                   "secondary_local_xy": self.df.cam_secondary_local_xy,
                                   "primary_track_z_B": self.cad.cam.primary_track_z_B,
                                   "secondary_track_z_B": self.cad.cam.secondary_track_z_B},
                     cad_components=["A. Cam-1/LeftCam-1"], source="draw_force"),
            PartInfo(id="cam_right", label="RightCam (-Y)", kind="rigid_xy",
                     reference="mirror (y -> -y) of the LeftCam local profile; angle = -phi",
                     geometry_ref={}, cad_components=["MirrorA. Cam-3/MirrorLeftCam-1"],
                     source="draw_force (mirrored)"),
            PartInfo(id="limb_tip_left", label="Limb-tip clamp assembly, left (+Y)", kind="rigid_xy",
                     reference="origin = last point of the limb centreline (x, y) at the cam axle z; angle = "
                     "draw_force tip_deg (direction of the limb tip in the XY plane, 0 = along +X). Everything "
                     "clamped on the limb tips rides this pose, not the cam pose: limb clamps, clamp spacers, "
                     "the 6X25 cam axle and their screws. The cam axle is at axle_offset_local in this frame",
                     geometry_ref={"axle_offset_local": self.limb_frame.axle_offset_local},
                     cad_components=["A. Cam-1 (every component except LeftCam-1): LimbClamp-1/2, "
                                     "ExtLimbClamp-1/2, LimbClampSpacer-1/2, 6X25-1, screws, nuts, washers"],
                     source="draw_force"),
            PartInfo(id="limb_tip_right", label="Limb-tip clamp assembly, right (-Y)", kind="rigid_xy",
                     reference="mirror (y -> -y) of limb_tip_left; angle = -tip_deg",
                     geometry_ref={"axle_offset_local": [self.limb_frame.axle_offset_local[0],
                                                         -self.limb_frame.axle_offset_local[1]]},
                     cad_components=["MirrorA. Cam-3 (every component except MirrorLeftCam-1)"],
                     source="draw_force (mirrored)"),
            PartInfo(id="limbs", label="Limbs (4)", kind="flexible",
                     reference="shapes limb_<left|right>_<upper|lower>: elastica centreline, 31 points",
                     geometry_ref={"z_centres_B": self.cad.limb.z_centres_B}, source="draw_force"),
            PartInfo(id="string", label="Primary string and secondary cables", kind="flexible",
                     reference="shapes string_primary_<left|right> (nock centre y = 0 -> hook pin wrap -> cam "
                     "tangent point), cable_secondary_<left|right> (post -> tangent point): straight legs, "
                     "no cam wrap",
                     geometry_ref={"hook_pin_y_B": self.cad.hook_pin_y_B, "hook_pin_r_mm": self.cad.hook_pin_r_mm},
                     source="draw_force"),
            self._bolt_part(),
        ] + ([PartInfo(id=pid, label=f"iglidur cushion on the {what}", kind="rigid_xz",
                       reference=f"origin = the {what} centre (y 0); angle 0 = long axis along +X; turned to the "
                       "tangent of the slot path there (TWIN-COCK display placement, cycle_smooth.cushion_poses)",
                       source="carriage pose + stow_kinematics paths")
              for pid, what in cs_mod.CUSHIONS.items()] if self.smooth else [])

    def _bolt_part(self) -> PartInfo:
        sd = self.shot
        if sd is None or sd.mode != "timeline":
            return PartInfo(id="bolt", label="Bolt", kind="not_simulated", reference="none",
                            source="none (BAL-03/BAL-05)" if sd is None else "none: dry fire, no bolt")
        r = sd.row
        return PartInfo(id="bolt", label=f"Bolt ({sd.bolt_gr:g} gr)", kind="rigid_xz",
                        reference="origin = the nock end of the bolt (shot_dynamics bolt_x_B, y 0, the nock's z); "
                        "angle 0 = the bolt along +X from it. "
                        + ("Pose from stow.tilt (nocked on the string on the rail, TWIN-SMOOTH display placement) "
                           "through release, launch and after_shot, ring-down included (the run's bolt_x_B, in flight)"
                           if self.smooth else "Pose in launch and after_shot only")
                        + "; no bolt geometry in the CAD (BAL-08)",
                        geometry_ref={"bolt_gr": sd.bolt_gr, "bolt_g": r["bolt_g"], "t_exit_ms": r["t_exit_ms"],
                                      "v_bolt_mps": r["v_bolt_mps"]},
                        source="shot_dynamics")

    def _seams(self) -> list[Seam]:
        out: list[Seam] = []
        if self.shot is not None:
            out.extend(self._shot_seams())
        pairs = [(self.segs[i], self.segs[i + 1]) for i in range(len(self.segs) - 1)]
        pairs.append((self.segs[-1], self.segs[0]))  # cycle wrap: after_shot -> return
        for a, b in pairs:
            sa = self.sample_segment(a, a.meta.coord_end, u=a.meta.u1)
            sb = self.sample_segment(b, b.meta.coord_start, u=b.meta.u0 if b is not self.segs[0] else 1.0)
            label = f"{a.meta.phase}.{a.meta.name} -> {b.meta.phase}.{b.meta.name}"
            for part in sorted(set(sa.poses) & set(sb.poses)):
                pa, pb = sa.poses[part], sb.poses[part]
                for qn, va, vb, unit in (("origin_x", pa.origin_B[0], pb.origin_B[0], "mm"),
                                         ("origin_y", pa.origin_B[1], pb.origin_B[1], "mm"),
                                         ("origin_z", pa.origin_B[2], pb.origin_B[2], "mm"),
                                         ("angle", pa.angle_deg, pb.angle_deg, "deg")):
                    if abs(vb - va) > SEAM_TOL:
                        out.append(Seam(u=b.meta.u0, between=label, quantity=f"{part}.{qn}", before=va, after=vb,
                                        delta=vb - va, unit=unit, note=f"{pa.source} -> {pb.source}"))
            for k in ("string_x_B", "string_z_B"):
                if k in sa.scalars and k in sb.scalars:
                    va, vb = float(sa.scalars[k].value), float(sb.scalars[k].value)
                    if abs(vb - va) > SEAM_TOL:
                        out.append(Seam(u=b.meta.u0, between=label, quantity=k, before=va, after=vb, delta=vb - va,
                                        unit="mm", note=f"{sa.scalars[k].source} -> {sb.scalars[k].source}"))
        if self.shot is not None:
            self._mark_replayed_travel(out)
        if self.smooth:
            for sm in out:
                if sm.between == "release.release -> launch.launch" or sm.between.endswith("-> return.rest"):
                    sm.kind = "blended"
                    sm.note = (f"{sm.note}. TWIN-SMOOTH: values differ here (two models / the reset between shots); "
                               "the drawing is blended over the marked window (scalar blend_window) on the "
                               + ("release side" if sm.between.startswith("release") else "rest dwell after the loop"))
        return out

    def _mark_replayed_travel(self, seams: list[Seam]) -> None:
        """TWIN-CHK item 6: release -> launch, string x. latch_contact's fire frames move the string quasi-statically
        (no time, no inertia) along the opening nut until it is free, and on to the sim's last frame; shot_dynamics
        then starts the power stroke in time from its latched x, with the nut taken as out of the way at t = 0. The
        first millimetres of travel are described twice, so the string seems to jump back. Nothing is recomputed:
        the seam is marked (kind "replayed_travel") and its note splits the jump into the replayed travel and the
        two models' latched-x difference."""
        if self.smooth:
            return  # TWIN-SMOOTH: release is drawn at the latched state, the travel is not replayed (seam kind blended)
        rows = self.lc.release.rows
        x0 = float(rows[0]["string_B"][0])
        free = next((r for r in rows if r.get("holder") == "free"), None)
        for sm in seams:
            if sm.between != "release.release -> launch.launch" or sm.quantity != "string_x_B":
                continue
            sm.kind = "replayed_travel"
            sm.note = (
                f"Same travel twice, not a motion back. release: latch_contact's fire frames, quasi-static (no time): "
                f"the string rides the opening nut from x {x0:.3f}"
                + (f", is free at nut {float(free['nut_deg']):.2f} deg (x {float(free['string_B'][0]):.3f})"
                   if free is not None else "")
                + f" and ends at x {sm.before:.3f} ({sm.before - x0:+.3f} mm). launch: shot_dynamics' power stroke in "
                f"time from its latched x {sm.after:.3f} (the nut taken as gone at t = 0: no nut inertia or "
                f"friction). Of the {sm.delta:+.3f} mm jump, {x0 - sm.before:+.3f} mm is that travel replayed and "
                f"{sm.after - x0:+.3f} mm the two latched x (shot: the build definition's; latch_contact: its own "
                f"frame). Display: show release as the nut opening, launch as the stroke from rest")

    def _shot_seams(self) -> list[Seam]:
        """release -> launch (TWIN-5): the energy the shot starts from against the static state shown at the end of
        release. The string x / z and pose jumps at the same boundary are found by the generic loop of _seams."""
        rel = next(g for g in self.segs if g.meta.phase == "release")
        lau = next(g for g in self.segs if g.meta.phase == "launch")
        sa = self.sample_segment(rel, rel.meta.coord_end, u=rel.meta.u1)
        sd = self.shot.out
        if "limb_energy_J" not in sa.scalars:
            return []
        u_b = self.df.by_string.rows[0]["U_J"]  # brace row
        # STRETCH-ON: the shot starts from the limbs' and the strings' energy, so the held state counts both
        before = (float(sa.scalars["limb_energy_J"].value) - float(u_b)
                  + self.df.strings_J(float(sa.scalars["Tp_N"].value), float(sa.scalars["Ts_N"].value)))
        after = float(sd["E_shot_J"])
        x_l = float(sd["latched_string_x_B"])
        same_x = ""
        if self.df.by_string.in_range(-x_l, tol=1e-6):
            r_l = self.df.by_string.at(-x_l)
            e_l = float(r_l["U_J"]) - float(u_b) + self.df.strings_J(float(r_l["Tp_N"]), float(r_l["Ts_N"]))
            same_x = (f". Of the jump, the string x: draw_force at the shot's latched x gives {e_l:.4f} J; the rest "
                      f"({after - e_l:+.4f} J) is the kink basis (hook pins in draw_force, the nut in shot_dynamics)")
        return [Seam(u=lau.meta.u0, between="release.release -> launch.launch", quantity="bow_energy_above_brace_J",
                     before=before, after=after, delta=after - before, unit="J",
                     note=(f"before: draw_force's limb {'' if self.df.stretch is None else 'and string '}energy above brace at latch_contact's last fire-frame string x "
                           f"{float(sa.scalars['string_x_B'].value):.3f} (hook-pin kink {self.cad.hook_pin_y_B}, held "
                           f"static state); after: shot_dynamics E_shot_J at its latched x "
                           f"{x_l:.3f}, basis: {sd['E_shot_basis']}{same_x}"))]

    def _snap_curve_entry(self, samples: list[CycleSample]) -> list[CycleSample]:
        """TWIN-FIX4 item 0b: in each stow_progress segment (catch.unstow, stow.tilt), the uniform sample nearest the
        front stow curve's entry (stow_kinematics' last upright key: the front pin at the curve's top, tilt 0) is taken
        at that key instead. The carriage tilt is 0 up to the entry and grows from there, so a sample pair straddling
        it blended the cushion's angle linearly into the straight slot (front cushion 1.18 deg off the slot tangent at
        the 166 -> 167 midpoint on p2_sized, limit 1.0). Same count and order of samples; only that sample's u moves
        (by under half a grid step)."""
        rows = self.sk.by_progress.rows
        up = [r for r in rows if abs(float(r["tilt_deg"])) < 1e-12]
        if not up or len(up) == len(rows):
            return samples
        c_in = float(up[-1]["progress"])
        out = list(samples)
        for seg in self.segs:
            if seg.meta.coord_name != "stow_progress" or not seg.meta.simulated:
                continue
            u_in = self._u_of(seg, c_in)
            idx = [i for i, s in enumerate(out) if seg.meta.u0 < s.u < seg.meta.u1]
            if not idx:
                continue
            i = min(idx, key=lambda k: abs(out[k].u - u_in))
            lo = out[i - 1].u if i > 0 else seg.meta.u0
            hi = out[i + 1].u if i + 1 < len(out) else seg.meta.u1
            if lo < u_in < hi and abs(out[i].u - u_in) > 1e-12:
                out[i] = self.sample_segment(seg, c_in)
        return out

    def _dense_shot(self, samples: list[CycleSample]) -> list[CycleSample]:
        """TWIN-SMOOTH: shot_dynamics' own samples added inside the timed shot segments (launch, after-shot, ring-down),
        thinned to DENSE_TOL_MM (cycle_smooth.thin_keys), merged in u order with the uniform ones."""
        tr = self.shot.track
        row_of = dict(zip(tr.keys, tr.rows))
        have = {round(s.u, 9) for s in samples}
        extra = []
        for seg in self.segs:
            if seg.meta.coord_name != "time_s" or not seg.meta.simulated:
                continue
            keys = [k for k in seg.keys if k in row_of]
            take = cs_mod.thin_keys(keys, [row_of[k] for k in keys])
            if self.gaps is not None:  # TIMELINE-GAPS: and the ones the opening nut and sear need
                take = sorted(set(take) | set(self.gaps.extra_keys(self, keys)))
            for c in take:
                s = self.sample_segment(seg, c)
                if round(s.u, 9) not in have and seg.meta.u0 <= s.u < seg.meta.u1:
                    have.add(round(s.u, 9))
                    extra.append(s)
        return sorted(samples + extra, key=lambda s: s.u)

    def _on_stored_states(self, samples: list[CycleSample]) -> list[CycleSample]:
        """PLAY-SHOT-AGREE: in the timed shot segments and while the latch closes, a uniform sample moves to the sim's
        nearest stored state (one sample per state), by at most half a stored step: 25 us in the shot, 100 us in the
        ring-down, half a latch_contact frame. It then carries the sim's own numbers. Between two stored states it carried
        their straight line, which cuts across a fast change: a cable 4.4 N off at 18.31 ms, the nut 0.17 deg off where it
        leaves its open stop. Segment ends are stored states already; every other segment is as it was."""
        out: list[CycleSample] = []
        have: set[float] = set()
        for s in samples:
            seg = self._seg_at(s.u)
            m = seg.meta
            if m.simulated and (m.coord_name == "time_s" or (m.phase, m.name) == ("latch", "close")) and m.u0 < s.u < m.u1:
                keys = [k for k in seg.keys if m.u0 < self._u_of(seg, k) < m.u1]
                if keys:
                    k = min(keys, key=lambda c: abs(c - s.coord_value))
                    if k != s.coord_value:
                        s = self.sample_segment(seg, k)
            if round(s.u, 9) not in have:
                have.add(round(s.u, 9))
                out.append(s)
        return out

    def native_samples(self) -> list[CycleSample]:
        out: list[CycleSample] = []
        for seg in self.segs:
            keys = seg.keys
            for c in keys:
                out.append(self.sample_segment(seg, c))
        return out

    def timeline(self, n: int | None = None, include_shapes: bool = True) -> CycleTimeline:
        """Full timeline. n=None: every native sim sample; n>=2: n samples uniform in u."""
        if n is None:
            samples = self.native_samples()
        else:
            n = max(2, int(n))
            samples = [self.sample(i / (n - 1)) for i in range(n)]
            if self.smooth:
                samples = self._snap_curve_entry(samples)
                samples = self._on_stored_states(samples)
                samples = self._dense_shot(samples)
        events: list[CycleEvent] = []
        prev = None
        for s in (self.native_samples() if n is not None else samples):
            if prev is not None and s.string_holder != prev.string_holder:
                msg = (f"string now held by {s.string_holder}" if s.string_holder is not None
                       else "string state not simulated from here")
                events.append(CycleEvent(u=s.u, phase=s.phase, source=s.scalars["string_holder"].source, msg=msg))
            prev = s
        for seg in self.segs:
            events.append(CycleEvent(u=seg.meta.u0, phase=seg.meta.phase, source="cycle",
                                     msg=f"segment {seg.meta.phase}.{seg.meta.name} starts"))
        if any(g.meta.phase == "catch" for g in self.segs):  # TWIN-TRUTH-FIX: a step of the hand, on the bench card, not of a sim
            events.append(CycleEvent(u=self.segs[0].meta.u0, phase=self.segs[0].meta.phase, source="bench card", msg=NUT_OPEN_STEP))
        if self.shot is not None:
            lau = next(g for g in self.segs if g.meta.phase == "launch")
            r = self.shot.row
            msg = (f"bolt leaves the string at t {r['t_exit_ms']:.4f} ms (shot_dynamics t_exit_ms, last of "
                   f"{r['separations']} separations), {r['v_bolt_mps']:.2f} m/s" if self.shot.mode == "timeline" else
                   f"dry fire: the nock crosses brace at t {r['t_exit_ms']:.4f} ms, {r['v_bolt_mps']:.2f} m/s; "
                   + ("the ring-down run goes on from there" if self.shot.ring_keys else "shot_dynamics stops there"))
            events.append(CycleEvent(u=lau.meta.u1, phase="launch", source="shot_dynamics", msg=msg))
        events.sort(key=lambda e: e.u)
        if not include_shapes:
            samples = [s.model_copy(update={"shapes": {}}) for s in samples]
        return CycleTimeline(
            contract_version=CONTRACT_VERSION,
            preset_name=self.preset_name,
            cad_version=self.cad.version,
            sim_versions=self.sim_versions,
            phases=list(PHASES),
            parts=self.parts(),
            segments=[s.meta for s in self.segs],
            seams=self._seams(),
            events=events,
            point_results=self._point_results(),
            samples=samples,
        )

    def _point_results(self) -> list[PointResult]:
        out = [self._shot_point_result()] if self.shot is not None else []
        return out + self._slider_beam_point_results()

    def _shot_point_result(self) -> PointResult:
        """TWIN-5: the shot's run maxima and its brace-crossing loads as shot_dynamics computed them, every step
        (the timeline keeps one record in five, 50 us apart, so a sample can miss a peak). Placed at the timeline
        sample nearest the Tp peak."""
        sd = self.shot
        r = sd.row
        src = "shot_dynamics"
        vals: dict[str, Scalar] = {}
        for k, unit in (("v_bolt_mps", "m/s"), ("t_exit_ms", "ms"), ("t_end_ms", "ms"), ("Tp_peak_N", "N"),
                        ("Tp_peak_t_ms", "ms"), ("Ts_peak_N", "N"), ("Ts_peak_t_ms", "ms"), ("axle_peak_N", "N"),
                        ("axle_peak_t_ms", "ms"), ("clamp_peak_N", "N"), ("clamp_peak_t_ms", "ms"),
                        ("Tp_peak_launch_N", "N"), ("Ts_peak_launch_N", "N"), ("axle_peak_launch_N", "N"),
                        ("clamp_peak_launch_N", "N")):
            if r.get(k) is not None:
                vals[k] = Scalar(value=r[k], unit=unit, source=src)
        for k, v in (r.get("at_brace") or {}).items():
            unit = "ms" if k.endswith("_ms") else ("m/s" if k.endswith("_mps") else "N")
            vals[f"at_brace_{k}"] = Scalar(value=v, unit=unit, source=src + " (at_brace: the nock's brace crossing)")
        vals["E_shot_J"] = Scalar(value=sd.out["E_shot_J"], unit="J", source=src)
        t_pk = float(r["Tp_peak_t_ms"]) * 1e-3
        keys = sd.track.keys
        t_near = min(keys, key=lambda k: abs(k - t_pk))
        seg = next(g for g in self.segs if g.meta.phase in ("launch", "after_shot") and g.meta.simulated
                   and t_near in g.keys)
        what = f"{sd.bolt_gr:g} gr bolt" if sd.mode == "timeline" else "dry fire, no bolt"
        what += f", string EA {float(sd.out['ea_N']) / 1e3:g} kN (assumed)"
        return PointResult(sim="shot_dynamics", u=self._u_of(seg, t_near), phase=seg.meta.phase,
                           where=(f"{what}: run maxima over every integration step (ShotRow), placed at the timeline "
                                  f"sample nearest the Tp peak (t {t_near * 1e3:.4f} ms against {t_pk * 1e3:.4f} ms); "
                                  "a timeline sample can sit below them by up to one 50 us step"),
                           values=vals)

    def _slider_beam_point_results(self) -> list[PointResult]:
        if self.sb is None:
            return []
        draw = self.sb["draw_mm"]
        x_str = self.df.brace_x_B - draw
        x_r = x_str - self.design.carriage.hx
        u = None
        phase = None
        for seg in self.segs:
            if seg.meta.name == "draw" and seg.meta.coord_end <= x_r <= seg.meta.coord_start:
                u, phase = self._u_of(seg, x_r), "draw"
        if u is None:
            close = next(s for s in self.segs if s.meta.name == "close")
            xs = [fr["rear_pin_B"][0] for fr in self.lc.close.rows]
            i = min(range(len(xs)), key=lambda k: abs(xs[k] - x_r))
            u, phase = self._u_of(close, float(i)), "latch"
        return [PointResult(sim="slider_beam", u=u, phase=phase,
                            where=f"draw {draw:.3f} mm (rear pin x {x_r:.3f}, carriage_statics convention); "
                            "u is the nearest latch frame by rear-pin x when the pose is inside the latch window",
                            values=self.sb["values"], line_contacts=self.sb["line_contacts"])]
