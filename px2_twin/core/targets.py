"""Design-target and cross-sim check rows computed by the core after the sims have run (CORE-02).

The sims keep their own checks unchanged (fail limits 150 N, strain warn 1.2 % / fail 1.5 %, lever
angle at full draw). This module adds rows beside them:

- `hand_force_target`   carriage_statics worst hand force against limits.hand_force_target (100 N).
- `limb_strain_target`  draw_force peak strain against limits.limb_strain_target (1.0 %).
- `lever_rear_stop_angle`  lever (crank) opening angle with the rear pin at carriage.rear_stop_x_B,
  against lever.max_cad_angle_deg (135 deg, not edited). The rear stop is the pose of largest
  opening (the rear pin is nearest the lever pivot there), so the limit applies there;
  carriage_statics checks it at full draw only.

A target row is WARN above the target, PASS at or below. It never FAILs: the fail limits keep their
own rows.

The rear-stop row: PASS up to 135, WARN above 135 up to and including limits.lever_rear_stop_cap
(140 deg), FAIL above the cap (SUP decision 2026-12-01 05:45, after audit CORE-02.1 finding 2).
Gabriel 2026-12-01: 140 replaces 135 (CORE-20). The preset asbuilt_2026_12_01_gabriel_limits sets
lever.max_cad_angle_deg 140, so its band is PASS up to 140, FAIL above; the defaults keep 135.
What the source says about the 135 deg, in full:

- HANDOFF.md (Handoff_2026-11-29) line 281: "Lever angle: Gabriel measures 112 deg usable, 135 deg
  max in CAD. The lever has priority; the handles adapt."
- CAD_CHANGES_2026-11-29.md sec. 6: at the rear stop (alpha 139.7 deg) "Open: HandleLeft and
  HandleRight 39 mm3 each", near the Line133/Line134 corner of HandleStock Sketch2; "It starts at
  alpha ~134.5 deg (Gabriel's '135 deg max')"; "This needs Gabriel's decision on the handle corner."
- Same file, sec. 1: with R 85 / L 126.75 the lever reached 148 deg at the rear stop; "From about
  141.5 deg it hits the HandleSwivel pivot bolt (M4x30-6 at x -304.7, z -36.9), and at 148 deg it
  cuts 2.1 cm3 into HandleLeft/Right. Gabriel chose to cap the crank at 140 deg."
- Same file, sec. 10, last line: "HandleStock 'corner clash': closed, no action. HandleStock is a
  master part for the handles, not a final part."

So between 135 and 140 the lever plates cut the handles as modelled (39 mm3 each at 139.7, a CAD
analysis of 2026-11-29, not re-measured), on a linkage Gabriel chose, with the handles the part
that adapts: WARN, the same treatment the existing full-draw row gives the same limit, with the
open interference named in the note. Whether it is still in today's CAD is CAD-04's to find.
"""

from __future__ import annotations

import math
from typing import Any

from pydantic import BaseModel

from px2_twin.core.schema import CheckResult, DesignSpec, DesignTarget

SIM_NAME = "core_targets"

# Engine sims whose outputs each row's value is computed from (CORE-03: a calibrated run gives each row
# the input provenance of these sims). lever_rear_stop_angle is linkage geometry of the design only
# (carriage_statics' output is quoted in its note, not used in its value), so it reads no sim.
READS: dict[str, tuple[str, ...]] = {
    "hand_force_target": ("carriage_statics",),
    "lever_rear_stop_angle": (),
    "limb_strain_target": ("draw_force",),
}


def lever_angle_deg(design: DesignSpec, x_rear_pin_B: float) -> float:
    """Lever (crank) opening angle, deg, from +X at the pivot, rear pin at x (z = carriage.zR).

    Same linkage as carriage_statics: crank radius R about lever.pivot_B, midarm L to the joint
    Q = rear pin + (qx, qz), joint branch below the slot line.
    """
    lv, cg = design.lever, design.carriage
    px, pz = lv.pivot_B
    qx, qz = x_rear_pin_B + cg.qx, cg.zR + cg.qz
    r, L = lv.crank_radius_mm, lv.midarm_length_mm
    dx, dz = qx - px, qz - pz
    d = math.hypot(dx, dz)
    a = (r * r - L * L + d * d) / (2.0 * d)
    h = math.sqrt(max(r * r - a * a, 0.0))
    ex, ez = dx / d, dz / d
    nx, nz = -ez, ex
    j1 = (px + a * ex + h * nx, pz + a * ez + h * nz)
    j2 = (px + a * ex - h * nx, pz + a * ez - h * nz)
    jx, jz = j1 if j1[1] < j2[1] else j2
    return abs(math.degrees(math.atan2(jz - pz, jx - px)))


def _target_row(cid: str, name: str, value: float, t: DesignTarget, limit_note: str, fix_id: str | None) -> CheckResult:
    return CheckResult(
        id=cid,
        sim=SIM_NAME,
        name=name,
        value=round(value, 4),
        limit=t.value,
        unit=t.unit,
        margin=round(t.value - value, 4),
        status="WARN" if value > t.value else "PASS",
        validation_level="simulated",
        fix_id=fix_id,
        note=f"Design target {t.value} {t.unit} ({t.provenance}; {t.source}). {limit_note}",
    )


def target_checks(design: DesignSpec, outputs: dict[str, BaseModel]) -> list[CheckResult]:
    """Rows for the sims present in `outputs` (a partial run gets only the rows it can support)."""
    lim = design.limits
    rows: list[CheckResult] = []

    cs: Any = outputs.get("carriage_statics")
    if cs is not None:
        rows.append(
            _target_row(
                "hand_force_target",
                "Max lever hand force vs design target",
                float(cs.worst_hand_N),
                lim.hand_force_target,
                f"Fail limit {lim.hand_force_limit_N} N unchanged (carriage_hand_force). "
                f"Grip radius {design.lever.grip_radius_mm} mm.",
                "#30",
            )
        )
        lv = design.lever
        x_stop = design.carriage.rear_stop_x_B
        a = lever_angle_deg(design, x_stop)
        cap, bolt = lim.lever_rear_stop_cap, lim.lever_pivot_bolt_onset
        if a > cap.value:
            status = "FAIL"
        elif a > lv.max_cad_angle_deg:
            status = "WARN"
        else:
            status = "PASS"
        if lv.max_cad_angle_deg >= cap.value:
            # CORE-20: 140 replaces 135 (Gabriel 2026-12-01, preset asbuilt_2026_12_01_gabriel_limits).
            # Same status rule; the WARN band is empty, so the note must not describe one. The handle clash
            # measured on 2026-11-29 is still named: a PASS here does not mean the handles clear.
            note = (
                f"Rear pin at carriage.rear_stop_x_B {x_stop} (largest opening of the cycle). "
                f"PASS up to lever.max_cad_angle_deg {lv.max_cad_angle_deg}; FAIL above the crank cap {cap.value} "
                f"({cap.provenance}; {cap.source}). No WARN band: the limit is at or above the cap. "
                f"Margin to the cap {round(cap.value - a, 2)} deg; "
                f"margin to the HandleSwivel pivot bolt at about {bolt.value} deg ({bolt.provenance}, "
                f"CAD_CHANGES_2026-11-29 sec. 1) {round(bolt.value - a, 2)} deg. "
                "OPEN INTERFERENCE above 134.5 deg until the handles are changed in the CAD: the lever plates cut "
                "HandleLeft and HandleRight from alpha ~134.5 deg, 39 mm3 each at 139.7 deg (CAD_CHANGES sec. 6, "
                "CAD analysis of 2026-11-29, not re-measured; CAD-04 checks today's CAD). Gabriel 2026-12-01: "
                "the handles may be changed (HandleLeft / HandleRight relief). "
                f"Full-draw angle {round(float(cs.full_draw_lever_deg), 2)} deg is checked by lever_full_draw_angle."
            )
        else:
            note = None
        rows.append(
            CheckResult(
                id="lever_rear_stop_angle",
                sim=SIM_NAME,
                name="Lever opening angle at the rear stop",
                value=round(a, 2),
                limit=lv.max_cad_angle_deg,
                unit="deg",
                margin=round(lv.max_cad_angle_deg - a, 2),
                status=status,
                validation_level="simulated",
                fix_id="#38/#41",
                note=note or (
                    f"Rear pin at carriage.rear_stop_x_B {x_stop} (largest opening of the cycle). "
                    f"PASS up to lever.max_cad_angle_deg {lv.max_cad_angle_deg}; WARN above it up to and including "
                    f"the crank cap {cap.value} ({cap.provenance}; CAD_CHANGES_2026-11-29 sec. 1: Gabriel capped "
                    f"the crank at 140 deg); FAIL above the cap. Margin to the cap {round(cap.value - a, 2)} deg; "
                    f"margin to the HandleSwivel pivot bolt at about {bolt.value} deg ({bolt.provenance}, sec. 1) "
                    f"{round(bolt.value - a, 2)} deg. "
                    "Source of the 135: HANDOFF line 281, '112 deg usable, 135 deg max in CAD. The lever has "
                    "priority; the handles adapt.' "
                    "OPEN INTERFERENCE above 135: the lever plates cut HandleLeft and HandleRight from alpha "
                    "~134.5 deg, 39 mm3 each at 139.7 deg, marked open for Gabriel's decision on the handle "
                    "corner (CAD_CHANGES sec. 6, CAD analysis of 2026-11-29, not re-measured; CAD-04 checks "
                    "today's CAD). Sec. 10 of the same file: HandleStock 'corner clash' closed, no action, "
                    "HandleStock is a master part for the handles, not a final part. "
                    f"Full-draw angle {round(float(cs.full_draw_lever_deg), 2)} deg is checked by lever_full_draw_angle."
                ),
            )
        )

    df: Any = outputs.get("draw_force")
    if df is not None:
        rows.append(
            _target_row(
                "limb_strain_target",
                "Peak limb surface strain vs design target",
                float(df.peak_strain_pct),
                lim.limb_strain_target,
                f"Warn {lim.limb_strain_warn_pct} % / fail {lim.limb_strain_fail_pct} % unchanged (draw_strain).",
                "#32",
            )
        )
    return rows
