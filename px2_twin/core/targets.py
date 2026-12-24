"""Design-target and cross-sim check rows computed by the core after the sims have run (CORE-02).

The sims keep their own checks unchanged (fail limits 150 N, strain warn 1.2 % / fail 1.5 %, lever
angle at full draw). This module adds rows beside them:

- `hand_force_target`   carriage_statics worst hand force with the string on the hooks (TWIN-HONEST; on the nut seat
  where a preset has no hooks curve) against limits.hand_force_target (120 N on the builds; default 100 N).
- `limb_strain_target`  draw_force peak strain against limits.limb_strain_target (1.0 %).
- `bolt_energy_floor_target` (TWIN-CHK; basis TWIN-REVIEW-FIX)  the 11 J floor's one check: the least energetic of
  Gabriel's bolts, 190 / 250 / 400 gr (BOLT-190, Gabriel 12-17) when the build runs all three, else the 154 / 250 / 400 gr
  set of the BAL-04 comparison builds, at the best-estimate efficiency times shot_dynamics' energy for the shot. At
  190 gr that is the bolt's own (TWIN-HONEST, px2_twin/core/bolt_estimate.py: the number the page shows beside the upper
  estimate); the 154 gr comparison builds keep SHOT-FLEX's audited 0.74 (band 0.66-0.80, plain-pin axle). shot_dynamics' own (idealised, upper) bolt energy and shot_energy's North Star 65 % (`shot_energy_bolt_floor`,
  BAL-02, still computed, no longer listed: engine.py) are named in its note.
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

from px2_twin.core.bolt_estimate import shares
from px2_twin.core.schema import CheckResult, DesignSpec, DesignTarget

SIM_NAME = "core_targets"

# Engine sims whose outputs each row's value is computed from (CORE-03: a calibrated run gives each row
# the input provenance of these sims). lever_rear_stop_angle is linkage geometry of the design only
# (carriage_statics' output is quoted in its note, not used in its value), so it reads no sim.
READS: dict[str, tuple[str, ...]] = {
    "hand_force_target": ("carriage_statics",),
    "lever_rear_stop_angle": (),
    "limb_strain_target": ("draw_force",),
    "bolt_energy_floor_target": ("shot_dynamics",),
}

# TWIN-CHK item 1: North Star section 3 / run2/DESIGN_LOCK.md section 2, "more than 11 J at the bolt is the floor",
# on the shot as simulated (shot_dynamics, BAL-03: elastic string, rail friction, limb loss), at Gabriel's bolts.
BOLT_FLOOR_J = 11.0
BOLT_FLOOR_SOURCE = "run2/DESIGN_LOCK.md section 2 'more than 11 J at the bolt is the floor' (ops/NORTH_STAR.md section 3)"
# TWIN-REVIEW-FIX: the floor check judges the audited best-estimate efficiency, not the idealised shot (upper estimate)
ETA_BEST_154 = 0.74
ETA_BAND_154 = (0.66, 0.80)
ETA_SOURCE = ("SHOT-FLEX (audited 12-12, docs/established/SHOT-FLEX.md): best-estimate 154 gr efficiency 0.74, band "
              "0.66-0.80, on p2_sized = BAL-11's four losses on the shot (0.7835) less 0.045 assumed for unmodelled terms")
ETA_190_SOURCE = ("data/twin/bolt_best_estimate.json and bolt_build_inputs.json (TWIN-HONEST, TWIN-RANGES, assumed): the 190 gr "
                  "shot less SHOT-FLEX's four simulated losses and needle bearings in the cams, an assumed share for unmodelled "
                  "losses, and the string's length, softer cord and stretch; the same number as the page's likely value")
GABRIEL_BOLTS_GR = (190.0, 250.0, 400.0)  # DESIGN_LOCK section 2 (Gabriel 12-17, BOLT-190): 190, 250, about 400 gr
LEGACY_BOLTS_GR = (154.0, 250.0, 400.0)   # the set before 12-17: BAL-04's comparison builds run only these


def floor_bolts(rows: list) -> tuple[float, ...]:
    """Gabriel's bolt set the floor is judged on: 190 / 250 / 400 gr when every one is a row, else the old set.
    A build that also runs 154 gr (p2_sized keeps it as a regression row) is judged on 190, not on 154."""
    have = {round(float(r.bolt_gr), 1) for r in rows if getattr(r, "KE_bolt_J", None) is not None}
    return GABRIEL_BOLTS_GR if all(any(abs(h - g) < 0.5 for h in have) for g in GABRIEL_BOLTS_GR) else LEGACY_BOLTS_GR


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


def one_floor_check(sim_checks: list[CheckResult], tc: list[CheckResult]) -> list[CheckResult]:
    """TWIN-REVIEW-FIX: one energy-floor check. Where the core row bolt_energy_floor_target is present,
    shot_energy_bolt_floor (BAL-02, the North Star's assumed 65 %) is computed as before but not listed: the core row
    states that basis in its note beside the audited best estimate it judges on (SHOT-FLEX)."""
    if any(c.id == "bolt_energy_floor_target" for c in tc):
        return [c for c in sim_checks if c.id != "shot_energy_bolt_floor"]
    return sim_checks


def target_checks(design: DesignSpec, outputs: dict[str, BaseModel]) -> list[CheckResult]:
    """Rows for the sims present in `outputs` (a partial run gets only the rows it can support)."""
    lim = design.limits
    rows: list[CheckResult] = []

    cs: Any = outputs.get("carriage_statics")
    if cs is not None:
        hooks = getattr(cs, "hand_peak_whole_travel_N", None)  # TWIN-HONEST: the lock's "hook-held value"
        rows.append(
            _target_row(
                "hand_force_target",
                "Max lever hand force vs design target",
                float(cs.worst_hand_N if hooks is None else hooks),
                lim.hand_force_target,
                ("" if hooks is None else f"String on the carriage hooks, whole travel; on the nut seat "
                                          f"{float(cs.worst_hand_N):.1f} N. ")
                + f"Fail limit {lim.hand_force_limit_N} N unchanged (carriage_hand_force). "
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
                "Handle clash closed in the CAD: CAD-GAB3 (12-11, audited) cut the crank relief, 0.3 mm handle "
                "clearance at the rear stop and 0 clashes in six poses. Before it, the lever plates cut HandleLeft "
                "and HandleRight from alpha ~134.5 deg, 39 mm3 each at 139.7 deg (CAD_CHANGES sec. 6, CAD of "
                "2026-11-29). "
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
                    "Handle clash closed in the CAD: CAD-GAB3 (12-11, audited) cut the crank relief, 0.3 mm "
                    "handle clearance at the rear stop and 0 clashes in six poses. Before it, the lever plates cut "
                    "HandleLeft and HandleRight from alpha ~134.5 deg, 39 mm3 each at 139.7 deg (CAD_CHANGES "
                    "sec. 6, CAD of 2026-11-29). Sec. 10 of the same file: HandleStock 'corner clash' closed, no action, "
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
                (f"Warn {lim.limb_strain_warn_pct} % / fail {lim.limb_strain_fail_pct} % unchanged (draw_strain)."
                 if lim.limb_strain_fail_pct != lim.limb_strain_target.value else
                 f"draw_strain warns and fails at this target, {lim.limb_strain_fail_pct} % (run2/DESIGN_LOCK.md "
                 f"section 2, TWIN-CHK)."),
                "#32",
            )
        )

    sd: Any = outputs.get("shot_dynamics")
    all_sd = list(getattr(sd, "rows", None) or [])
    bolts = floor_bolts(all_sd)
    rows_sd = [r for r in all_sd if any(abs(float(r.bolt_gr) - g) < 0.5 for g in bolts) and r.KE_bolt_J is not None]
    if rows_sd:
        # TWIN-REVIEW-FIX: one floor check, on the honest basis. The least bolt energy of the three bolts is the lightest
        # one (190 gr since BOLT-190; 154 gr on the BAL-04 comparison builds); shot_dynamics gives its upper estimate
        # (no limb modes or hysteresis). The check judges the best-estimate efficiency on this build's
        # energy for the shot (TWIN-HONEST: the 190 gr bolt's own; SHOT-FLEX's 0.74 where the lightest is 154 gr); the
        # other two bases are named.
        low = min(rows_sd, key=lambda r: float(r.KE_bolt_J))
        ke_sd, e_shot = float(low.KE_bolt_J), float(sd.E_shot_J)
        s = shares(float(low.bolt_gr), float(sd.ea_N) / 1e3, float(low.efficiency)) if bolts == GABRIEL_BOLTS_GR else None
        eta, eta_lo, eta_hi, eta_src = ((s["eta"], s["eta_low"], s["eta_high"], ETA_190_SOURCE) if s else
                                        (ETA_BEST_154, *ETA_BAND_154, ETA_SOURCE))
        ke, lo, hi = eta * e_shot, eta_lo * e_shot, eta_hi * e_shot
        limb_E = f"limb E {design.limbs_strings.E_GPa:g} GPa {design.limbs_strings.E_provenance}"
        se: Any = outputs.get("shot_energy")
        se_row = next((r for r in (getattr(se, "rows", None) or []) if abs(float(r.bolt_gr) - float(low.bolt_gr)) < 0.5),
                      None)
        e_se = float(getattr(se, "E_shot_J", e_shot) or e_shot) if se is not None else e_shot
        rows.append(CheckResult(
            id="bolt_energy_floor_target",
            sim=SIM_NAME,
            name=f"Bolt energy at {float(low.bolt_gr):.0f} gr, best-estimate efficiency, vs the 11 J floor",
            value=round(ke, 4),
            limit=BOLT_FLOOR_J,
            unit="J",
            margin=round(ke - BOLT_FLOOR_J, 4),
            status="PASS" if ke > BOLT_FLOOR_J else "WARN",
            validation_level="assumed",
            note=(f"{ke:.2f} J = efficiency {eta:.2f} x shot_dynamics' energy for the shot {e_shot:.2f} J "
                  f"(simulated, {limb_E}); band {eta_lo:.2f}-{eta_hi:.2f} gives {lo:.2f} to {hi:.2f} J. "
                  f"Efficiency: {eta_src}. The floor needs {BOLT_FLOOR_J / e_shot * 100:.1f} % "
                  f"({math.sqrt(2.0 * BOLT_FLOOR_J / (float(low.bolt_gr) * 6.479891e-5)):.1f} m/s on a chronograph). "
                  f"What differs between these numbers is the share of that energy only: shot_dynamics' own shot gives "
                  f"{ke_sd:.2f} J ({float(low.efficiency) * 100:.1f} %, no limb modes or hysteresis; rail friction is in it: an "
                  f"upper estimate, the bolt speed shown); "
                  + (f"shot_energy (BAL-02, elastic) {float(se_row.KE_bolt_J):.2f} J; " if se_row is not None else "")
                  + f"the North Star's assumed 65 % (shot_energy_bolt_floor, BAL-02, no longer listed) gives "
                  f"{0.65 * e_se:.2f} J. Target {BOLT_FLOOR_J} J ({BOLT_FLOOR_SOURCE}), unchanged; WARN, never FAIL, "
                  f"like the other target rows. No chronograph yet: nothing measured."),
        ))
    return rows
