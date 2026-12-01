"""Design-target and cross-sim check rows computed by the core after the sims have run (CORE-02).

The sims keep their own checks unchanged (fail limits 150 N, strain warn 1.2 % / fail 1.5 %, lever
angle at full draw). This module adds rows beside them:

- `hand_force_target`   carriage_statics worst hand force against limits.hand_force_target (100 N).
- `limb_strain_target`  draw_force peak strain against limits.limb_strain_target (1.0 %).
- `lever_rear_stop_angle`  lever (crank) opening angle with the rear pin at carriage.rear_stop_x_B,
  against lever.max_cad_angle_deg (135 deg). The 135 deg is where the lever plates start to clash
  with HandleLeft/HandleRight in the CAD (CAD_CHANGES_2026-11-29 sec. 6: clash starts at
  alpha ~134.5 deg, 39 mm3 per handle at the rear stop, alpha 139.7 deg). The rear stop is the
  pose of largest opening (the rear pin is nearest the lever pivot there), so the limit applies
  there; carriage_statics checks it at full draw only.

A target row is WARN above the target, PASS at or below. It never FAILs: the fail limits keep their
own rows. The rear-stop row is a physical interference and FAILs above the limit.
"""

from __future__ import annotations

import math
from typing import Any

from pydantic import BaseModel

from px2_twin.core.schema import CheckResult, DesignSpec, DesignTarget

SIM_NAME = "core_targets"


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
        rows.append(
            CheckResult(
                id="lever_rear_stop_angle",
                sim=SIM_NAME,
                name="Lever opening angle at the rear stop",
                value=round(a, 2),
                limit=lv.max_cad_angle_deg,
                unit="deg",
                margin=round(lv.max_cad_angle_deg - a, 2),
                status="FAIL" if a > lv.max_cad_angle_deg else "PASS",
                validation_level="simulated",
                fix_id="#38/#41",
                note=(
                    f"Rear pin at carriage.rear_stop_x_B {x_stop} (largest opening of the cycle). "
                    "Limit = Gabriel's 135 deg max: lever plates clash with HandleLeft/HandleRight from "
                    "alpha ~134.5 deg (CAD_CHANGES_2026-11-29 sec. 6; HANDOFF: lever has priority, handles adapt). "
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
