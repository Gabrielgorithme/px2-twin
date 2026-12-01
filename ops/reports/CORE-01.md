# CORE-01 Drift detector: CAD vs twin parameters

Branch `task/CORE-01`, second rework, after audit #2 (`ops/audits/CORE-01.2.md`, audited commit `8c737c1`), 2026-12-01. PC WINDER. The rework is the commits after `8c737c1`. Audit #1's answers are in the git history of this file (`git show 8c737c1:ops/reports/CORE-01.md`); audit #2 confirmed all six.

## Result

`tools/drift.py` (CLI) and `px2_twin/core/drift.py` (readers, field map, comparison) compare a twin preset with the CAD as built. Also reachable as `px2-twin drift ...`.

| preset | match | of which MATCH-DOC | drift | unread | explained | pending | info | exit |
|---|---|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 62 | 10 | 17 | 0 | 4 | 9 | 5 | 1 |
| `asbuilt_2026_11_30` | 77 | 12 | 2 | 0 | 4 | 9 | 5 | 1 |

97 rows per preset: 55 field rows, 21 derived rows, 17 `cad_crosscheck:` rows (CAD against CAD), 4 `cad_snapshot:` rows. All 94 `DesignSpec` leaves are classified once (test-enforced): 41 compared with the CAD, 9 `pending`, 44 without counterpart (14 rules, 11 model switches, 11 solver settings, 4 material constants, 4 assumed). Of the 41 compared fields, 27 are read from the snapshots and 14 still rest on a quoted value.

`MATCH-DOC` is new: a match whose CAD side is only a value quoted from a document is printed with that tag and counted under each preset. Such a row cannot turn red after a CAD pass.

The 17 drifts of `frozen_2026_11_29`: crank 85.0 vs 86.4, midarm 126.75 vs 125.4, α at stow / catch / full draw / rear stop (6.93 / 28.59 / 140.41 / 148.07 vs 7.01 / 28.2 / 133.6 / 139.69°), crank margin 1.04 vs 1.09, crank pin at stow 1.38 mm off, midarm plate at the rear pin 3.0 vs 2.5, stowed lever tip x 1.9 vs −3.042 and top z −0.65 vs −1.743, nut thickness 6.5 vs 6.8, bolt groove 6.0 vs 3.0, nock tang 6.0 wider than the CAD groove 3.0 (new row), grip radius 228.96 beyond the lever's reach 227.462, and the 2 CAD asymmetries.

The 2 drifts left on `asbuilt_2026_11_30` are those CAD asymmetries (midarm pair at y −2.0…3.0; CableKnob-2 at y −27.777 against +27.677), still open with CAD (`ops/requests/done/CAD-1796070246.md`). They stay red on purpose.

### Answers to audit #2

Evidence column: `python C:\PX2work\run\CORE.scratch\r3_replay.py` from the repository root replays the auditor's edits through the CLI on a CAD copy made symmetric (unmodified: exit 0, 0 red rows). Output in `C:\PX2work\run\CORE.scratch\r3_replay.txt`. The same edits are test cases.

| # | Finding | What was done | Evidence (was exit 0 in the audit) |
|---|---|---|---|
| 1 | Closer rod, limb count and carriage plate y were typed constants although CAD-00 holds them | New readers on `load_saved_pose.components`. **Closer rod**: the `3x7.5 Dowel` components of `A. Slider-1`; present = both unsuppressed; position = their axis in the carriage frame (origin CAD-00 rear pin, front pin at C(dx, zF − zR), tilt −55.109°, through `frames.b_to_c`) = C(5.3225, 11.0) against the twin's (5.32, 11.0). The typed C(5.32, 11) is now only the second source of a cross-check row. **Limbs**: unsuppressed `25mm Limb` components of `A. Riser-1`, counted per side (2 and 2); the −y side is its own row. **Carriage plate**: new row, upper edge of the twin's band (10.0) against the origin-plane y of `PlateSliderV3-4` (10.0). | Dowels moved 1 mm: `[DRIFT] carriage.closer_rod_C twin (5.32, 11) \| CAD (6.3225, 11)`, exit 1. Suppressed, and deleted: `[DRIFT] carriage.has_closer_rod twin True \| CAD False` plus `closer_rod_C` `unread`, exit 1. One of two suppressed: `unread`, exit 1. Limb removed: `[DRIFT] derived:limbs_per_cam_neg twin 2 \| CAD 1`, exit 1. Plate moved 0.4 mm: `[DRIFT] derived:carriage_plate_top_y twin 10 \| CAD 10.4`, exit 1. |
| 2 | Only one of the four slot plates was read | Both slots are read on all four plates (`SliderBody_MidPlateV2-1`, `SliderBody_OutPlateV2-1`, the two mirror plates) as one tuple per plate: rear z, rear width, rear end x, front end x, front z, front width, curve centre x and z, inner wall R, outer wall R. Three rows `cad_crosscheck:slots:<plate>` compare each other plate with MidPlateV2-1 (the plate the field rows use) at 0.001 mm. A plate that cannot be read is `unread` alone. | OutPlate front slot z 17 → 18, OutPlate rear slot 4.2 → 4.6, OutPlate inner wall R 14.9 → 15.9, mirror MidPlate rear slot z 6 → 7: each gives exactly one red row, `cad_crosscheck:slots:<that plate>`, exit 1; the delta tuple is non-zero only in the changed element (`test_only_the_edited_plate_or_pin_is_blamed`). |
| 3 | `dowel_d_mm` was compared with the crank pin | The field row is now the carriage rear pin: the dowel component of `A. Slider-1` on the rear pin axis in CAD-00 (`3x33 Dowel-2`, file `Fasteners\3mm\3x33 Dowel.SLDPRT`, config `Default`, not suppressed). The pin instance has no geometry in any snapshot, as the audit says. Its part file does: the envelope holds `A. Arm-1/3x33 Dowel-1`, same file and configuration, and the shank Ø is read there (3.0). The source line says exactly this. If the pin becomes another file or configuration, the row is `unread`. Front pin and crank pin are separate derived rows. New bound row: Ø3.0 pin in the Ø3.1 midarm bore. See "Alternatives considered". | Crank pin 3.0 → 3.5: one red row, `derived:crank_pin_dowel_d`; `plates_sliders.dowel_d_mm` stays `match` (`test_crank_pin_change_is_not_blamed_on_the_carriage_pins`). 3x33 Dowel part 3.0 → 3.5: `[DRIFT] plates_sliders.dowel_d_mm twin 3 \| CAD 3.5` and `derived:front_pin_dowel_d`, exit 1. Rear pin replaced by another part file: `unread`, exit 1. |
| 4 | The rear slot's end was read and dropped; the rear stop's source was overstated | New bound row `derived:rear_stop_within_rear_slot`: the twin's rear stop (−183.52) must be in front of the centre of the slot's rear round end (CAD −184.9697, margin 1.45 mm). Full draw (−180.8) is in front of the rear stop, so the same bound covers it. `carriage.rear_stop_x_B` is now labelled for what it is: the envelope's −183.52 was an input given to the export (`TOOLING_AGENT_PROMPT.md` step 3: "between stow x_B −19.18 and rear stop −183.52"), so the row is `document` and prints `MATCH-DOC`. The other echoed input, stow x −19.18, is no longer used: the crank margin is computed from the CAD R, L, pivot bore and saved rear pin (1.091), with the change log's 1.09 as second source. | Slot shortened to x −180.0: `[DRIFT] derived:rear_stop_within_rear_slot twin -183.52 \| CAD -180`, plus the three plate cross-checks, exit 1. |
| 5 | 0.01 mm tolerance on sizes whose whole value is 0.05 mm | Sizes (slot widths, wall radii, Rc, plate thicknesses, nut thickness, groove, dowel and bore diameters) are compared at 0.001 mm. Positions stay at 0.01 mm. Wall radii are kept to 1e-6 instead of 1e-4. The consistency checks inside one slot (walls against round ends, face against face) are at 0.001 mm too. | Outer wall 19.166048 → 19.157: `[DRIFT] derived:front_curve_outer_wall_R twin 19.166048 \| CAD 19.157 delta 0.009`, exit 1. Rear slot 4.2 → 4.204 and inner wall 14.9 → 14.905 are reported (`m_rear_slot_4_microns`, `m_inner_wall_5_microns`). Twin side: clearance 0.05 → 0.041, slot 4.195, Rc 17.004, dowel 2.995 each give a drift (`test_size_rows_see_a_few_micrometres`). |

Report sentences the audit quoted are corrected: nothing is said to be "not in any snapshot" unless it is; the slots are read on four plates.

### Also done, not asked by a finding

- From the audit's "out of scope": `MATCH-DOC` (above). `asbuilt_2026_11_30` described a 6.0 mm nock tang in a 3.0 mm groove: `bolt_nock_tang_width_mm` is now 2.5 (the flat tang of `CAD_CHANGES` sec. 10; not a CAD value, there is no bolt part) and a bound row `derived:nock_tang_fits_groove` checks tang ≤ CAD groove on every preset. No simulation reads the tang width (`grep -rn bolt_nock_tang_width_mm px2_twin --include=*.py` finds the schema and `drift.py` only), so the chain table below is unchanged.
- Same kind of gap, found by looking for it: the −y side was read only for the midarm band and the cable post. Four mirror cross-checks added (CAD +y against CAD −y): body plate y levels (3.5 / 7.5 / 10.5 / 12.5), liner gap (8.0…10.0), midarm attach offset, lever reach and tip of `PlateArm_ M-1` (227.462, −3.042). All agree today.
- Request `CAD-1796083011` to CAD: what the next export needs so that the 14 quoted fields become CAD reads, and one look at `PlateSliderV3_M-2` (transform T y −9.065; the −y carriage plate cannot be compared until that is understood).

**What the as-built linkage does to the chain** (`px2-twin run`, both presets, `simulated` unless noted; the drift tool does not compute these; unchanged since the first submission, reproduced by both audits):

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
| 2 | every DesignSpec value with a CAD counterpart is compared, CAD source named | PASS for the 41 values a source gives (27 from snapshots, 14 from a quoted value, tagged `MATCH-DOC` when they match); 9 have a counterpart that no source gives and are listed as `pending`, not compared | 41/41 `Cad` fields reach match / drift / explained on both presets, each with a non-empty source (`test_cad_fields_are_all_compared`, `test_every_compared_row_names_its_cad_source`). `--strict` fails on the 9 `pending`: slider y extents (2), nut stop angles (2), trigger finger radius, nut/sear contact radius, nut and sear material, grip radius. |
| 3 | frozen presets untouched; corrected values in a new preset | PASS | `data/presets/asbuilt_2026_11_30.json` is new on this branch. `test_frozen_files_untouched` pins the SHA-256 of `cad_baseline`, `frozen_2026_11_29`, `frozen_cad_nut_z16` and `2026-11-29_baseline.json`. `git diff origin/main --stat -- data/presets` shows only the new file. |
| 4 | runs from the CLI, non-zero on unexplained drift | PASS | `python -m tools.drift` and `python -m px2_twin.cli drift`: exit 1 on frozen and on asbuilt; exit 0 on a CAD copy without the two asymmetries (`test_cli_zero_on_a_clean_symmetric_cad`, real readers); exit 1 for each of the 55 CAD edits of `CASES` (27 before this rework, 28 new); exit 1 with `unread` rows when a feature or the CAD-00 file is missing; exit 2 for an unknown preset or an unparsable file; exit 3 for a snapshot file not listed in `KNOWN_SNAPSHOTS`. |

Tests: see the last lines of "What I did not do or check" for the exact runs.

Existing test lines changed in this rework (`git diff 8c737c1 HEAD -- tests/test_drift.py | grep "^-"`; logged in `ops/decisions/CORE.md`): the two crank-dowel cases and one CLI assertion expect the row `derived:crank_pin_dowel_d` instead of `plates_sliders.dowel_d_mm` (finding 3 asked for exactly that; a new test asserts the field stays `match`); the expected set of cross-check rows grew by 9; the set of fields where `asbuilt` differs from `frozen` gained the nock tang; the `_slot` helper finds a slot on any of the four plates. Nothing was removed or loosened. The only tolerance change is the tightening of finding 5.

## Assumptions

- `lever.grip_radius_mm` 227.46 in `asbuilt_2026_11_30`: `assumed`. The lever's farthest point from the pivot, taken as the grip radius because nothing defines the real grip point. Upper bound on the arm, lower bound on the hand force.
- `latch.bolt_nock_tang_width_mm` 2.5 in `asbuilt_2026_11_30`: `assumed`, from the decision in `CAD_CHANGES` sec. 10. Not a CAD value.
- Carriage pin diameter: `simulated` from CAD geometry in this sense only: the pins are identified in CAD-00 by position, and the diameter is that of their part file read on another instance. It assumes the two instances of one part file and configuration have the same shank, which SolidWorks guarantees.
- `derived:carriage_plate_top_y` assumes the origin plane of `PlateSliderV3-4` (y 10.0) is the plate's +y face. It coincides with the liner face at y 10.0, but the snapshot does not give the extrusion direction. The row sees the plate move in y; it does not prove the band's lower edge. The note of the row says so.
- Closer rod in the carriage frame: the frame is defined by the two CAD-00 pins with the front pin at C(dx, zF − zR), dx and the slot heights being themselves CAD reads.
- Tolerances: positions 0.01 mm (twin B values have 2 decimals; frame residual 0.0033 mm), sizes 0.001 mm (new, tightened), angles 0.01°. Quoted values carry their printed rounding (α catch / full draw and the 104° quote ±0.05°, crank margin quote ±0.005 mm). `assumed`: choices, logged in `ops/decisions/CORE.md`.
- `derived:crank_pin_stow_B` tolerance 0.0273 mm = 0.01 + the 0.0035 mm frame residual propagated through the linkage (unchanged).
- The saved Load pose is taken as the stow end of travel. The pose record says "mechanism STOWED"; the change log gives the same end point (1.285, −4.113).
- Explained differences (each pins both values, unchanged): nut pivot z 17.0 sim vs 16.0 CAD (CAD-02); E 35 `assumed` vs 40 on the CAD card (CORE-03); limb width 20 vs 25 and primary string +20 (Gabriel's decisions).
- Values in `asbuilt_2026_11_30` that are not CAD readings: grip radius and nock tang (above), E 35 GPa `assumed`, limb width 20 and primary +20, nut pivot z 17.0, slider y extents 14.5 / 4.5 kept from before the slider change.

## Alternatives considered

**`dowel_d_mm` (finding 3).** The audit allowed two fixes.

| option | what the row would say | turns red when |
|---|---|---|
| a. `pending` | no CAD value for the carriage pins | never |
| **b. part-file identity (kept)** | rear pin = `3x33 Dowel` (CAD-00, by position); Ø3.0 read on the envelope's instance of that file | the part's shank changes; the pin becomes another file or configuration (`unread`); the pin is removed or suppressed (`unread`) |

I kept b. The Winkler dowel bending goes as 1/d³ (187.5 MPa at Ø3.0, `simulated`), so a row that can never turn red on this field is the worse choice, and b states nothing that is not in the two files. What b cannot see: a change of the pin made in place on a part file whose only exported instance is elsewhere would still be seen (same file); a pin swapped for a file the envelope does not export is `unread`, not a value.

**Other slot plates (finding 2).** Either compare the twin with each plate (about 24 more rows) or compare the plates with each other (3 rows). I kept the second: the twin's single zR, zF, width and Rc are already compared with MidPlateV2-1, and a plate that differs from it is named in one row with both tuples. The front slots of the Out plates are shorter than the Mid plates' (straight run ends at x −164.97 against −179.65, no closer branch), so whole outlines cannot be compared; the ten named values can, and are equal to 1e-6 today.

**Grip radius** (audit #1, unchanged). Hand force scales as 1/R: 108.0 N at the old grip point 228.96 (1.5 mm beyond the lever as built), **108.7 N** at the lever's reach 227.46 (kept, `assumed`), 113.0 / 116.3 N at the two end screws, 121.6 N at `ArmSpacer-1`. All above the North Star's 100 N default. CORE-02 should carry the range.

## What I did not do or check

- 14 compared fields still rest on a quoted value because no snapshot carries them: limb width, thickness and E card; both string deltas; string seat (`hx`; `zs` = quoted seat + CAD slot z); rear stop x; carriage plate thickness; slider flat, across flats and bore; slot wall clearance; groove floor z. Two derived rows too: α at catch and at full draw (rear-pin x −35.21 and −180.8 are quoted). The outer-wall row checks flat, across flats and clearance together against the CAD, not one by one.
- The rear stop itself has no CAD read. The bound row only says the slot allows it. The `RearPin_TravelLimit` mate (0 – 165.34 mm) is in the change log, not in a snapshot.
- The −y carriage plate `PlateSliderV3_M-2` is not compared (its CAD-00 transform is not understood; in the request to CAD).
- The slot liners (`IgliCoating-*`) carry the same two openings as the plates; they are not compared with the plates. The `SliderBody_MidPlate2` plates have no slot.
- The groove floor z_B 22.5 cannot be read from the latch-faces file: the nut is not in its latched pose there (audit #2 agrees).
- `stow.zmax_mm` 23 is a rule. The CAD plate top (23.0) is shown beside it as `info`; if the plates grew, no row would turn red. CORE-02's question.
- The stow curve centre x is −15.2097 in the CAD; the twin derives its own from the catch position, which is not a `DesignSpec` field, so it is not compared.
- `carriage.qx/qz` are compared as B components in the saved pose. Exact for the twin's (0, 0).
- Latch polygons, nut stop angles, trigger finger radius, contact radius: `pending`, wait for CAD-02. CAD-00's Preload pose is not read.
- Sampling: outline extremes and the point-in-opening test use 400 points per arc; audit #2 found the readings identical from 50 to 3200 points. I did not repeat that after this rework; the sampling code did not change.
- When the reference plate MidPlateV2-1 itself changes, the three plate cross-checks turn red together with the field row. That is correct (the plates disagree) but it is four rows for one change.
- The default preset of `px2-twin run` is still `frozen_2026_11_29` (supervisor's call). `px2-twin drift` works only from the repository root.
- I did not rerun the simulation chain for `asbuilt_2026_11_30` after changing the nock tang; the evidence that it is unchanged is that no simulation reads the field (grep above) and that the full test suite passes.
- Test runs: `python -m pytest -q tests/test_drift.py` → 84 passed on the final code. Full suite `python -m pytest -q`: result and commit in the line below.

Full suite, `python -m pytest -q` on commit `9c6a277` (final code merged with `origin/main`; the commits after it touch only this report): 130 tests, 0 failed, exit 0, one third-party StarletteDeprecationWarning. Output in `C:\PX2work\run\CORE.scratch\pytest_rework2_final.txt` (the project's `-q -q` setting prints dots and no count; 130 is the number of dots, 84 of them in `tests/test_drift.py`). The run takes about 10 minutes on WINDER.

## For the next lane

- Run `python -m tools.drift --preset <name>` after every CAD pass. `--json audit_out/drift.json` writes all rows, `failed_readings` and `match_on_document_only`; `--all-presets` checks every preset; `--strict` also fails on `pending`.
- `unread` means the tool could not find a feature it is built to read. The row's source line names the reader and the reason. Fix the reader or the snapshot; do not ignore it.
- `MATCH-DOC` means nothing was read from the CAD for that row.
- CAD-02: a new snapshot file makes drift exit 3 until it is listed in `px2_twin/core/drift.py::KNOWN_SNAPSHOTS`. The readers need, per part, `side_faces_B` with loops of line / arc / circle segments and `file` / `config` (envelope format); the rear and front pin positions and the component list of the saved pose (CAD-00 format); the `source_dims`. Requests open or answered: `CAD-1796070246`, `CAD-1796080245`, `CAD-1796083011`.
- A new `DesignSpec` field must be added to `FIELD_MAP`; a new reader needs a mutation case in `tests/test_drift.py`. Both are test-enforced.
- CORE-02: as-built hand force is at least 108.7 N (`simulated`, grip radius `assumed`), likely 113–122 N, against the 100 N default.
- TRIG / BAL: `asbuilt_2026_11_30` now carries the 2.5 mm nock tang; `frozen_2026_11_29` still has 6.0 in a 6.0 groove and fails the new bound against the CAD's 3.0 groove.
