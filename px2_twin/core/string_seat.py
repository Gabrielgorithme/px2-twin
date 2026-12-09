"""STR-SEAT: the one function that says what holds the primary string and where it bends.

Gabriel (12-05): "The sliders are way wider than the nut, so the string has more tension in it during latching than
after the carriage slides back forwards." Two seats hold the primary string between brace and the shot:

- ``sliders``: the carriage side plates PlateSliderV3 / PlateSliderV3_M (the "sliders" of A. Slider). From the first
  touch at brace, through full draw, to the rear stop and until the nut takes the string. The cord bears on the
  rear-facing hook notch of each plate (faces |y| 8.1 to 10.0) and leaves each plate at its OUTER face, |y| 10.000,
  turning forward round a sharp 90 deg edge (CAD-11, data/cad_snapshots/2026-12-01_cam_grooves_hooks.json
  ``hooks.what_the_string_touches``, ``edge_break`` sharp). Between the plates the cord is straight along y.
- ``nut``: the frozen one-piece NutV2 (DESIGN_LOCK 3), once latch_contact hands the string over during the carriage's
  forward pull-away, and until the shot. The cord lies in the r2.25 groove and leaves the nut at its side faces,
  |y| 3.3125 (ground width 6.60-6.65, nominal 6.625; CAD-D1 face check at z 3.3125), turning forward round the R0.5
  roll-out (Fillet4 D1 0.5, CAD-D1) at each face.

The cord is STR-SIZE's served primary (data/string_spec.json: 10 strands Dynaflight 97, Halo .017 centre serving),
not the CAD's 3 mm placeholder cylinder: its centreline sits ``offset`` = 1.336 mm (band 1.25-1.423) from every
surface it touches. Where the cord turns round an edge of radius r_e, its centreline is an arc of radius
r_e + offset about the edge's centre; that arc is exactly draw_force's kink model (centre y = ``kink_y``, radius
``kink_r``, centre run at x = arc centre x - kink_r). So:

    sliders: kink_y = 10.000 - 0   = 10.000, kink_r = 0   + 1.336 = 1.336
    nut:     kink_y = 3.3125 - 0.5 =  2.8125, kink_r = 0.5 + 1.336 = 1.836

Before STR-SEAT the sims used (y, r) = (10.0, 1.5) on the hooks (outer face, Ø3 cord), (3.5236, 1.5) on the nut (the
CAD Load string's kink of 2026-12-01, a 6.8 mm NutV2 and a Ø3 cord) and (5.352, 1.5) for the engine's `points` (the
11-29 CAD sketch, no part there). The string LENGTH stays defined on the CAD Load path (length_kink_y 3.5236 with the
snapshot's r 1.5 in the p2_pick build): the physical string is the same string on whichever seat holds it.

``seat_for(phase, holder)`` maps a cycle phase / latch_contact holder to the seat; ``seat(name)`` gives the geometry.
Frame B, mm. Geometry `from CAD`, offsets `assumed` (STR-SIZE derived), nothing measured.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
STRING_SPEC = REPO / "data" / "string_spec.json"
HOOKS_SNAPSHOT = REPO / "data" / "cad_snapshots" / "2026-12-01_cam_grooves_hooks.json"
NUT_SNAPSHOT = REPO / "data" / "cad_snapshots" / "2026-12-03_CAD-D1_nut.json"

# data/string_spec.json runs[primary].centreline_offset_mm keys of the two seats
SPEC_KEY = {
    "sliders": "carriage hook notch R1.5 (sharp plate edge at |y| 10)",
    "nut": "NutV2 string groove r2.25 (concave) / R0.5 claw roll-out",
}
NUT_FACE_Y = 3.3125  # CAD-D1: nut face check at z 3.3125 (ground width 6.60-6.65, nominal 6.625), DESIGN_LOCK 3
NUT_WIDTH_BAND = (6.60, 6.65)
NUT_SLOT_HALF = 1.5  # NutV2 3.0 slot (walls y +-1.5, TRIG-NUT section 6): the cord spans it without touching
SEATS = ("sliders", "nut")

# Cycle phases (core.cycle_adapters spans) -> seat. latch_contact's frame holder decides inside the latch phase.
HOLDER_SEAT = {"carriage": "sliders", "nut": "nut"}


@dataclass(frozen=True)
class Seat:
    name: str  # "sliders" | "nut"
    part: str
    edge_y_B: float  # |y| where the cord leaves the seat (outer face of the plate / side face of the nut)
    edge_r_mm: float  # radius of that edge (0 = sharp)
    offset_mm: float  # served cord centreline offset from the surface (STR-SIZE)
    offset_band_mm: tuple[float, float]
    kink_y_B: float  # centre of the centreline arc = edge_y - edge_r (draw_force kink_y)
    kink_r_mm: float  # radius of the centreline arc = edge_r + offset (draw_force arc radius)
    contact_y_B: tuple[float, float]  # |y| band over which the cord bears on the seat
    width_mm: float  # 2 x edge_y: the seat's width across the string
    cord_d_mm: float  # served diameter at the seat
    source: str
    provenance: str = "from CAD (geometry); assumed (served offset, STR-SIZE)"

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def kink(self) -> tuple[float, float]:
        """(kink_y, kink_r): what draw_force and shot_dynamics take."""
        return (self.kink_y_B, self.kink_r_mm)


def _primary_run(spec: dict[str, Any]) -> dict[str, Any]:
    for r in spec.get("runs", []):
        if "primary" in str(r.get("id", "")).lower():
            return r
    raise ValueError("data/string_spec.json has no primary run")


@lru_cache(maxsize=4)
def _seats(spec_path: str = str(STRING_SPEC)) -> dict[str, Seat]:
    run = _primary_run(json.loads(Path(spec_path).read_text(encoding="utf-8")))
    by_seat = {s["seat"]: s for s in run.get("seats", [])}
    hooks = json.loads(HOOKS_SNAPSHOT.read_text(encoding="utf-8"))["hooks"]
    plate = hooks["plates"]["PlateSliderV3-4 (+y)"]
    nut = json.loads(NUT_SNAPSHOT.read_text(encoding="utf-8"))["nut"]
    roll = float(nut["dimensions"]["D1@Fillet4"]["value"])
    out: dict[str, Seat] = {}
    for name in SEATS:
        s = by_seat[SPEC_KEY[name]]
        off = float(run["centreline_offset_mm"][SPEC_KEY[name]])
        band = tuple(float(v) for v in s["offset_band_mm"])
        d = float(s["d_served_band_mm"][1])
        if name == "sliders":
            edge, r_e = float(plate["outer_face_y"]), 0.0
            if "sharp" not in str(hooks["edge_break"]["value"]):
                raise ValueError("hook plate edge is no longer sharp in the CAD read: re-derive the sliders seat")
            contact = (float(plate["inner_face_y"]), edge)
            part = "PlateSliderV3 / PlateSliderV3_M hook notch (carriage side plates)"
            src = ("CAD-11 2026-12-01_cam_grooves_hooks.json hooks: plate faces |y| 8.1-10.0, cord leaves at the outer "
                   "face round a sharp edge; served offset data/string_spec.json (STR-SIZE)")
        else:
            edge, r_e = NUT_FACE_Y, roll
            contact = (NUT_SLOT_HALF, edge)
            part = "NutV2 (frozen, one-piece steel): r2.25 groove, R0.5 roll-out at both side faces"
            src = ("CAD-D1 2026-12-03_CAD-D1_nut.json: side face |y| 3.3125 (width 6.60-6.65), Fillet4 R0.5 roll-out; "
                   "served offset data/string_spec.json (STR-SIZE)")
        out[name] = Seat(name=name, part=part, edge_y_B=edge, edge_r_mm=r_e, offset_mm=off, offset_band_mm=band,
                         kink_y_B=edge - r_e, kink_r_mm=r_e + off, contact_y_B=contact, width_mm=2.0 * edge,
                         cord_d_mm=d, source=src)
    return out


# CAR-W (Gabriel 12-05): the carriage seat brought in next to the nut. The comparison case of STR-SEAT: the edge where the
# cord leaves the carriage at the nut's side face + 0.5 mm per side, with an R0.5 edge like the nut's roll-out (a sharp
# edge that close would cut the served cord). An assumption for the comparison, not CAR-W's design.
NARROW_GAP_MM = 0.5
NARROW_EDGE_R_MM = 0.5


def seat(name: str, edge_y_B: float | None = None, edge_r_mm: float | None = None) -> Seat:
    """The seat geometry by name ("sliders" or "nut").

    edge_y_B / edge_r_mm (CAR-W): another seat width (|y| of the edge where the cord leaves, i.e. half the width) and
    edge radius for the same seat, e.g. a redesigned carriage. The kink follows (kink_y = edge_y - edge_r,
    kink_r = edge_r + served offset); the contact band keeps its width up to the new edge. None = the CAD's."""
    try:
        s = _seats()[name]
    except KeyError:
        raise ValueError(f"unknown seat {name!r}; one of {SEATS}") from None
    if edge_y_B is None and edge_r_mm is None:
        return s
    e = s.edge_y_B if edge_y_B is None else float(edge_y_B)
    r = s.edge_r_mm if edge_r_mm is None else float(edge_r_mm)
    if e <= r or r < 0.0:
        raise ValueError(f"seat edge |y| {e} must exceed its radius {r} >= 0")
    band = s.contact_y_B[1] - s.contact_y_B[0]
    return replace(s, edge_y_B=e, edge_r_mm=r, kink_y_B=e - r, kink_r_mm=r + s.offset_mm,
                   contact_y_B=(max(0.0, e - band), e), width_mm=2.0 * e,
                   source=s.source + f"; width overridden: edge |y| {e:g}, edge radius {r:g} (assumed)",
                   provenance="assumed (width override); assumed (served offset, STR-SIZE)")


def narrow_carriage_seat(gap_mm: float = NARROW_GAP_MM, edge_r_mm: float = NARROW_EDGE_R_MM) -> Seat:
    """CAR-W comparison: the carriage seat with its edge at the nut's side face + gap_mm, radius edge_r_mm."""
    return seat("sliders", edge_y_B=seat("nut").edge_y_B + gap_mm, edge_r_mm=edge_r_mm)


def seat_for(phase: str, holder: str | None = None) -> Seat | None:
    """What holds the primary string in a cycle phase.

    phase: a cycle phase (core.cycle_adapters spans: return, catch, draw, latch, stow, trigger_pull, release, launch,
    after_shot). holder: inside the latch phases, latch_contact's frame holder ("carriage" or "nut"; the twin maps it
    through HOLDER_MAP). None = no seat (brace, string free, shot).

    - draw (carriage drags the string, brace -> latch window): sliders;
    - latch: the frame's holder, sliders while the carriage holds it (close, rear stop, start of pull-away), the nut
      once latch_contact hands it over;
    - stow, trigger_pull: the nut (the carriage has gone forward; latched);
    - release, launch, after_shot, return, catch (unstow): no seat (string free or at brace).
    """
    if holder is not None and holder in HOLDER_SEAT:
        return seat(HOLDER_SEAT[holder])
    if holder in ("brace", "free"):
        return None
    if phase == "draw":
        return seat("sliders")
    if phase in ("stow", "trigger_pull"):
        return seat("nut")
    return None


def contact_set_at(handover_table: dict[str, Any], carriage_x_B: float) -> list[Seat]:
    """STR-HAND: the seats touching the primary string at a carriage pose of the forward stroke (rear stop -> latched),
    from the one hand-over model (px2_twin.core.string_handover, its table as a build puts it on latch_contact):
    the CAR-W teeth as built ("teeth"), the teeth and the nut together, then the nut. carriage_x_B: the carriage's
    centre-run x (rear pin + hx). The seat that holds the centre run comes first."""
    from px2_twin.core import string_handover as SH

    r = SH.at(handover_table, carriage_x_B)
    return [SH.teeth_seat() if n == "carriage" else seat("nut") for n in r["contact_set"]]


def seat_at_rear_pin(rear_pin_x_B: float, latched: bool, rear_stop_x_B: float) -> Seat:
    """By carriage pose: on the sliders from brace to the rear stop and back until the nut has the string (latched),
    on the nut after. rear_pin_x_B is checked against the rear stop (the carriage cannot pass it)."""
    if rear_pin_x_B < rear_stop_x_B - 1e-6:
        raise ValueError(f"rear pin {rear_pin_x_B:.3f} behind the rear stop {rear_stop_x_B:.3f}")
    return seat("nut" if latched else "sliders")


def seats_table() -> list[dict[str, Any]]:
    """Both seats as dicts (handoff, API, twin)."""
    return [seat(n).as_dict() for n in SEATS]
