"""Slot end caps as stops: where the carriage actually stops at the stow (STOW-01 rework, audit STOW-01.1 finding 1).

Does NOT import px2_twin.sims.stow_kinematics.sim. Uses the closed-form pose of independent.py.

The sim ends the stow where its front-pin arc ends (104.0 deg) and has no stop. In the hardware the carriage
stops where the first slider meets the end cap of its slot. Three caps can stop it, all read from the CAD
(data/cad_snapshots/2026-12-01_asbuilt.json slots.end_caps_B and 2026-12-01_asbuilt_2.json slots_all_plates):

- rear slot front cap: centre B(-17.7297, 6.0), R 2.1 (all four body plates);
- front stow-curve end cap: centre B(0.9062, -5.5136), R 2.133 (all four plates);
- closer-branch end cap (MidPlates only): centre B(-6.3507, 6.6837), R 2.1433.

Sliders (asbuilt_2 sliders.stadium): stadium, flat 3.0 (centre of each end circle 1.5 from the bore), end
R 2.05, across flats 4.1. The closer-rod slider is the trimmed one, flat 1.8 (end-circle centre 0.9 from the bore).

Contact rule: the leading end circle of a slider (R_end) touches its cap (R_cap) when the distance between
their centres is R_cap - R_end, the end centre being past the cap's diameter line. Slider axes:
- rear slider: along x (straight slot), end centre = rear pin + (1.5, 0);
- front slider: perpendicular to the radius through the pin (a stadium in an annulus centred on its pin),
  end centre = pin + 1.5 * (cos phi, -sin phi);
- closer slider: not solved for its orientation; only the bound |rod - cap| - 0.9 - (R_cap - R_end) > 0
  (no contact possible whatever its orientation) is reported.

Slot play enters as in independent.py: rear pin centre offset dz normal to its slot, front pin radius offset dr.
Everything here is geometry from the CAD (simulated); the play values are assumed.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

from px2_twin.sims.stow_kinematics import independent as I


@dataclass(frozen=True)
class Caps:
    rear_c: tuple[float, float]
    rear_r: float
    front_c: tuple[float, float]
    front_r: float
    closer_c: tuple[float, float]
    closer_r: float
    end_r: float = 2.05
    half_flat: float = 1.5
    closer_half_flat: float = 0.9

    def shifted_front(self, dx: float) -> "Caps":
        """Front cap moved along x with its slot (used when the arc centre is not the CAD one)."""
        return replace(self, front_c=(self.front_c[0] + dx, self.front_c[1]))


def cad_caps() -> Caps:
    a1 = json.loads(I.SNAP_ASBUILT.read_text(encoding="utf-8"))
    a2 = json.loads(I.SNAP_ASBUILT_2.read_text(encoding="utf-8"))
    mp = a2["slots_all_plates"]["plates"]["SliderBody_MidPlateV2-1"]
    st = a2["sliders"]["stadium"]
    trimmed = a2["sliders"]["2x1 Oblong Slider Trimmed"]
    ec = a1["slots"]["end_caps_B"]
    rear_x = mp["rear_slot"]["end_arc_centres_x"][1]
    assert abs(rear_x - ec["rear_slot_front_end"][0]) < 1e-9
    fcap = mp["stow_curve"]["end_cap"][0]
    ccap = mp["closer_branch_end_cap"][0]
    return Caps(
        rear_c=(float(rear_x), float(mp["rear_slot"]["z"])),
        rear_r=float(mp["rear_slot"]["end_arc_radius_mm"]),
        front_c=(float(fcap["c"][0]), float(fcap["c"][1])),
        front_r=float(fcap["r"]),
        closer_c=(float(ccap["c"][0]), float(ccap["c"][1])),
        closer_r=float(ccap["r"]),
        end_r=float(st["end_radius_mm"]),
        half_flat=float(st["flat_length_mm"]) / 2.0,
        closer_half_flat=float(trimmed["flat_length_mm"]) / 2.0,
    )


def rear_stop_x(caps: Caps, dz: float) -> float:
    """Rear-pin x at which the rear slider's front end circle meets the rear cap."""
    g = caps.rear_r - caps.end_r
    return caps.rear_c[0] + math.sqrt(max(g * g - dz * dz, 0.0)) - caps.half_flat


def front_end_centre(inp: I.StowInputs, caps: Caps, phi_deg: float) -> np.ndarray:
    """Centre of the front slider's leading end circle at front-pin arc angle phi (deg)."""
    xc, zc = inp.arc_c
    r = inp.Rc + inp.front_offset_r
    ph = math.radians(phi_deg)
    F = np.array([xc + r * math.sin(ph), zc + r * math.cos(ph)])
    return F + caps.half_flat * np.array([math.cos(ph), -math.sin(ph)])


def front_stop_phi(inp: I.StowInputs, caps: Caps) -> float:
    """Front-pin arc angle (deg) at which the front slider's leading end circle meets the front cap.

    The end-circle centre runs on a circle of radius rE = hypot(Rc + dr, half_flat) about the arc centre,
    angle phi + atan(half_flat / (Rc + dr)). Contact: |E - C| = R_cap - R_end past the cap's angle; if the
    radial offset alone exceeds that gap, contact is at the cap's angle."""
    xc, zc = inp.arc_c
    r = inp.Rc + inp.front_offset_r
    rE = math.hypot(r, caps.half_flat)
    d = np.array(caps.front_c) - np.array([xc, zc])
    rC = float(np.linalg.norm(d))
    angC = math.degrees(math.atan2(d[0], d[1]))
    g = caps.front_r - caps.end_r
    cosd = (rE * rE + rC * rC - g * g) / (2.0 * rE * rC)
    dth = 0.0 if cosd >= 1.0 else math.degrees(math.acos(cosd))
    return angC + dth - math.degrees(math.atan2(caps.half_flat, r))


@dataclass
class StopResult:
    pose: I.Pose
    phi_deg: float
    stop: str  # "rear cap" | "front cap"
    phi_rear_deg: float
    phi_front_deg: float
    rear_x_stop: float
    closer_cap_clear_mm: float  # > 0: the closer slider cannot reach its cap at this pose


def stop_pose(inp: I.StowInputs, caps: Caps) -> StopResult:
    x_stop = rear_stop_x(caps, inp.rear_offset_z)
    phi_r = I.phi_for_rear_x(inp, x_stop)
    phi_f = front_stop_phi(inp, caps)
    phi = min(phi_r, phi_f)
    ps = I.pose_at_phi(inp, phi, phi / inp.arc_deg)
    rod = ps.to_B([inp.closer_C])[0]
    clr_closer = float(np.linalg.norm(rod - np.asarray(caps.closer_c))) - caps.closer_half_flat - (caps.closer_r - caps.end_r)
    return StopResult(ps, phi, "rear cap" if phi_r <= phi_f else "front cap", phi_r, phi_f, x_stop, clr_closer)
