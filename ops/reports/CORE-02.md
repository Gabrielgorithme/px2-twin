# CORE-02 Reconcile twin limits with North Star defaults
Branch `task/CORE-02`, 2 work commits (3291761, rework dbf4c64 and the report commit after it) on top of main 7865035, 2026-12-01. Rework after audit CORE-02.1.

## Result
`LimitsSpec` holds named values (`DesignTarget`: value, unit, provenance, source, note) beside the unchanged fail limits, and the core adds three check rows after the sims (`px2_twin/core/targets.py`, sim `core_targets`). No sim file changed.

| Row (new) | asbuilt_2026_11_30 | frozen_2026_11_29 | cad_baseline | Limit / target | Status rule |
|---|---|---|---|---|---|
| `hand_force_target` | 108.68 N **WARN** | 100.93 N WARN | 653.22 N WARN | 100 N target (assumed, NORTH_STAR §4) | WARN above, never FAIL |
| `limb_strain_target` | 1.0004 % **WARN** | 1.0004 % WARN | 1.1898 % WARN | 1.0 % target (assumed, NORTH_STAR §4) | WARN above, never FAIL |
| `lever_rear_stop_angle` | 139.69° **WARN** | 148.07° **FAIL** | 119.64° PASS | 135° (`lever.max_cad_angle_deg`, not edited); cap 140° (`limits.lever_rear_stop_cap`, assumed) | PASS ≤ 135, WARN > 135 and ≤ 140, FAIL > 140 |

All row values simulated. Unchanged existing rows on asbuilt: `carriage_hand_force` 108.7 / 150 N PASS, `draw_strain` 1.0 / 1.5 % PASS, `lever_full_draw_angle` 133.7 / 135° WARN.

Status counts (PASS / WARN / FAIL), main → branch:

| Preset | main | branch | New FAIL |
|---|---|---|---|
| asbuilt_2026_11_30 | 21 / 5 / 2 | 21 / 8 / 2 | none |
| frozen_2026_11_29 | 21 / 5 / 2 | 21 / 7 / 3 | `lever_rear_stop_angle` |
| frozen_cad_nut_z16 | 20 / 4 / 4 | 20 / 6 / 5 | `lever_rear_stop_angle` |
| trigger_v3_candidate | 25 / 3 / 0 | 25 / 5 / 1 | `lever_rear_stop_angle` (the frozen lever it carries) |
| cad_baseline | 12 / 5 / 11 | 13 / 7 / 11 | none |

Branch counts from full runs (simulated); main counts are the branch counts less the three new rows, whose removal leaves the existing rows identical (acceptance line 2).

**Which hand force governs design:** 100 N at the grip (`limits.hand_force_target`, assumed, NORTH_STAR §4 default). 150 N (`limits.hand_force_limit_N`) stays the fail limit. Both named, with source and provenance in the schema. Target not changed.

**Hand force at the three grip radii** (asbuilt_2026_11_30 with `lever.grip_radius_mm` overridden, carriage_statics runs, simulated; CAD-02 snapshot `data/cad_snapshots/2026-12-01_asbuilt.json`, key `lever_grip`, merged; 216.77 = ArmSpacer centroid, assumed; CAD bounds 203.21–227.46):

| R from lever pivot, mm | Hand force, N | vs 100 N target |
|---|---|---|
| 227.46 (PlateArm farthest point; the value the preset carries) | 108.68 | +8.7 % |
| 216.77 (ArmSpacer centroid, assumed grip) | 114.04 | +14.0 % |
| 203.21 (ArmSpacer inner bound) | 121.65 | +21.7 % |

The runs replace the SUP 1/R arithmetic and agree with it (114.04, 121.65): hand = τ/R exactly in carriage_statics. The preset's own row shows the most favourable radius; the assumed grip gives 114.04 N.

**STR-02 figures** (`docs/strings/map.md` at commit 2454577 on `origin/task/STR-02`, 2026-12-01 04:59:44; STR-02 is **in rework after audit #2, not audited**; rework 2 has so far changed code only, the map file is still this one). They supersede the numbers written in the acceptance line (4.5 N/J, 119.8 / 136.9 N, 439 geometries), which came from cd2a813, the version audit STR-02.1 sent back:
- today's build 100.9 N on the frozen lever (unchanged);
- about **4.0 N at the grip per extra joule** stored at 517 N (fit 0.249 J/N over 952 valid geometries);
- largest-energy build with the anchor on its own side, 24.80 J: **120.1 N** at E 35 and **137.3 N** at E 40.

All simulated with carriage_statics. Every route to more energy pushes past the 100 N target; overruling it is the supervisor's call after STR-03.

**Strain target vs fatigue (STR-05, merged, state done, `docs/strings/fatigue.md` on main):** 1e5-cycle limit, free span, factor 10 on life **0.77 %** (median of nine materials, range 0.40–1.23 %); five pultruded materials alone **0.71 %** (0.49–0.80 %); all five pultruded fail before 1e5 cycles at 1.0 % on the mean curve (1.4e3 to 7.0e4); assumed, literature; an upper bound at the limb root, where the compression face bears on the 6061 retainer. Against the 1.0 % default the target has no life margin on that data. Target stays 1.0 % in this task; it is replaced in one place (`_limb_strain_target()` in schema.py, or `limits.limb_strain_target.value/source/provenance` in a new preset; `test_target_replaced_in_one_place_changes_the_row`).

### The 135° limit and the rear-stop row (audit finding 2)

What the source says, in full (`Handoff_2026-11-29/HANDOFF.md` and `CAD_CHANGES_2026-11-29.md`):

1. HANDOFF line 281: "Lever angle: Gabriel measures 112° usable, 135° max in CAD. The **lever has priority**; the handles adapt."
2. CAD_CHANGES §6, rear stop (α 139.7°): "**Open: HandleLeft and HandleRight 39 mm³ each.** The clash is near the Line133/Line134 corner of HandleStock Sketch2, at B x −246 … −256, z 8 … 15, y 12.6 … 17. It starts at α ≈ 134.5° (Gabriel's "135° max")." 42° instead of 45° on `D2@Sketch2@HandleStock` halves it (18.5 mm³). "This needs Gabriel's decision on the handle corner."
3. CAD_CHANGES §1: "with R 85 / L 126.75 the lever reached 148° at the rear stop. From about 141.5° it hits the HandleSwivel pivot bolt (M4x30-6 at x −304.7, z −36.9), and at 148° it cuts 2.1 cm³ into HandleLeft/Right. Gabriel chose to cap the crank at 140°."
4. CAD_CHANGES §10, last line: "HandleStock "corner clash": closed, no action. HandleStock is a master part for the handles, not a final part."

So 135° protects HandleLeft and HandleRight as they are modelled (lever plates cut them from 134.5°), with the lever given priority and the handles the part that adapts. 140° is the crank cap Gabriel chose, under the next obstacle (pivot bolt, about 141.5°). The rear stop is the largest opening of the cycle (`test_rear_stop_is_the_largest_opening`), so the limit applies there and the row is computed there, against `lever.max_cad_angle_deg` 135, which is not edited.

Status, as the supervisor decided (ops/decisions/SUP.md 2026-12-01T05:45:49; my entry in ops/decisions/CORE.md, rework): WARN above 135 up to and including 140, the treatment the existing full-draw row gives the same limit; FAIL above 140. 140 is `limits.lever_rear_stop_cap` (assumed: a document, Gabriel's choice as recorded on 2026-11-29), beside 135, not instead of it. 141.5 is `limits.lever_pivot_bolt_onset` (assumed, "about"), printed as a margin only. **No source contradicts the WARN band**, so FAIL was not kept for the as-built. The open interference is named in the row note, with §6, §1, §10 and line 281.

| Preset | Angle (simulated) | To 135 | To the 140 cap | To the bolt, 141.5 | Status |
|---|---|---|---|---|---|
| asbuilt_2026_11_30 (R 86.4, L 125.4) | 139.69° | −4.69 | +0.31 | +1.81 | WARN |
| frozen_2026_11_29, frozen_cad_nut_z16, trigger_v3_candidate (R 85, L 126.75) | 148.07° | −13.07 | −8.07 | −6.57 | FAIL |
| cad_baseline | 119.64° | +15.36 | +20.36 | +21.86 | PASS |

The as-built sits 0.31° under the cap. That is by construction (R and L were solved for α 140 at the rear stop and rounded, §1), not a tuning of this row. 0.31° is 0.13 mm of rear-pin travel at the stop (2.48°/mm, simulated): a rear stop 0.13 mm further back, or the equivalent error in R, L or the pivot, turns the row red, and 0.73 mm reaches the pivot bolt.

Not settled here: whether the 39 mm³ is in today's CAD (CAD-04); what "closed, no action" on the HandleStock master means for HandleLeft/Right; and the question for Gabriel, does 140 replace 135 as the lever's limit and are the handles his to change (morning report, SUP).

**Noticed, not edited:** the existing `lever_full_draw_angle` row is WARN whenever the angle is above 112°, including above 135°: frozen shows 140.5° WARN at full draw. It never FAILs. Left as is (no existing check edited); the new row FAILs the frozen lever.

**Line endings (audit finding 1):** `px2_twin/core/drift.py` and `tests/test_golden.py` are LF again; `git diff --stat 8813fbc HEAD` gives 8 and 4 changed lines. `targets.py` (new file) also LF. Trial merge of `origin/task/CORE-09` (audited) onto the branch: automatic, no conflict.

**Requests filed from the audit's out-of-scope notes:** TRIG-1796101181 (trigger_v3_candidate gains one FAIL through the frozen lever it carries, not through the trigger); VIS-1796101193 (three new rows, limits sub-objects).

## Acceptance
| Line | Result | Evidence |
|---|---|---|
| hand force target 100 N and strain target 1.0 % beside the fail limits 150 N, 1.5 % | PASS | `python -m pytest -q tests/test_targets.py::test_targets_exist_beside_unchanged_fail_limits` |
| no existing check becomes easier | PASS | Rerun after the rework: sim dumps, the 28 existing rows and every summary value except the pass/warn/fail counts are identical on main 5474eef (`git archive`) and on the branch for all 5 presets; the two output files are byte-identical (sha256 337511e8… both). `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<tree> python docs/core/check_existing_rows_identical.py out.json` on each tree, then `cmp`. Only additions: 3 rows. `lever.max_cad_angle_deg`, `test_golden.py`'s exact frozen FAIL set (gains `lever_rear_stop_angle`, stricter, decisions log 05:11:39) and every threshold unchanged |
| strain target a named value with source and provenance; STR-05 figures; target stays 1.0 % | PASS | `DesignTarget` in `px2_twin/core/schema.py`; figures above from fatigue.md on main (STR-05 done) |
| request CORE-1796083100 figures supersede | PASS | 0.77 % (0.40–1.23), 0.71 % (0.49–0.80), 1.4e3–7.0e4 quoted above |
| 135° limit: what it protects, from its source; rear-stop row; no existing check edited; 108.7 N against 100 N | PASS | section above; `python -m px2_twin.cli run --preset asbuilt_2026_11_30`: `lever_rear_stop_angle` 139.69 WARN, `hand_force_target` 108.68 WARN |
| all tests green | PASS | `python -m pytest -q` on the branch with main 7865035 merged: 233 passed, exit 0, 37 min 06 s on Winder (three other pytest runs active; logged as an event) |
| hand force at the three radii (CAD-02 `lever_grip`) | PASS | table above; `apply_overrides(d, {"lever.grip_radius_mm": R})`, `targets=["carriage_statics"]` |
| which hand force governs; STR-02 figures | PASS | above; `git show origin/task/STR-02:docs/strings/map.md \| grep -n "4\.0 N\|120\.1\|137\.3"` |
| SUP 05:50 rework line: LF; STR-02 current figures with commit; row WARN 135–140, FAIL above 140, 140 a named assumed value, margin to 141.5 printed, frozen lever FAIL, source quoted in note, limits.md and report | PASS | `git diff --stat 8813fbc HEAD -- px2_twin/core/drift.py tests/test_golden.py`; `python -m pytest -q tests/test_targets.py` (14 items: bands by moving the stop, inclusive bounds, note text, named values) |

## Assumptions
- 100 N hand force target, 1.0 % strain target: assumed, NORTH_STAR §4 defaults.
- Crank cap 140°: assumed (CAD_CHANGES §1, Gabriel's recorded choice). Pivot-bolt onset 141.5°: assumed (same section, "about"; not a CAD read).
- 135° = lever/handle limit, onset 134.5°, 39 mm³ at 139.7°: from the CAD change log (CAD analysis of 2026-11-29, not re-measured, not measured).
- Grip radius 227.46 in asbuilt_2026_11_30: assumed (upper bound); 216.77: assumed (CAD-02, ArmSpacer centroid).
- Rear pin at `carriage.rear_stop_x_B` −183.52 at the rear stop (quoted CAD value).

## Alternatives considered
| Option | Rear-stop row above 135° | Effect | Pick |
|---|---|---|---|
| a. FAIL above 135 (first submission) | asbuilt and frozen FAIL | A permanent FAIL on the linkage Gabriel chose, on an item §10 records as closed | withdrawn: decided without §1 and §10 |
| b. WARN above 135, no upper bound | WARN at any angle | The frozen lever (148°, 2.1 cm³ into the handles, past the pivot bolt) would only warn | rejected |
| c. WARN 135–140, FAIL above 140, 140 a named value | asbuilt WARN, frozen FAIL | Agrees with all four source statements; interference named in the note | **chosen** (SUP decision 05:45) |
| d. Edit `carriage_statics` (STR) | n/a | Not my lane; no existing check edited | rejected; core module instead |

## What I did not do or check
- Did not change any target, limit or existing row, or the STR sims.
- Did not open the CAD: whether the 39 mm³ lever/handle intersection and the 141.5° bolt contact are in today's CAD is not checked (CAD-04). The 140 and 141.5 are document values.
- The twin has no geometric check against the HandleSwivel pivot bolt; the row prints an angle margin to a quoted onset, nothing more.
- `asbuilt_2026_12_01` (CORE-09, audited, not on main when this was written) is not on this branch. Checked on a scratch trial merge of the two branches (tree 8284f3d, not pushed): `tests/test_targets.py tests/test_golden.py tests/test_drift.py` 145 passed; `asbuilt_2026_12_01` there gives `hand_force_target` 114.04 N WARN (grip 216.77), `lever_rear_stop_angle` 139.69° WARN, `limb_strain_target` 1.0004 % WARN (simulated). The full suite of the merged tree was not run.
- The STR-05 figure sits in the default strain target's `note`; a preset that overrides only `value` keeps that note text (audit out-of-scope note, not changed).
- Viewer not rendered in a browser; the scorecard prints `c.sim` and `c.note` as text.
- `px2-twin drift` exits 3 on main and on the branch with identical output (the 2026-12-01 snapshot is not in KNOWN_SNAPSHOTS until CORE-09 merges).
- Mutation runs on `tests/test_targets.py` not done as a tool run; the band tests move the stop and the bounds and assert each status.

## For the next lane
- New check ids: `hand_force_target`, `limb_strain_target`, `lever_rear_stop_angle`, sim `core_targets`. They count in `summary` pass/warn/fail.
- New named values in `limits`: `hand_force_target`, `limb_strain_target`, `lever_rear_stop_cap`, `lever_pivot_bolt_onset`, each an object (value, unit, provenance, source, note). Frozen presets do not carry them and get the defaults.
- To replace the strain target with a fatigue value: change `value`, `source`, `provenance` of `limits.limb_strain_target` (one place).
- CAD-04: when the rear-stop interference and the bolt clearance are measured in today's CAD, the two lever values are replaced in one place each (`limits.lever_rear_stop_cap`, `limits.lever_pivot_bolt_onset`); a request to CORE is enough.
- `px2_twin.core.targets.lever_angle_deg(design, x_rear_pin_B)` gives the crank angle at any rear-pin x (same linkage as carriage_statics).
- Docs: `docs/core/limits.md`.
- TRIG / VIS: see the two requests above.
