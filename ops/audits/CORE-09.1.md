# Audit CORE-09 #1 — REWORK

Branch `task/CORE-09`, commit `9a8ef4940d7dad3dbc6e200ffb4dd90cea8bb38f` (base `aa7496302ac7`), 2026-12-01, auditor AUD-M on MSI.
All commits carry `px2-winder@users.noreply.github.com`. No personal data or credentials in the diff.

Two findings. Everything else in the acceptance list was reproduced and holds.

## What it has to do (A.1, my words)

After a CAD pass, every twin parameter that describes something drawn in SolidWorks is put beside the value read from the CAD, with the place it was read. An unexplained difference fails the run. For this task that means:

- The detector reads CAD-02's merged snapshot `data/cad_snapshots/2026-12-01_asbuilt.json` and the CAD-01 pack `data/cad_exports/2026-11-30_v1`, and stops with exit 3 on a snapshot or export it has never seen.
- A value the merged snapshot gives is compared from the snapshot. A value it does not give is listed as such, with a reason that is true.
- The parts that hold the string (nut, sear) stay red on material. Nothing is explained away and nothing is copied into a preset.
- A new preset `asbuilt_2026_12_01` carries the corrected values. The numbers that rested on stale inputs (Winkler dowel bending, hand force) are rerun and reported with honest labels.

## Assumptions: mine vs the builder's

I derived these from the snapshot, the pack meshes and the simulation code before reading the report.

| Item | Mine, from the primary source | Builder | Difference |
|---|---|---|---|
| Slider y extents | pack meshes + Load transform: 4.3x0 3.2…7.5, 2x2 10.5…14.5 (both), −y mirrors exact | same | none |
| Carriage plates | pack: 8.1…10.0 and −10.0…−8.1, part thickness 1.9 | same | none |
| Nut / sear material | pack `mass_properties.json`: both 6061-T6 (SS) | same, rows red | none |
| Limb | pack mesh extent 25.0; snapshot sweep profile 25.0 × 5.0; card E 40 GPa (assumed) | same | none |
| Trigger blade front edge | from the R 26.0 arc and the pivot: 12.54…45.92 mm | 12.539…45.916 | none |
| Load primary string | snapshot sketch: 3.5236 + 2.2273 + 115.8625 + 43.1967 = 164.81 | same; twin side from `draw_force` (166.496) | none; the twin-side choice is stated |
| Rear stop x | snapshot `pin_paths.rear.x_from` = −183.5197, read from the PinPaths sketch line | still quoted from a document; the tool prints "No snapshot re-reads the PinPaths sketch" | **finding 1** |
| Midarm pair at the rear pin | snapshot: +y plate 0.5…3.0, −y plate −2.0…0.5, face to face, no gap | preset keeps two bands ±(0.5…3.0) with a 1 mm gap; row red; description says the 0.5 half gap is "confirmed" | **finding 2** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The rear stop is in the merged snapshot and the detector still compares it with a quoted value, and says no snapshot has it.** `carriage.rear_stop_x_B` is a `MATCH-DOC` row. Its source text ends "No snapshot re-reads the PinPaths sketch". CAD-02's merged snapshot reads that sketch: `pin_paths.rear.x_from` and `pin_paths.as_drawn.sketches["PinPaths-SliderBody_SlotMaster"].lines[0].p0_B`. So a CAD pass that moves the rear stop is not seen. `docs/core/drift.md` ("Rear stop … compared with the quoted −183.52 only") repeats it. This misses the acceptance lines "readers are written against the snapshot as merged", "the fields the snapshot gives become comparisons" and "each remaining value is named with the reason" (the reason given is false). | Snapshot: −183.5197 (CAD, `ISketch.GetLines2`). Twin: −183.52. I moved both snapshot entries 1 mm forward (−182.5197) in a scratch copy: **0 rows changed**, the row stays `MATCH-DOC` −183.52. The only CAD-read bound is the slot end at −184.97, 1.45 mm behind. | From the clone, PowerShell: `$env:PYTHONPATH='.'; & C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\run\AUD-M.scratch\mutate.py` (first case). The false sentence: `python -m tools.drift --preset asbuilt_2026_12_01` then search the output for `No snapshot re-reads`. |
| 2 | **The Winkler figure reported as as-built still rests on the mirrored midarm band, and the report says it has no stale input left.** Audit CORE-01.1 named two stale inputs behind 187.5 MPa: the slider extents and the mirrored midarm band. The acceptance line says the preset takes "the midarm bands from CAD-02's snapshot". The rerun covers the slider end only (which `slider_beam` does not use, as the builder shows correctly). With the CAD band the D2 result is different. The report's note to the slider_beam owner gives only the 0.2 mm clearance, and no request was filed. The preset description lists `midarm_gap_half_mm 0.5` under "confirmed by the CAD-02 snapshot", while CAD-02 says there is no gap (0.5 is the +y plate's inner face in a pair that sits 0.5 mm off centre). | Same loads, same solver, only the midarm load band changed (simulated, auditor scratch): twin pair ±(0.5…3.0) **187.47 MPa**, flank 28.91 MPa; CAD pair −2.0…3.0 **214.70 MPa** (+14.5 %), flank **31.37 MPa**; centred face-to-face pair −2.5…2.5 (CAD-02's reading of the intent) 216.16 MPa, flank 29.73 MPa. Limit 500 MPa, so no failure; the flank crosses the 30 MPa target with the CAD band. At dy/2 and dy/4: 215.09 / 215.28 MPa. | `$env:PYTHONPATH='.'; & C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\run\AUD-M.scratch\midarm_asym.py` |

What I expect in the rework, for the lane to decide how:

1. A reader for the PinPaths rear line in the merged snapshot. `carriage.rear_stop_x_B` becomes a snapshot row, the quoted −183.52 becomes a cross-check, the source string and `docs/core/drift.md` are corrected, and a mutation case is added.
2. The report gives the D2 bending and flank with the CAD midarm band beside the 187.47, labelled simulated. The preset description stops calling the half gap confirmed. A request goes to the slider_beam owner with these numbers, because the twin cannot hold an off-centre pair today.

## Checked and fine

- **Exit codes.** `python -m tools.drift --preset asbuilt_2026_12_01` exits 1, not 3. A new folder in a scratch copy of `data/cad_exports` gives exit 3 with the STALE message; `--allow-stale` gives 1. A loose file there also gives 3. A missing exports folder gives `unread` rows and exit 1, not a silent pass.
- **Row counts reproduce exactly.** frozen 88 match (8 MATCH-DOC) / 27 drift / 4 explained / 5 pending / 5 info; `asbuilt_2026_11_30` 104 (10) / 11 / 4 / 5 / 5; `asbuilt_2026_12_01` 106 (10) / 9 / 4 / 5 / 5. The 9 red rows are the ones the report lists.
- **Chain numbers reproduce** (`python -m px2_twin.cli run`, all simulated, grip radius assumed): hand force 114.04 N at R 216.77, 121.65 N at 203.21, 108.68 N at 227.46; Winkler 187.47 MPa on both presets. Hand force at half and quarter solver steps: 114.0417 / 114.0423 N.
- **The claim that `mid_bore_inner_y_mm` does not change the Winkler result** is right: `slider_beam/sim.py` line 27 takes `min(value, 3.5)`, the beam length comes from the ±14.5 bores and the springs act on the flanks only.
- **Preset.** `asbuilt_2026_12_01` differs from `asbuilt_2026_11_30` in two values only: `mid_bore_inner_y_mm` 4.5 → 3.2 and `grip_radius_mm` 227.46 → 216.77. Nut 7075-T6 and sear 4140 steel are kept. `git diff --stat` on `data/presets`, `data/cad_snapshots` and `data/cad_exports` shows one new file; frozen files untouched.
- **Nut and sear material** are `drift` on all three presets, with no explained or diagnosed entry. When I wrote "7075-T6 (SN)" on the nut in a scratch copy the nut row matched and the pack cross-check turned red, which is the right behaviour.
- **Nut pivot.** The explained entry quotes the coaxial bore, screw and plate holes at B(−185.9867, 16.0), the latch config pivot N(0,0) against the bore at N(0,−1), the different outline (R 6.750 about N(−1.249, −0.028) against R 5.4652, up to 0.61 mm) and names TRIG-14. "Same outline, wrong pivot" appears nowhere. `git diff` on `px2_twin/sims` is empty.
- **Midarm and handle rows** stay red; the quoted causes match the snapshot text word for word.
- **Strings.** Five `derived:string_primary_*` rows, red, on the sketch segments; the body volume and area figures are not used.
- **Pending list.** Five fields, each with a reason that matches the snapshot: nut stop angles ("not in the CAD: no stop feature"), finger pad (partial, blade front edge), contact edge radius, grip.
- **Gaming (F).** No tolerance loosened: limb width and thickness went from 0.01 to 0.001 mm. No comparison removed: the band-width check against the quoted 1.9 is now `derived:carriage_plate_t_quoted`, and the quoted limb and across-flats values are cross-check rows. The one test assertion that changed was widened only by the rows that are red on purpose.
- **My own mutation cases** on a scratch copy of the snapshot turned the right row red: −y slider end, hook channel moved 0.1 mm, blade shortened, limb thickness, cable loop centre.
- **Tests.** `python -m pytest -q` from the clone: exit 0, no failure, one third-party deprecation warning.

## Out of scope (does not change the verdict)

- `slider_beam` flank pressure still moves as the step shrinks: 28.91 → 29.12 → 29.23 MPa at dy, dy/2, dy/4 (+1.1 %); dowel bending 187.47 → 187.81 → 187.98 MPa. Same direction both times. For the slider_beam owner.
- The pack shows the −y limbs at y −84.1922…−33.9016 against +33.8016…84.0922 on +y: 0.1 mm off the mirror. No drift row looks at it.
- The stale gate goes by folder and file name. A file added inside the known pack is not noticed.
- The merged snapshot's own `linkage`, `slots` and `full_draw_pose` blocks are not read; the older 2026-11-30 files stay the source for those values. Changing crank R in the CAD-02 block alone changed no row. The builder declares the full-draw pose as not read.
- The secondary cable length is not compared with its sketch (declared by the builder).
- Hand force is 108.7 to 121.7 N against the 100 N default of the North Star; the twin's limit is still 150 N. For CORE-02.
- Slider across flats is read on the 4.3x0 slider only. The 2x2 and 2x1 sliders are flanged, so their mesh box gives 6.0, not the across flats. The front-pin sliders are covered indirectly by `derived:front_curve_outer_wall_R`.
- The report gives a scratch path as `C:\PX2workun\CORE.scratch` (a lost `\r`).

## Not checked, and why

- SolidWorks was not opened. This is a CORE task; the snapshot is taken as merged and was audited in CAD-02.1 to CAD-02.3.
- The raw CAD-02 reads in `data/cad_exports/2026-12-01_CAD-02_raw` were not re-derived into the snapshot.
- The quoted document values (handoff, change log, translation sheet) were not re-read in OneDrive; those readers are unchanged since CORE-01.
- The twin side of the string rows (`draw_force._primary_wrap`) was not re-derived; I only checked that it lands on the handoff read (166.496 against 166.495).
- Groove floor z, slider flat and slider bore: I did not search the snapshot's latch polygons for a CAD value that could replace these three quoted rows.
- The builder's 27 new mutation cases were read, not each one sabotage-tested. My own cases stand in for that.
- The chain was not rerun on `frozen_2026_11_29`.
