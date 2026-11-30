# CORE-01 Drift detector: CAD vs twin parameters

Branch `task/CORE-01`, rework after audit #1 (`ops/audits/CORE-01.1.md`), 2026-12-01. PC WINDER. Audited commit was `9dc446d`; the rework is the commits after it.

## Result

`tools/drift.py` (CLI) and `px2_twin/core/drift.py` (readers, field map, comparison) compare a twin preset with the CAD as built. Also reachable as `px2-twin drift ...`.

What changed in the rework: the CAD readers no longer look for the value the twin already has. Each feature is located by where it is, and its size and position are then reported whatever they are. A value the tool is built to read and cannot read is a failure (`unread`, exit 1), never a silent `pending`, never a traceback.

| preset | match | drift | unread | explained | pending | info | exit |
|---|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 47 | 16 | 0 | 4 | 9 | 5 | 1 |
| `asbuilt_2026_11_30` | 61 | 2 | 0 | 4 | 9 | 5 | 1 |

81 rows per preset. All 94 `DesignSpec` leaves are classified once (test-enforced): 41 compared with the CAD, 9 `pending` (CAD counterpart, no source yet), 44 without counterpart (14 rules, 11 model switches, 11 solver settings, 4 materials constants, 4 assumed). Beside the field rows: 14 derived rows, 8 `cad_crosscheck:` rows (two independent CAD sources of one value), 4 `cad_snapshot:` rows.

The 16 drifts of `frozen_2026_11_29`: crank 85.0 vs 86.4, midarm 126.75 vs 125.4, α at stow / catch / full draw / rear stop (6.93 / 28.59 / 140.41 / 148.07 vs 7.01 / 28.2 / 133.6 / 139.69°), crank margin 1.04 vs 1.09, crank pin at stow 1.38 mm off, midarm plate at the rear pin 3.0 vs 2.5, stowed lever tip x 1.9 vs −3.042 and top z −0.65 vs −1.743, nut thickness 6.5 vs 6.8, bolt groove 6.0 vs 3.0, grip radius 228.96 beyond the lever's reach 227.462, and the 2 CAD asymmetries.

The 2 drifts left on `asbuilt_2026_11_30` are those CAD asymmetries (midarm pair at y −2.0…3.0; CableKnob-2 at y −27.777 against +27.677), still open with CAD (`ops/requests/done/CAD-1796070246.md`). They stay red on purpose.

### Answers to audit #1

| # | Finding | What was done | Evidence |
|---|---|---|---|
| 1 | A real CAD change gave exit 0 (`front_curve_R`, `midarm_attach_offset`, `bolt_groove_width` became `pending`) | The stow curve is now the one centre in the front slot that carries two arcs of different radius; Rc = inner wall + half the measured slot width. The midarm bore is the hole nearest the rear pin, whatever its offset or radius. The groove is the two nut faces between the outer two; any other count is `unread`. A `Cad` field or derived row without its reading is `unread` and counts like a drift. | The auditor's edit (inner wall R 14.9 → 15.9, CAD made symmetric): `[DRIFT] stow.Rc_mm twin 17 \| CAD 18`, plus `cad_crosscheck:front_curve_R`, **exit 1** (was 0). Tests `test_cli_fails_and_names_the_field_when_the_cad_moves`, `test_a_cad_field_without_its_reading_is_unread_never_pending` (all 41 fields). |
| 2 | Other CAD changes crashed with `IndexError` | No reader selects by expected radius or z any more. Slots are the openings that hold the rear / front pin; width and z come from their two long walls. Dowel Ø is the shank end face of `3x27 Dowel-1`; the PlateArm bore that holds it is a separate row. Each reader runs inside a guard: an exception becomes `unread` rows that name the reader and the reason. | Slot 4.2 → 4.4: `plates_sliders.slot_width_mm` drift, CAD 4.4. Rear slot z 6 → 7: `carriage.zR` drift, CAD 7.0. Front slot z 17 → 18: `carriage.zF` drift, CAD 18.0. Crank-pin bore Ø3 → Ø4: `derived:crank_pin_bore_d` drift, CAD 4.0. Midarm bore 1.5 mm off: `carriage.qz` drift, CAD 1.5. The auditor's own slot edits change the end arcs but not the walls; that is not one consistent slot, and the tool says so: `unread`, "end arc R 2.2 … disagrees with the walls", exit 1. |
| 3 | CAD-00 front pin not read; dx, arc and Rc compared with typed constants | The front pin is read. `carriage.dx` = √(pin spacing² − (front slot z − rear slot z)²) = √(22.8254² − 11²) = 20.0000. `stow.arc_deg` = angle of the front pin about the CAD curve centre = 104.000°. Rc from the slot walls 17.0 is cross-checked against the front pin's distance to the curve centre, 17.0003. The document values (C(20, 11), 104°) are now only the second source in `cad_crosscheck:` rows. | `python -m tools.drift --preset asbuilt_2026_11_30 \| grep -A1 "carriage.dx\|arc\|front_curve"`; front pin moved 0.5 mm in a copy: `carriage.dx` drift 20.511, `stow.arc_deg` drift, `cad_crosscheck:front_curve_R` drift. |
| 4 | Grip radius 227.46 presented as read from the CAD | Accepted. The CAD defines no grip point. `lever.grip_radius_mm` is now `pending`, not compared. The lever's farthest point (227.462) is shown beside it as an upper bound, and one new row checks only grip ≤ reach. The preset description and this report label 227.46 `assumed`. See "Alternatives considered" for what it does to the hand force. Request `CAD-1796080245` asks CAD for the grip point. | `python -m tools.drift --preset asbuilt_2026_11_30 \| grep -A2 grip`; test `test_grip_radius_is_not_presented_as_a_cad_value`. |
| 5 | Nut and sear material names classed "no CAD counterpart" | Both are `pending`, listed, and seen by `--strict`. Same request to CAD. | `python -m tools.drift --preset asbuilt_2026_11_30 \| grep material`; test `test_cad_materials_are_pending`. |
| 6 | No test exercised a reader | 27 parametrised cases edit copies of the snapshot files and run the real readers, at least one per reader (`test_every_reader_has_a_mutation_case` fails if a reader is added without one). On a CAD copy with the two known asymmetries removed the CLI exits 0 through the real readers; each edit must then turn the named row into `drift` with the new CAD value, or `unread`. The old exit-0 test, which replaced `read_cad` by a stub, is gone. | `python -m pytest -q tests/test_drift.py` → 49 passed. |

Also done from the audit's "out of scope" list: the preset description now lists `out_bore_outer_y_mm` 14.5 and `mid_bore_inner_y_mm` 4.5 as kept although the CAD changed the sliders. No number in `asbuilt_2026_11_30.json` changed in the rework (`git diff 9dc446d -- data/presets` shows the description line only), so the chain table below is unchanged.

New rows that came out of reading the geometry instead of quoting it (all match on `asbuilt`): front slot width 4.2; stow curve outer wall 19.166 against `stow_kinematics`' own √(Rc² + 1.5²) + 2.05 + 0.05 = 19.1660 (a CAD check on the slider flat 3.0, across flats 4.1 and clearance 0.05 together, which were document quotes only); curve centre z 0.0 = zF − Rc.

**What the as-built linkage does to the chain** (`px2-twin run`, both presets, `simulated` unless noted; the drift tool does not compute these):

| output | frozen_2026_11_29 | asbuilt_2026_11_30 |
|---|---|---|
| max lever hand force | 100.9 N | **108.7 N** with the grip radius `assumed` at the lever's reach, so a lower bound (limit 150 N; North Star default about 100 N) |
| lever angle at full draw | 140.5° | 133.7° (CAD states 133.6°) |
| Winkler dowel bending (slider_beam) | 152.9 MPa | **187.5 MPa** / 500 (midarm plate 3.0 → 2.5 mm; slider y extents still pre-change) |
| Winkler flank pressure | 27.44 MPa | 28.91 / 60 MPa |
| crank margin at stow | 1.08 mm | 1.13 mm (limit 1.0) |
| nut/sear Hertz (WARN, `assumed`) | 1661 MPa | 1624 MPa (nut 6.5 → 6.8) |
| peak hook force, stored energy, strain | 517.0 N, 19.76 J, 1.00 % | unchanged |

Both presets keep the same 2 latch FAILs (corner distance, hold angle); the latch geometry did not change. Those belong to the latch/TRIG work.

## Acceptance

| # | Line | Verdict | Evidence |
|---|---|---|---|
| 1 | reports the known drift 85.0 / 126.75 vs 86.4 / 125.4 | PASS | `python -m tools.drift --preset frozen_2026_11_29 --quiet` prints `[DRIFT] lever.crank_radius_mm twin 85 \| CAD 86.4` (source `D6@Sketch1@PlateArm`) and `lever.midarm_length_mm twin 126.75 \| CAD 125.4` (`D14@Sketch1@PlateMidarmV2`). Test `test_known_drift_crank_and_midarm`. |
| 2 | every DesignSpec value with a CAD counterpart is compared, CAD source named | PASS for the 41 values a source gives; 9 have a counterpart that no snapshot or document gives and are listed as `pending` (not compared) | 41/41 `Cad` fields reach match / drift / explained on both presets, each with a non-empty source (`test_cad_fields_are_all_compared`, `test_every_compared_row_names_its_cad_source`). The 9 `pending`: slider y extents (2), nut stop angles (2), trigger finger radius, nut/sear contact radius, nut and sear material, grip radius. `--strict` fails on them. 16 of the 41 are still compared with a document quote, not a snapshot (list under "What I did not do"). |
| 3 | frozen presets untouched; corrected values in a new preset | PASS | `data/presets/asbuilt_2026_11_30.json` is new. `test_frozen_files_untouched` pins the SHA-256 of `cad_baseline`, `frozen_2026_11_29`, `frozen_cad_nut_z16` and `2026-11-29_baseline.json`. `git diff origin/main --stat -- data/presets` shows only the new file. |
| 4 | runs from the CLI, non-zero on unexplained drift | PASS | `python -m tools.drift` and `python -m px2_twin.cli drift`: exit 1 on frozen and on asbuilt; exit 0 on a CAD copy without the two asymmetries (`test_cli_zero_on_a_clean_symmetric_cad`, real readers); exit 1 again for each of the 27 CAD edits; exit 1 with `unread` rows when a feature or the CAD-00 file is missing; exit 2 for an unknown preset or an unparsable file; exit 3 for a snapshot file not listed in `KNOWN_SNAPSHOTS`. |

Tests: `python -m pytest -q tests/test_drift.py` → 49 passed. Full suite: `python -m pytest -q` → 78 tests, all passed, exit 0, one third-party StarletteDeprecationWarning (output in `C:\PX2workun\CORE.scratch\pytest_rework.txt`; 43 before the rework + 35 new drift tests). The full run was on commit `d2bf604`. The one commit after it restores the arc-midpoint check on outline sampling in `px2_twin/core/drift.py`, which only `tests/test_drift.py` imports; those 49 tests were rerun on the final code and pass.

## Assumptions

- `lever.grip_radius_mm` 227.46 in `asbuilt_2026_11_30`: `assumed`. It is the lever's farthest point from the pivot (CAD geometry), taken as the grip radius because nothing defines the real grip point. Upper bound on the arm, lower bound on the hand force.
- Tolerances: lengths 0.01 mm (the envelope's world-to-B residual is 0.0033 mm), angles 0.01°. Quoted document values carry their printed rounding (α catch / full draw and the 104° quote ±0.05°, crank margin ±0.005 mm). `assumed`: a choice, not derived. None was changed in the rework.
- `derived:crank_pin_stow_B` tolerance 0.0273 mm = 0.01 + the 0.0035 mm frame residual propagated through the linkage (unchanged, logged in `ops/decisions/CORE.md`).
- The saved Load pose is taken as the stow end of travel, so the front pin's angle about the curve centre is the stow arc angle. The pose record says "mechanism STOWED"; the change log gives the same end point (1.285, −4.113).
- `carriage.qx/qz` are compared as B components in the saved pose (carriage rotated at stow). Exact for the twin's (0, 0); a non-zero CAD offset would be reported with the right magnitude but in B axes, not carriage axes.
- Explained differences (each pins both values): nut pivot z 17.0 sim vs 16.0 CAD (CAD-02); E 35 `assumed` vs 40 on the CAD card (CORE-03); limb width 20 vs 25 and primary string +20 (Gabriel's decisions).
- Values in `asbuilt_2026_11_30` that are not CAD readings: grip radius (above), E 35 GPa `assumed`, limb width 20 and primary +20, nut pivot z 17.0, slider y extents 14.5 / 4.5 kept from before the slider change.

## Alternatives considered

**Grip radius** (finding 4). Hand force = lever torque / grip radius in `carriage_statics`, so it scales exactly as 1/R (`carriage_statics/sim.py:79`). The rows are the 108.68 N run scaled by 227.46 / R: `simulated`, each with an `assumed` radius.

| grip radius | where | max hand force |
|---|---|---|
| 228.96 | the 2026-11-29 grip point B(−1.24, −5.86); 1.5 mm beyond the lever as built | 108.0 N |
| **227.46** | farthest point of the CAD lever (kept in the preset) | **108.7 N** |
| 218.81 / 212.62 | nearest points of the two M3x25 screws at the lever end | 113.0 / 116.3 N |
| 203.22 | nearest point of `ArmSpacer-1`, the part joining the two lever plates at the end | 121.6 N |

I kept 227.46 and labelled it. It is the only one of these that is a definite geometric fact about the lever, and choosing a spacer or screw radius would be inventing a grip point. But the real hand force is more likely 113–122 N than 108.7 N: all of these are above the North Star's 100 N default. CAD has the request; CORE-02 should carry the range, not the single number.

**The auditor's inconsistent slot edits** (end arcs changed, walls not). Two options: trust the arcs and report 4.4, or refuse to report a width for a slot whose walls say 4.2 and whose ends say 4.4. I chose the second (`unread`, exit 1, reason printed). A real SolidWorks export cannot produce that shape, and a number picked from half of an inconsistent feature would be a guess.

**Symmetry rows** (unchanged from the first submission): counted as drift, so `asbuilt` stays at exit 1 until CAD answers.

## What I did not do or check

- 16 of the 41 compared field values still rest on a document quote because no snapshot carries them: limb width, thickness, count and E card; both string deltas; string seat (hx, zs); closer rod position and presence; carriage plate thickness; slider flat, across flats and bore; slot wall clearance; groove floor z. So do 3 derived rows: α at catch, α at full draw and the crank margin (the rear-pin x at catch −35.21 and at full draw −180.8 are quoted too). The outer-wall row now checks flat, across flats and clearance together against the CAD, but not one by one.
- `stow.zmax_mm` 23 is a rule. The CAD plate top (23.0) is shown beside it as `info`; if the plates grew, no row would turn red. Whether the plate top should be a compared value is a CORE-02 question (it is a limit, I did not touch it).
- The stow curve centre x is −15.2097 in the CAD; the twin derives its own from the catch position (brace x − hx + dx), which is not a `DesignSpec` field, so it is not compared. The known 0.037 mm catch offset of the stow sim (first report) is still there.
- Only the +y body plates and the +y midarm plate are read for slots and bores. The −y mirror plates are in the snapshot and are not compared with the +y ones, except the midarm band.
- Latch polygons, nut stop angles, trigger finger radius, contact radius: `pending`, wait for CAD-02.
- CAD-00's Preload pose is not read.
- Sampling: arcs are sampled at 400 points for the outline extremes and the point-in-opening test. 100, 200, 800 and 1600 points give the same 7 readings to the printed digit (`C:\PX2work\run\CORE.scratch\selfaudit.py`).
- The default preset of `px2-twin run` is still `frozen_2026_11_29` (supervisor's call). `px2-twin drift` works only from the repository root.
- Mistake to report: while replaying the auditor's `mutate.py` and `check2.py` I ran copies whose output path I had failed to redirect, so they rewrote `C:\PX2work\run\AUD-W.scratch\snap` and `snap2` (the scripts' own scratch output, same content as the scripts always write). Logged with the helper. Nothing else outside my paths was written. OneDrive was only read.

## For the next lane

- Run `python -m tools.drift --preset <name>` after every CAD pass. `--json audit_out/drift.json` writes all rows and `failed_readings`; `--all-presets` checks every preset; `--strict` also fails on `pending`.
- Status `unread` means the tool could not find a feature it is built to read. The row's source line names the reader and the reason. Fix the reader or the snapshot; do not ignore it.
- CAD-02: a new snapshot file makes drift exit 3 until it is listed in `px2_twin/core/drift.py::KNOWN_SNAPSHOTS`. The readers need, per part, `side_faces_B` with loops of line / arc / circle segments (envelope format), the rear and front pin positions of the saved pose, and the `source_dims`. Please add: the grip point, part materials, slider y extents, PlateSliderV3 (plate thickness, string seat, closer rod), nut stops (requests `CAD-1796070246`, `CAD-1796080245`).
- A new `DesignSpec` field must be added to `FIELD_MAP`; a new reader needs a mutation case in `tests/test_drift.py`. Both are test-enforced.
- CORE-02: as-built hand force is at least 108.7 N (`simulated`, grip radius `assumed`), likely 113–122 N, against the 100 N default.
