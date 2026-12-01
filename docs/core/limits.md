# Design targets and fail limits (CORE-02, CORE-20)

**Current build values: preset `asbuilt_2026_12_01_gabriel_limits`** (Gabriel's limits of 2026-12-01, section
"Gabriel's limits of 2026-12-01" at the end). The table below is the schema defaults, which every other preset,
the frozen ones included, still carries.

`LimitsSpec` (`px2_twin/core/schema.py`) holds two kinds of value.

| Name | Value | Kind | Row(s) | Status rule | Source, provenance |
|---|---|---|---|---|---|
| `hand_force_target` | 100 N | design target, **governs design** | `hand_force_target` (core_targets) | WARN above, never FAIL | NORTH_STAR sec. 4 default, assumed |
| `hand_force_limit_N` | 150 N | fail limit (unchanged) | `carriage_hand_force` (carriage_statics) | FAIL above | twin legacy limit |
| `limb_strain_target` | 1.0 % | design target, governs design | `limb_strain_target` (core_targets) | WARN above, never FAIL | NORTH_STAR sec. 4 default, assumed |
| `limb_strain_warn_pct` / `limb_strain_fail_pct` | 1.2 / 1.5 % | warn / fail (unchanged) | `draw_strain` (draw_force) | WARN / FAIL above | twin legacy limits |
| `lever.max_cad_angle_deg` | 135 deg | lever/handle limit (unchanged, not edited) | `lever_full_draw_angle` (carriage_statics, full draw, WARN only, unchanged); **new** `lever_rear_stop_angle` (core_targets, rear stop) | new row: PASS up to 135, WARN above 135 up to and including the cap, FAIL above the cap | HANDOFF line 281; CAD_CHANGES_2026-11-29 sec. 6, 1, 10 (quoted below) |
| `limits.lever_rear_stop_cap` | 140 deg | crank cap, FAIL bound of the new row, beside 135, not instead of it | `lever_rear_stop_angle` | FAIL above | CAD_CHANGES_2026-11-29 sec. 1, "Gabriel chose to cap the crank at 140°"; assumed (a document, his choice as recorded on 2026-11-29) |
| `limits.lever_pivot_bolt_onset` | 141.5 deg | next obstacle, no status; the row prints the margin to it | `lever_rear_stop_angle` (note) | none | CAD_CHANGES_2026-11-29 sec. 1, "From about 141.5°"; assumed (a document, "about") |

A target is a `DesignTarget` (value, unit, provenance, source, note). It is replaced in one place: the
default in `schema.py`, or `limits.<name>.value` (and `source`, `provenance`) in a new dated preset.
The fail limits do not move with it.

## What the 135 deg protects, from its source

Four statements, quoted in full. The first is in `Handoff_2026-11-29/HANDOFF.md`, the other three in
`Handoff_2026-11-29/CAD_CHANGES_2026-11-29.md`.

1. HANDOFF line 281: "Lever angle: Gabriel measures 112° usable, 135° max in CAD. The **lever has priority**;
   the handles adapt."
2. CAD_CHANGES sec. 6, rear stop (α 139.7°): "**Open: HandleLeft and HandleRight 39 mm³ each.** The clash is near
   the Line133/Line134 corner of HandleStock Sketch2, at B x −246 … −256, z 8 … 15, y 12.6 … 17. It starts at
   α ≈ 134.5° (Gabriel's "135° max")." Lowering `D2@Sketch2@HandleStock` from 45° to 42° halves it (18.5 mm³);
   "HandleStock is left at 45° and unsaved, the same as on disk. This needs Gabriel's decision on the handle
   corner."
3. CAD_CHANGES sec. 1: "with R 85 / L 126.75 the lever reached 148° at the rear stop. From about 141.5° it hits
   the HandleSwivel pivot bolt (M4x30-6 at x −304.7, z −36.9), and at 148° it cuts 2.1 cm³ into HandleLeft/Right.
   Gabriel chose to cap the crank at 140°." R 86.4 / L 125.4 were solved for α 140° at the rear stop; the table
   gives "α at rear stop 139.7° (cap 140°)".
4. CAD_CHANGES sec. 10, last line: "HandleStock "corner clash": closed, no action. HandleStock is a master part
   for the handles, not a final part."

So 135 deg is the angle up to which the lever plates clear HandleLeft and HandleRight as they are modelled
(onset 134.5 deg). It is a limit on the handles' present shape, with the lever given priority and the handles
the part that adapts. 140 deg is the cap Gabriel chose for the crank on 2026-11-29, set under the next
obstacle, the HandleSwivel pivot bolt from about 141.5 deg.

The rear stop is the pose of largest opening in the cycle (rear pin nearest the lever pivot,
`tests/test_targets.py::test_rear_stop_is_the_largest_opening`), so the limit applies there.
`px2_twin/core/targets.py` computes the angle with the same linkage as carriage_statics (equal to 1e-9 deg at
every sampled pose).

## Status of `lever_rear_stop_angle`

| Angle at the rear stop | Status | Why |
|---|---|---|
| ≤ 135 (`lever.max_cad_angle_deg`) | PASS | clear of the handles as modelled |
| > 135 and ≤ 140 (`limits.lever_rear_stop_cap`) | WARN | the lever plates cut HandleLeft/Right (39 mm³ each at 139.7 deg, sec. 6, open); the linkage is the one Gabriel chose (sec. 1) and the handles adapt (line 281). Same treatment as the existing full-draw row gives the same limit |
| > 140 | FAIL | past the cap he chose; from about 141.5 deg the HandleSwivel pivot bolt |

Decided by the supervisor (ops/decisions/SUP.md, 2026-12-01T05:45:49) after audit CORE-02.1 finding 2. The row's
`limit` stays 135 and its `margin` is 135 − angle; the note prints the margins to 140 and to 141.5 and names the
open interference.

| Preset | Angle, deg (simulated) | To 135 | To 140 | To 141.5 | Status |
|---|---|---|---|---|---|
| asbuilt_2026_11_30 (R 86.4, L 125.4) | 139.69 | −4.69 | +0.31 | +1.81 | WARN |
| frozen_2026_11_29, frozen_cad_nut_z16, trigger_v3_candidate (R 85, L 126.75) | 148.07 | −13.07 | −8.07 | −6.57 | FAIL |
| cad_baseline | 119.64 | +15.36 | +20.36 | +21.86 | PASS |

What this does not settle, and who has it:
- The WARN does not mean the interference is gone. The 39 mm³ is a CAD analysis of 2026-11-29, not re-measured.
  Whether it is in today's CAD at the rear stop, and the clearance to the pivot bolt, is CAD-04's to find.
- "Closed, no action" in sec. 10 names HandleStock, the master part. What it means for HandleLeft and
  HandleRight is not in the files.
- Question for Gabriel (morning report): does the 140 cap replace 135 as the lever's limit, and are the handles
  his to change. **Answered 2026-12-01: yes, 140 replaces 135, and agents may change the handles (HandleLeft /
  HandleRight relief).** Applied by CORE-20, section below.
- The margin to the cap is 0.31 deg: the as-built linkage was solved to sit on the cap (α_r 140, then rounded),
  so it is on the line by construction, not by tuning of this row. 0.31 deg is 0.13 mm of rear-pin travel at the
  stop (2.48 deg per mm there, simulated, central difference over ±0.1 mm).

## Rows are computed by the core

`px2_twin/core/targets.py::target_checks` runs in `TwinEngine.run` after the sims, from their outputs, so no
sim file changes. A partial run (`targets=[...]`) gets only the rows its sims support.

## Gabriel's limits of 2026-12-01 (CORE-20)

Source: `ops/requests/done/gabriel-answers-2026-12-01.md`. Each value is `assumed` (Gabriel's decision, not a test).

| Named place | Default (schema) | Gabriel 2026-12-01 | His words (section of the file) |
|---|---|---|---|
| `limits.limb_strain_target` | 1.0 % | **0.77 %** | "0.77 % at full draw (10⁵ cycles, factor 10 on life). This replaces the 1.0 % default" (Strain limit, item 3) |
| `limits.hand_force_target` | 100 N | **120 N** at the grip | "up to 120 N at the grip, replacing the 100 N default" (Hand force cap); grip "ArmSpacer, ~114 N today (centroid R 216.77)" (Grip point, item 5) |
| `lever.max_cad_angle_deg` (the 135) | 135 deg | **140 deg** | "140° replaces 135°. Agents may change the handles" (Crank, item 5) |
| `limits.lever_rear_stop_cap` | 140 deg | 140 deg, source moved to his answer | same |

Unchanged: `hand_force_limit_N` 150 N, `limb_strain_warn_pct` / `limb_strain_fail_pct` 1.2 / 1.5 %,
`lever.usable_angle_deg` 112, `limits.lever_pivot_bolt_onset` 141.5, every check definition and status rule.

**Where they live.** In the preset `asbuilt_2026_12_01_gabriel_limits`: `asbuilt_2026_12_01` (grip R 216.77, the
ArmSpacer-1 centroid) plus the four fields above, nothing else. Generated by
`docs/core/make_gabriel_limits_preset.py`, which holds the overrides as `GABRIEL_2026_12_01`. They are not the
schema defaults: `tests/test_targets.py` pins the defaults (100 N, 1.0 %, 135 deg) and the frozen presets inherit
them, and tests are not edited. To run any other preset under his limits, apply `GABRIEL_2026_12_01` as overrides
(`apply_overrides(load_preset(name), GABRIEL_2026_12_01)`), as `docs/core/limits_before_after.py` does.

**Rear-stop row with 140.** Same rule (PASS up to `lever.max_cad_angle_deg`, WARN up to and including the cap,
FAIL above). With the limit equal to the cap the WARN band is empty: PASS up to 140, FAIL above. The row's note
then says so, and still names the handle clash from 134.5 deg (39 mm³ each at 139.7 deg, CAD analysis of
2026-11-29): a PASS here does not mean the handles clear until CAD-04 relieves them in the CAD.

### Which rows change status, per shipped preset

Full engine run, before = preset as shipped, after = same preset with `GABRIEL_2026_12_01`
(`PYTHONPATH=. python docs/core/limits_before_after.py out.json`). 31 rows per preset; only these four rows
differ in any preset, in limit or status; no value moves. Values `simulated`.

| Preset | `hand_force_target` | `limb_strain_target` | `lever_rear_stop_angle` | `lever_full_draw_angle` |
|---|---|---|---|---|
| asbuilt_2026_12_01_gabriel_limits (vs its base) | 114.04 N: WARN → **PASS** (margin +5.96) | 1.0004 %: WARN → WARN (margin −0.23) | 139.69°: WARN → **PASS** (margin +0.31) | 133.7°: WARN → WARN (limit 135 → 140) |
| asbuilt_2026_12_01 | same as above | same | same | same |
| asbuilt_2026_11_30 (grip R 227.46) | 108.68 N: WARN → **PASS** | 1.0004 %: WARN → WARN | 139.69°: WARN → **PASS** | 133.7°: WARN → WARN |
| frozen_2026_11_29, frozen_cad_nut_z16, trigger_v3_candidate (R 85 / L 126.75) | 100.93 N: WARN → **PASS** | 1.0004 %: WARN → WARN | 148.07°: FAIL → FAIL | 140.5°: WARN → WARN |
| cad_baseline | 653.22 N: WARN → WARN | 1.1898 %: WARN → WARN | 119.64°: PASS → PASS | 115.1°: WARN → WARN |

Status of `lever_full_draw_angle` is set by `lever.usable_angle_deg` 112 (carriage_statics, unchanged), not by the
limit column; for the R 85 linkage it reads 140.5 against a limit of 140 and stays WARN. Request STR-1796117553.
The 0.31 deg margin to 140 is the as-built linkage solved for α 140 at the rear stop (section above), not tuned.
