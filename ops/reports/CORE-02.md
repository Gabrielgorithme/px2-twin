# CORE-02 Reconcile twin limits with North Star defaults
Branch `task/CORE-02`, 1 commit on top of main 8813fbc, 2026-12-01.

## Result
`LimitsSpec` now holds two named design targets (`DesignTarget`: value, unit, provenance, source, note) beside the unchanged fail limits, and the core adds three check rows after the sims (`px2_twin/core/targets.py`, sim `core_targets`). No sim file changed.

| Row (new) | asbuilt_2026_11_30 | frozen_2026_11_29 | cad_baseline | Limit / target | Status rule |
|---|---|---|---|---|---|
| `hand_force_target` | 108.68 N **WARN** | 100.93 N WARN | 653.2 N WARN | 100 N target (assumed, NORTH_STAR §4) | WARN above, never FAIL |
| `limb_strain_target` | 1.0004 % **WARN** | 1.0004 % WARN | 1.19 % WARN | 1.0 % target (assumed, NORTH_STAR §4) | WARN above, never FAIL |
| `lever_rear_stop_angle` | 139.69° **FAIL** | 148.07° FAIL | 119.64° PASS | 135° (`lever.max_cad_angle_deg`) | FAIL above (interference) |

All values simulated. Unchanged existing rows on asbuilt: `carriage_hand_force` 108.7 / 150 N PASS, `draw_strain` 1.0 / 1.5 % PASS, `lever_full_draw_angle` 133.7 / 135° WARN.

**Which hand force governs design:** 100 N at the grip (`limits.hand_force_target`, assumed, NORTH_STAR §4 default). 150 N (`limits.hand_force_limit_N`) stays the fail limit. Both named, with source and provenance in the schema. Target not changed.

**Hand force at the three grip radii** (asbuilt_2026_11_30 with `lever.grip_radius_mm` overridden, carriage_statics runs, simulated; CAD-02 snapshot `2026-12-01_asbuilt.json` key `lever_grip`; 216.77 = ArmSpacer centroid, assumed; CAD bounds 203.21–227.46):

| R from lever pivot, mm | Hand force, N | vs 100 N target |
|---|---|---|
| 227.46 (PlateArm farthest point) | 108.68 | +8.7 % |
| 216.77 (ArmSpacer centroid, assumed grip) | 114.04 | +14.0 % |
| 203.21 (ArmSpacer inner bound) | 121.65 | +21.7 % |

The runs confirm the SUP 1/R arithmetic (114.04 vs 114.04; 121.65 vs 121.65): hand = τ/R exactly in carriage_statics.

**STR-02 figures** (docs/strings/map.md on branch task/STR-02, **not audited**, STR-02 state doing): today's build 100.9 N on the frozen lever; about 4.5 N at the grip per extra joule at 517 N (fit 0.224 J/N over the valid geometries); largest-energy string and anchor build 24.8 J at 119.8 N (E 35) and 136.9 N (E 40); all simulated with carriage_statics. Every route to more energy pushes past the 100 N target; overruling it is the supervisor's call after STR-03.

**Strain target vs fatigue (STR-05, merged, state done, docs/strings/fatigue.md on main):** 1e5-cycle limit, free span, factor 10 on life **0.77 %** (median of nine materials, range 0.40–1.23 %); five pultruded materials alone **0.71 %** (0.49–0.80 %); all five pultruded fail before 1e5 cycles at 1.0 % on the mean curve (1.4e3 to 7.0e4); assumed, literature; an upper bound at the limb root, where the compression face bears on the 6061 retainer crown. Against the 1.0 % default the target has no life margin on that data. Target stays 1.0 % in this task; it is replaced in one place (`_limb_strain_target()` in schema.py, or `limits.limb_strain_target.value/source/provenance` in a new preset; tested in `test_target_replaced_in_one_place_changes_the_row`). The STR-05 figure is in the target's `note`.

**What the 135° protects** (source CAD_CHANGES_2026-11-29 §6, HANDOFF line 281): the lever plates intersect HandleLeft and HandleRight from α ≈ 134.5° (39 mm³ each at the rear stop α 139.7°, HandleStock Sketch2 Line133/Line134 corner, B x −246…−256, z 8…15, y 12.6…17); "Gabriel measures 112° usable, 135° max in CAD; the lever has priority, the handles adapt". The rear stop is the largest opening of the cycle (rear pin nearest the pivot; asserted in `test_rear_stop_is_the_largest_opening`), so the limit applies there and the new row is the governing one. The core's lever angle equals carriage_statics' at every sampled pose to 1e-9° and matches the CAD's 139.69° within 0.01°.

**Noticed, not edited:** the existing `lever_full_draw_angle` row is WARN whenever the angle is above 112° (usable), including above 135°: frozen shows 140.5° WARN at full draw. It never FAILs on the 135° limit. Left as is (no existing check edited); the new rear-stop row FAILs on the same geometry, so nothing is hidden.

## Acceptance
| Line | Result | Evidence |
|---|---|---|
| hand force target 100 N and strain target 1.0 % beside the fail limits 150 N, 1.5 % | PASS | `LimitsSpec().hand_force_target.value == 100`, `limb_strain_target.value == 1.0`, `hand_force_limit_N == 150`, `limb_strain_fail_pct == 1.5`, warn 1.2: `python -m pytest -q tests/test_targets.py::test_targets_exist_beside_unchanged_fail_limits` |
| no existing check becomes easier | PASS | Sims dumps, the 28 existing rows and every summary value except the pass/warn/fail counts are sha256-identical on main 8813fbc and on the branch for all 5 presets: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<clone> python docs/core/check_existing_rows_identical.py out.json` on each clone, then diff. Only additions: 3 rows; counts on frozen fail 2→3, warn +2 |
| strain target a named value with source and provenance; STR-05 figures quoted; target stays 1.0 % | PASS | `DesignTarget` in `px2_twin/core/schema.py`; figures above from fatigue.md on main (STR-05 done) |
| request CORE-1796083100 figures supersede | PASS | 0.77 % (0.40–1.23), 0.71 % (0.49–0.80), 1.4e3–7.0e4 quoted above |
| 135° limit: what it protects, rear-stop row if it applies; as-built 108.7 N against 100 N | PASS | `lever_rear_stop_angle` 139.69° FAIL on asbuilt; 108.68 N WARN: `python -m px2_twin.cli run --preset asbuilt_2026_11_30` |
| all tests green | PASS | `python -m pytest -q`: 182 passed |
| hand force at the three radii (CAD-02 `lever_grip`) | PASS | table above; runs with `apply_overrides(d, {"lever.grip_radius_mm": R})`, `targets=["carriage_statics"]` |
| which hand force governs; STR-02 figures quoted as not audited | PASS | above |

## Assumptions
- 100 N hand force target, 1.0 % strain target: assumed, NORTH_STAR §4 defaults.
- Grip radius 227.46 in asbuilt_2026_11_30: assumed (lever reach, upper bound); 216.77: assumed (CAD-02, ArmSpacer centroid).
- 135° = start of the lever/handle clash: from the CAD change log (CAD analysis, not measured).
- Rear pin at `carriage.rear_stop_x_B` −183.52 at the rear stop (quoted CAD value, as in drift).

## Alternatives considered
| Option | Rear-stop row status above 135° | Effect | Pick |
|---|---|---|---|
| a. FAIL | asbuilt and frozen FAIL | A CAD interference shows as a failure; golden frozen FAIL set gains one id (stricter) | **chosen**: a solid clash every cocking stroke is a defect until the handles adapt |
| b. WARN | WARN | Matches the existing full-draw row's convention; hides a real clash among 7 WARNs | rejected |
| c. Edit `carriage_statics` (STR) | — | Not my lane; the brief forbids editing existing checks | rejected; core module instead |

## What I did not do or check
- Did not change any target, limit or existing row, or the STR sims.
- `asbuilt_2026_12_01` (CORE-09, needs_audit) is not on this branch; its rows will appear the same way once merged (grip 216.77 → 114.04 N).
- Did not check the handle clash volume at angles other than the CAD log's; the FAIL threshold is the stated 135°, not the 134.5° onset.
- The full-draw row's lack of a 135° FAIL is reported, not fixed (another lane's check).
- `px2-twin drift` exits 3 on both main and branch because `2026-12-01_asbuilt.json` is not yet in KNOWN_SNAPSHOTS on main (CORE-09 brings it); not touched here.

## For the next lane
- New check ids: `hand_force_target`, `limb_strain_target`, `lever_rear_stop_angle`, sim `core_targets`. They count in `summary` pass/warn/fail.
- To replace the strain target with a fatigue value: change `value`, `source`, `provenance` of `limits.limb_strain_target` (one place). Draw_force's cache key includes `limits`, so it reruns.
- `px2_twin.core.targets.lever_angle_deg(design, x_rear_pin_B)` gives the crank angle at any rear-pin x (same linkage as carriage_statics).
- Docs: `docs/core/limits.md`.
- STR / VIS: the scorecard shows `core_targets` in the sim column; no web change needed.
