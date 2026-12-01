# Audit CORE-01 #3 — PASS

Branch `task/CORE-01`, commit `5e7d6ff`, base `68cccfc`, 2026-12-01, auditor AUD-M on MSI.
All commands run from the audited clone root (`C:\PX2work\wt\AUD-M`) with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` (written `python` below). My scripts and outputs for this round are in `C:\PX2work\run\AUD-M.scratch\core01r3\`; the audit #2 scripts are in `C:\PX2work\run\AUD-M.scratch\core01\`.

The five findings of audit #2 are fixed. I confirmed each by rerunning my own audit #2 edits, then tried 19 new CAD edits on the readers added in this rework: every one gives exit 1 with a row that names the right part, and none gives a traceback. The tests fail when I break the code five different ways. I found no CAD change recorded in the three snapshots that the tool reports as `match`.

One thing the supervisor must read, under "Out of scope": the CAD-01 export pack, merged into this branch, already gives CAD values for 4 of the 9 fields the tool lists as `pending`, and 3 of them differ from the twin (nut and sear material, one slider extent). The tool does not call them a match, so it is not a wrong result, and the pack is not one of the sources this task names. It is the first thing CORE-09 should take.

## What it has to do (A.1, my words)

After each CAD pass, put every twin parameter that describes something drawn in SolidWorks beside the value the CAD has now, name where that value was read, and exit non-zero on any difference nobody has explained. It has to do this for changes nobody announced. A row may say `match` only if its CAD value would have moved had the CAD moved; a value that is quoted or cannot be read must be visibly so. It must show the known case (crank 85.0 / midarm 126.75 against 86.4 / 125.4), leave the frozen presets alone, and put corrected values in a new preset.

## Assumptions: mine vs the builder's

Mine come from the three 2026-11-30 snapshots, `CAD_CHANGES_2026-11-29.md`, `TRANSLATION_SHEET.md` and `schema.py` (audit #2 table, unchanged), and this round from an independent source the builder did not use: the CAD-01 pack `data/cad_exports/2026-11-30_v1` (meshes placed with their Load transforms, `pack.py`, `pack2.py`).

| Item | Mine | Builder | Difference |
|---|---|---|---|
| Frame, crank R, midarm L, α | B = SolidWorks world in Load; 86.4 / 125.4; 7.01 / 28.2 / 133.6 / 139.69° | same | none |
| Closer rod | CAD-00 stubs at B(−7.110, 7.926) = C(5.3225, 11.0). Pack: the two stubs span x −8.610…−5.610, z 6.426…9.426, centre B(−7.110, 7.926); y 2.5…10.0 and −10.0…−2.5 | read from CAD-00, C(5.3225, 11.0), through `frames.b_to_c` | none |
| Carriage pins | `A. Slider-1/3x33 Dowel-1/-2`. Pack mesh `3x33_Dowel__Default.stl`: shank vertices at R 1.500 (Ø3.0), head R 3.0 | Ø3.0 by part-file identity, read on `A. Arm-1/3x33 Dowel-1` | none; the pack confirms it independently |
| Carriage plate band | Pack: `PlateSliderV3-4` y 8.1…10.0, thickness 1.9 | band top 10.0 = origin-plane y, "that the origin plane is the +y face is assumed" | none; the assumption is true |
| Limbs per cam | 4 limbs, 2 at +y and 2 at −y (CAD-00 and pack) | counted per side, 2 and 2 | none |
| Slots, four plates | each plate: rear z 6.0, width 4.2, rear end x −184.9697; front z 17.0, walls R 14.9 / 19.166048 | same ten values per plate, three plate-to-plate rows at 0.001 mm | none |
| Rear stop | −183.52 is an input echoed by the export (`TOOLING_AGENT_PROMPT.md` line 35), not a CAD read; the slot end −184.97 is | row labelled `document` / `MATCH-DOC`; new bound row against the slot end | none |
| Nut and sear material | Pack: `NutV2-1` and `Sear-1` are 6061-T6 (SS) in the CAD; the twin says 7075-T6 and 4140 steel | `pending`, "no snapshot exports part materials yet" | out of scope 1 |
| Rear-pin MidPlate slider, inner end | Pack: `4.3x0 Oblong Slider-2` y 3.2…7.5; the twin has 4.5 | `pending`, "no source gives" | out of scope 1 |

## Findings

None.

## Checked and fine

- **Audit #2 finding 1** (closer rod, limbs, carriage plate). My audit #2 edits, rerun: stubs moved 1 mm → `[DRIFT] carriage.closer_rod_C twin (5.32, 11) | CAD (5.8945, 11.8202)`; suppressed and deleted → `[DRIFT] carriage.has_closer_rod twin True | CAD False`; limb removed → `limbs_per_cam twin 2 | CAD 1`; plate moved 0.4 mm → `derived:carriage_plate_top_y twin 10 | CAD 10.4`. All exit 1. `python C:\PX2work\run\AUD-M.scratch\core01\mut.py`.
- **Finding 2** (four slot plates). OutPlate front slot z, OutPlate rear width, OutPlate inner wall, mirror MidPlate rear z: each exit 1 with exactly one row, `cad_crosscheck:slots:<that plate>`.
- **Finding 3** (`dowel_d_mm`). Crank pin 3.0 → 3.5 turns only `derived:crank_pin_dowel_d` red; the field row stays `match`. Rear pin given another configuration, or its dowel moved off the pin axis → `plates_sliders.dowel_d_mm` `unread`, exit 1.
- **Finding 4** (rear slot end). Slot shortened to x −180.0 → `[DRIFT] derived:rear_stop_within_rear_slot twin -183.52 | CAD -179.9997`, exit 1.
- **Finding 5** (size tolerance). Outer wall 19.166048 → 19.157 → `derived:front_curve_outer_wall_R … delta 0.009`, exit 1. All four rear slots 4.2 → 4.202 → `plates_sliders.slot_width_mm twin 4.2 | CAD 4.202`, exit 1. Mirror OutPlate inner wall 14.9 → 14.904 → one red row.
- **New edits this round** (`python C:\PX2work\run\AUD-M.scratch\core01r3\mut3.py`, symmetric copy, unmodified = exit 0): one closer stub moved alone (`unread`); both stubs 0.015 mm (drift); front pin dowel deleted; a −y limb suppressed; a fifth limb; −y liner moved 0.3 mm; mirror body plate 0.5 mm thicker; CAD-00 front pin 1° further round the curve (`cad_crosscheck:front_curve_arc 105 | 104`); CAD-00 crank pin 0.1 mm; nut 6.8 → 7.0; carriage plate suppressed; sear pivot 0.05 mm; rear slot z 6.0 → 6.3 on all four plates (`carriage.zR`, `carriage.dx`); CAD-00 file missing (28 `unread`). 19 of 19 exit 1, 0 tracebacks.
- **Tests fail when the feature is broken.** In a scratch copy (`git archive HEAD`, `core01r3\brk`), each of these makes `python -m pytest -q -x tests/test_drift.py` fail on a named case: closer-rod presence forced to True; `SIZE_TOL` back to 0.01; the three plate cross-checks removed; the rear-stop bound forced true; `dowel_d_mm` pointed at the crank pin again. Unbroken: passes in 21 s.
- **Acceptance 1.** `python -m tools.drift --preset frozen_2026_11_29`: `lever.crank_radius_mm twin 85 | CAD 86.4`, `lever.midarm_length_mm twin 126.75 | CAD 125.4`, exit 1.
- **Acceptance 2, as far as the named sources go.** 94 leaves, 94 classified: 41 compared, 9 `pending`, 44 without counterpart (14 / 11 / 11 / 4 / 4). Counted from `--all-presets --json`.
- **Acceptance 3.** `git diff --name-status 68cccfc HEAD`: six files added, `px2_twin/cli.py` modified (+9 lines). No frozen file touched. Since audit #2 the new preset changed in one value, `bolt_nock_tang_width_mm` 6.0 → 2.5, labelled `assumed` in the report.
- **Acceptance 4.** Exit 0 on the symmetric copy, 1 with `--strict`, 2 for an unknown preset, 3 with an unclassified file in the snapshot folder, 1 on both real presets. `python -m px2_twin.cli drift` works from the repository root.
- **Gaming (F).** `git diff 8c737c1 HEAD -- px2_twin/core/drift.py`: every tolerance change is 0.01 → 0.001 or unchanged; `EXPLAINED` has the same four entries. Test lines removed (`git diff 8c737c1 HEAD -- tests/test_drift.py | grep "^-"`): the two crank-dowel expectations and one field list, which finding 3 required, logged in `ops/decisions/CORE.md` (2026-12-01 00:56:44), and replaced by stricter cases.
- **Counts reproduce.** frozen 62 match (10 `MATCH-DOC`) / 17 drift / 4 explained / 9 pending / 5 info; asbuilt 77 (12) / 2 / 4 / 9 / 5; 97 rows each = 55 + 21 + 17 + 4.
- **Chain table, rerun on the changed preset** (`python -m px2_twin.cli run --preset asbuilt_2026_11_30`, all `simulated` unless noted): hand force 108.7 N, Winkler dowel bending 187.5 MPa, flank 28.91 MPa, crank margin 1.13 mm, Hertz 1624 MPa (`assumed`), 517.0 N, 19.76 J, 1.00 %, the same 2 latch FAILs. The builder had not rerun it after the nock-tang change; it holds.
- **Convergence (D).** Arc sampling at 50 to 3200 points: lever reach 227.462, tip x −3.042, top z −1.743, slot width 4.2, Rc 17.0, rear slot end −184.9697, no failed reading, identical at every setting (`PYTHONPATH=. python C:\PX2work\run\AUD-M.scratch\core01\conv.py`).
- **Tests.** `python -m pytest -q` on `5e7d6ff`: 130 passed, exit 0, one third-party warning (`core01r3\full_suite.txt`).
- **Commit identity.** All 20 commits in `68cccfc..HEAD` carry `px2-winder@users.noreply.github.com` as author and committer. No personal address in the changed files.
- **Provenance (H).** The report labels the grip radius and nock tang `assumed`, the chain numbers `simulated`, and uses "validated" nowhere.

## Out of scope, no effect on the verdict

1. **The CAD-01 pack already answers part of what the tool calls `pending`.** `data/cad_exports/2026-11-30_v1` was merged to main at 00:39 and is in this branch since `ec5c4a5`. The task names the snapshots and CAD-02 as its sources, and the supervisor routed the pending values to CAD-02 / CORE-09, so I do not count it against CORE-01. But the reason strings and the report sentence "9 have a counterpart that no source gives" are no longer true for four fields, and request `CAD-1796083011` asks CAD for reads that are already in the repository:

   | Field | Twin (`asbuilt_2026_11_30`) | CAD-01 pack | |
   |---|---|---|---|
   | `latch.nut_material_name` | 7075-T6 | 6061-T6 (SS) (`mass_properties.json`, `A. Slider-1/NutV2-1`) | differs |
   | `latch.sear_material_name` | 4140 steel | 6061-T6 (SS) (`A. Slider-1/Sear-1`) | differs |
   | `plates_sliders.mid_bore_inner_y_mm` | 4.5 | 3.2 (`4.3x0 Oblong Slider-2`, mesh + Load transform, y 3.2…7.5) | differs |
   | `plates_sliders.out_bore_outer_y_mm` | 14.5 | 14.5 (`2x2 Oblong Slider-1/-2`, y 10.5…14.5) | agrees |

   The nut and sear hold the string, and the twin's nut yield (503 MPa) is the 7075 value. The slider difference changes nothing today: `slider_beam` with 3.2 instead of 4.5 gives the same 187.5 MPa and 28.91 MPa (`simulated`; `PYTHONPATH=. python C:\PX2work\run\AUD-M.scratch\core01r3\beam32.py`), because the sim already clips the value to 3.5. The pack also gives, as CAD reads, several values now tagged `MATCH-DOC`: carriage plate thickness 1.9 and band 8.1…10.0, the −y plate `PlateSliderV3_M-2` at −10.0…−8.1 (the transform the builder could not interpret), slider across flats 4.1, limb width 25.0, the limb material card name. Reproduce: `python C:\PX2work\run\AUD-M.scratch\core01r3\pack.py` and `pack2.py`.
2. **The stale gate watches `data/cad_snapshots/*.json` only.** A new pack under `data/cad_exports/` does not trigger exit 3. Harmless as long as every CAD pass also writes a snapshot there (CAD-02, CAD-07 and CAD-09 are defined that way).
3. `carriage.zs` prints `MATCH`, not `MATCH-DOC`, because one of its two sources is a snapshot read (rear slot z). The string-seat half (19.5) is quoted. Four cross-check rows are mixed in the same way; their notes say so.
4. A change to the reference plate `SliderBody_MidPlateV2-1` gives four red rows for one change (the builder says so). Correct, a little noisy.
5. Still open from audit #2: `lever.max_cad_angle_deg` 135 against 139.69° at the rear stop (in CORE-02); as-built hand force 108.7 N `simulated`, a lower bound, above the 100 N default; the envelope's recorded interference between the midarm thick zone and the body mid plates at stow (CAD).
6. The report's path `C:\PX2workun\CORE.scratch\…` still has the lost `\r`.

## Not checked, and why

- **SolidWorks itself.** The protocol opens the MCP to auditors for CAD-lane tasks only. The snapshots are taken as true; this round the CAD-01 pack agrees with them on every value I compared (closer rod, carriage plate, liners, nut thickness, limb count, pin shank).
- **The 12 `MATCH-DOC` values against the CAD**, beyond the four the pack gave me (plate thickness, band, across flats, limb width). Slider flat 3.0, bore 3, wall clearance, string seat, groove floor z, string lengths and limb thickness I did not derive.
- **`tests/test_drift.py` line by line** (767 lines). I judged it by breaking the code five ways and by the removed-lines diff.
- **`docs/core/drift.md`.** Searched for the pending list and the tolerance statements; not read in full.
- **The frozen preset's chain run.** Rerun in audit #2; the preset and the sims have not changed since, so only `asbuilt_2026_11_30` was rerun.
- **The simulations behind the chain table.** Numbers match; the sims are not audited here.
- **The other three presets** (`cad_baseline`, `frozen_cad_nut_z16`, `trigger_v3_candidate`): the tool runs on them (26 / 17 / 17 drifts); I did not go through their rows.
- **The Preload pose** in CAD-00 and in the pack. Not read by the tool, not compared by me.
- **Whether the pack's mesh extents are exact for curved parts.** I used them only on planar faces and on the dowel shank vertices; the pack's own README says the meshes are display tessellation.
- **Screenshots.** The deliverable is a text CLI; its output is quoted instead.
- **`px2-twin drift` from outside the repository root.** Documented as not working; not tried.
