# CORE-09 Drift detector on CAD-02's as-built snapshot

Branch `task/CORE-09`, 7 commits plus two merges of `origin/main`, 2026-12-01, PC WINDER. Second submission: rework after audit CORE-09.1 (two findings, both answered in the next section; everything else is as audited).

## Answer to audit CORE-09.1

| # | Finding | What changed | Evidence |
|---|---|---|---|
| 1 | The rear stop is in the merged snapshot; the detector compared it with a quoted value and said no snapshot has it | New reader `_read_asb_pin_paths`. `carriage.rear_stop_x_B` is a snapshot row: twin −183.52 against CAD **−183.5197**, the rear end of the rear-pin line of sketch `PinPaths-SliderBody_SlotMaster` (`pin_paths.as_drawn`, CAD-02's `ISketch.GetLines2` read). The line is found as the one line parallel to x that holds the rear pin of the saved pose. The quoted −183.52 is now `cad_crosscheck:doc:rear_stop_x`. Three more cross-checks: `asb:rear_stop_x_slot` (against `pin_paths.rear.x_from`, which CAD-02 derived from the slot end cap), `asb:rear_stop_x_local` (second sketch `PinPathsLocal`), `asb:rear_path_z` (line z 6.0 against the envelope's rear slot centre line). The sentence "No snapshot re-reads the PinPaths sketch" is gone from the tool and `docs/core/drift.md` is corrected. MATCH-DOC rows: 10 → 9 | The auditor's case (both snapshot entries moved 1 mm forward): the row turns red with CAD −182.5197, and so does the quoted cross-check. Five mutation cases on `_read_asb_pin_paths` (moved in all three places; master sketch only → the two snapshot cross-checks red; line removed → `unread`), plus the blame case (exactly `carriage.rear_stop_x_B` and `cad_crosscheck:doc:rear_stop_x` red). `python -m pytest -q tests/test_drift.py -k "rear_stop or pin_paths or blamed"` |
| 2 | The Winkler figure reported as as-built rests on the mirrored midarm band; the description called the half gap confirmed; no request was filed | The D2 figures with the CAD band are in the chain table below, beside the 187.47, labelled simulated. The preset description now lists `midarm_gap_half_mm 0.5` under "Kept from before", as NOT confirmed by the CAD, with the reason and the numbers (a test asserts it). Request **TRIG-1796098757** to the slider_beam owner (TRIG-17) carries the numbers. The first report's sentence that the Winkler value had no stale input left was wrong: the midarm band is one, and it is still in the 187.47 | `python C:\PX2work\run\CORE.scratch\rework\midarm_band.py` from the clone with `PYTHONPATH=.` (script text at the end of this report); `test_new_asbuilt_preset_changes_only_what_cad02_gives` |

Test assertions changed by finding 1 (logged in `ops/decisions/CORE.md`, none dropped): the row's kind is asserted `snapshot` (was `document`); the CLI tag asserted for it is `MATCH` (was `MATCH-DOC`); the old mutation case that edits the envelope's quoted rear stop to −182.0 now asserts `cad_crosscheck:doc:rear_stop_x` and `derived:alpha_rear_stop` red (was the field row). `derived:alpha_rear_stop` keeps the quoted x on purpose: the envelope export computed its α with that x, and the field row now covers a moved stop.

## Result

`python -m tools.drift` now reads CAD-02's `data/cad_snapshots/2026-12-01_asbuilt.json` (as merged) and the CAD-01 pack `data/cad_exports/2026-11-30_v1` (transforms + meshes + mass properties). Both are classified, so main no longer exits 3. The stale gate also watches `data/cad_exports/`: an unclassified pack gives exit 3 (`KNOWN_EXPORTS`). New preset `asbuilt_2026_12_01`. `asbuilt_2026_11_30` and the frozen presets are unchanged.

| preset | match | of which MATCH-DOC | drift | unread | explained | pending | info | exit |
|---|---|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 92 | 7 | 27 | 0 | 4 | 5 | 5 | 1 |
| `asbuilt_2026_11_30` | 108 | 9 | 11 | 0 | 4 | 5 | 5 | 1 |
| **`asbuilt_2026_12_01`** | 110 | 9 | 9 | 0 | 4 | 5 | 5 | 1 |

133 rows per preset (was 97 before this task, 129 at the first submission): 55 field rows (45 compared, was 41; 5 pending, was 9; 5 info), 31 derived (was 21), 43 cross-checks (was 17), 4 snapshot-layer rows. The command is `python -m tools.drift --preset frozen_2026_11_29 --preset asbuilt_2026_11_30 --preset asbuilt_2026_12_01 --quiet`. Output: `C:\PX2work\run\CORE.scratch\rework\drift_rework.txt` / `.json`.

The 9 red rows on `asbuilt_2026_12_01`, all left red on purpose:

| row | twin | CAD | why it stays red |
|---|---|---|---|
| `latch.nut_material_name` | 7075-T6 | 6061-T6 (SS) | holds the string; material set by TRIG-09/10 and assigned by CAD-05. Not explained, not copied into a preset |
| `latch.sear_material_name` | 4140 steel | 6061-T6 (SS) | same |
| `derived:string_primary_half` | 166.496 | 164.810 | twin's zero is the 2026-11-29 string; red until STR-11 has run the CAD string |
| `derived:string_primary_parts` (straight, kink arc, span, cam wrap) | 5.352, 2.251, 115.188, 43.705 | 3.5236, 2.2273, 115.8625, 43.1967 | same |
| `derived:string_primary_kink_centre` | (−182.143, 5.352) | (−182.1434, 3.5236) | same |
| `derived:string_primary_z` | 25.51 | 25.3888 | same (CAD-02: the Load cam z is 0.12 off, a clamp that floats) |
| `derived:string_primary_cam_point` | (−67.343, 14.918) | (−66.837, 14.958) | same; 0.51 mm in x |
| `derived:midarm_neg_band_y` | (−3, −0.5) | (−2, 0.5) | cause named by CAD-02 and quoted in the row: mate Distance1 = 0.55, nothing ties the pair to y 0 |
| `derived:secondary_post_neg_B` | (−188.187, −27.677) | (−188.187, −27.7769) | cause named by CAD-02 and quoted: HandleMiddle 21.1 mm with the one-sided mate Coincident5 (A. Handles 0.05 toward −y) |

`asbuilt_2026_11_30` has these 9 and also `plates_sliders.mid_bore_inner_y_mm` 4.5 vs 3.2 and `derived:slider_ends_neg_y` (same on −y).

**Chain rerun** (`python -m px2_twin.cli run --preset <p> [--set lever.grip_radius_mm=<R>]`; outputs `C:\PX2work\run\CORE.scratch\chain\`). All values `simulated`; the grip radius is `assumed`.

| output | asbuilt_2026_11_30 | asbuilt_2026_12_01 |
|---|---|---|
| Winkler dowel bending (slider_beam), twin midarm bands ±(0.5…3.0) | 187.47 MPa (mid_bore_inner_y 4.5) | 187.47 MPa (3.2), limit 500 |
| Winkler flank pressure, twin midarm bands | 28.91 MPa | 28.91 MPa, target 30 |
| **D2 dowel bending with the CAD midarm bands** −2.0…0.5 and 0.5…3.0 (scratch run, not a preset) | | **214.70 MPa** (+14.5 %), limit 500 |
| **D2 flank pressure with the CAD midarm bands** | | **31.37 MPa** on the +y 2x1 flank: above the 30 MPa target |
| D2 with a centred face-to-face pair −2.5…2.5 (the intent as CAD-02 reads it) | | 216.16 MPa, flank 29.73 MPa |
| max lever hand force | 108.7 N (R 227.46) | **114.0 N** (R 216.77) |
| hand force at R 203.21 / 227.46 (ArmSpacer ends) | | **121.7 N / 108.7 N** |

The default is about 100 N and the twin's fail limit is 150 N. All three grip radii are above the default: +8.7 % at the far end of the ArmSpacer, +14.0 % at its centroid and +21.7 % at its near end. The 187.47 MPa of the chain is the same on both presets to all printed digits because `slider_beam` uses `mid_bore_inner_y_mm` only for the inner end of the +y 2x1 bore band (`min(3.2, 3.5)`); the beam's length comes from the outermost bores (±14.5, confirmed by CAD-02 and the pack) and the foundation acts only on the flanks (3.5…7.5). **The 187.47 is not an as-built figure.** Audit CORE-01.1 named two stale inputs: the slider extents, which the model does not depend on, and the mirrored midarm band, which it does. The twin loads the rear pin over two plates mirrored about y 0 with a 1 mm gap; the CAD pair is face to face, 0.5 mm off centre (+y plate 0.5…3.0, −y plate −2.0…0.5). `DesignSpec` holds `t_midarm_mm` and `midarm_gap_half_mm` only, so no preset can carry the CAD band. The CAD-band rows of the table come from the same solver (`_solve_beam_on_springs`) with the same loads (draw 145.6 mm, N2 −176.05 N, fm −381.34 N, fp 557.39 N), only the two midarm load bands changed; all simulated. They reproduce the auditor's numbers. Solver step, bending / worst flank in MPa at dy 0.025, dy/2, dy/4: twin pair 187.47 / 187.81 / 187.98 and 28.91 / 29.12 / 29.23; CAD pair 214.70 / 215.09 / 215.28 and 31.37 / 31.47 / 31.52; centred pair 216.16 / 216.52 / 216.69 and 29.73 / 29.83 / 29.88. All drift the same way (about +0.3 % in bending and +0.5 to 1.1 % in flank over two halvings): the CAD-band flank is above the 30 MPa target at every step and the bending stays far below 500 MPa, but the values have not converged to the digits printed. That belongs to the slider_beam owner and is in the request. The midarm overlap check has 0.2 mm of y clearance on +y (midarm face 3.0, slider end 3.2), against 0.5 mm before.

**Noticed and fixed in this task.** (1) The draw-force span is 115.188 against the handoff sketch's 115.175, because the twin finds its own tangent. The rows use the twin's computed geometry, not the handoff numbers. (2) The −y sliders were not compared: new row `derived:slider_ends_neg_y` and cross-check `mirror:slider_y`. (3) The CAD-01 pack gives the −y carriage plate band, which CORE-01 could not compare (`PlateSliderV3_M-2` transform). It is now a cross-check: −10.0…−8.1, mirror equal. (4) Files rewritten with CRLF by a Windows text-mode write were put back to LF in commit 2 (`.gitattributes` is `-text`). The diff against main is clean.

## Acceptance

| # | Line (short) | Verdict | Evidence |
|---|---|---|---|
| 1 | `python -m tools.drift` on the as-built preset reads `data/cad_snapshots/<date>_asbuilt.json` | PASS | `python -m tools.drift --preset asbuilt_2026_12_01`: 40 rows name `2026-12-01_asbuilt.json` in their source and 10 name the pack; `test_cad02_snapshot_and_cad01_pack_are_classified_and_read` (exit 1, not 3) |
| 2 | values the twin needs and no snapshot gives (CAD-1796070246 item 3): empty, or each named with its reason | PASS | 9 pending → 5, each with a reason. Nut stop angles ×2: "not in the CAD: no stop feature". Trigger finger: "partial", blade 12.54…45.92. Contact edge radius: CAD-02 gives the contact point (5.4653 from the pivot), not which edge breaks carry it. Grip: no grip feature, CAD-02's 216.77 shown. `test_pending_fields_carry_cad02_reasons` pins the set |
| 3 | midarm pair and handle offset rows stay non-zero; an explanation entry quotes CAD-02's source | PASS | both `drift`; the `DIAGNOSED` entries quote `midarm_and_handles_offsets` (Distance1 0.55 / HandleMiddle 21.1, Coincident5) in the row note, and the row stays red. `test_explained_and_diagnosed_entries_quote_cad02` (also: if the CAD side moves, the quote is no longer attached) |
| 4 | frozen presets untouched; no drift comparison removed | PASS | `test_frozen_files_untouched` (SHA-256); `git diff origin/main --stat -- data/presets` shows one new file. Moved rather than removed: `plate_y_band` was band width vs quoted 1.9 and is now the band vs the CAD-02 faces. The old comparison is `derived:carriage_plate_t_quoted`. The quoted limb width, thickness, E and across flats are now `cad_crosscheck:doc:*` rows |
| 5 | audit CORE-01.1: the preset takes out_bore_outer_y, mid_bore_inner_y and the midarm bands from CAD-02; Winkler rerun with both values; description lists every value kept | **PARTLY: FAIL on "the midarm bands from CAD-02"** | `asbuilt_2026_12_01`: out 14.5 and mid 3.2 are from CAD-02 and the pack. The midarm bands are not: the preset keeps ±(0.5…3.0), the CAD has −2.0…0.5 and 0.5…3.0, and the schema has no field for an off-centre pair (`derived:midarm_neg_band_y` red). Alternatives below. Winkler rerun: 187.47 / 187.47 MPa with the twin bands, **214.70 MPa and flank 31.37 MPa with the CAD bands** (simulated, table above). Description lists every value kept and says the half gap is not confirmed: `test_new_asbuilt_preset_changes_only_what_cad02_gives` |
| 6 | CORE-1796084558: snapshot classified with readers; comparisons with source key and a mutation case for y_extents, string_seat, lever_grip, materials, limb, strings, nut_pivot; stop angles pending 'not in the CAD: no stop feature'; finger pad pending as partial | PASS | 10 new readers `_read_asb_*` (the tenth, `_read_asb_pin_paths`, in the rework: the rear stop), 27 new mutation cases (`CASES`). Each drift case asserts that the row's source names the file it read. `test_every_reader_has_a_mutation_case` |
| 7 | CORE-1796084709: pack read (nut/sear material, 4.3x0 y 3.2…7.5, 2x2 y 10.5…14.5, PlateSliderV3-4 8.1…10.0, M-2 −10.0…−8.1, across flats 4.1, limb width 25.0, limb card); cross-checks where both give a value; reason strings corrected; stale gate on cad_exports | PASS | `_read_pack_y`, `_read_pack_sections`, `_read_pack_materials` (5 cases). Pack values: 3.2…7.5, 10.5…14.5 (both 2x2), 8.1…10.0, −10.0…−8.1, across flats 4.1 (mesh, 4.3x0), limb width 25.0 (mesh), GFRP and 1.9 g/cm³ (the pack carries no E). 8 `pack:` cross-checks, all match. `test_no_reason_string_says_no_source_gives_a_value_cad02_gives`. `test_stale_gate_watches_the_exports_folder` (new dir → 3; `--allow-stale` → 1). `docs/core/drift.md` corrected |
| 8 | nut and sear material shown as drift rows, not explained, not copied into a preset | PASS | `test_cad_materials_are_red_not_explained` (all 3 presets; no `EXPLAINED`/`DIAGNOSED` entry); preset keeps 7075-T6 / 4140 steel (`test_new_asbuilt_preset_changes_only_what_cad02_gives`) |
| 9 | nut pivot: the explained entry quotes CAD-02's finding and names TRIG-14; no latch geometry changed | PASS | `latch.nut_pivot_B` note: coaxial at B(−185.9867, 16.0), latch config about N(0,0) where the bore is N(0,−1), Resolves in: TRIG-14. `cad_crosscheck:asb:nut_pivot` matches. No latch field changed (`git diff origin/main -- px2_twin/sims` is empty) |
| 10 | corrected values in a new dated preset `asbuilt_2026_12_01`; grip 216.77 assumed; hand force at 216.77, 203.21, 227.46 against 100 N | PASS | preset added; 114.0 / 121.7 / 108.7 N (table above) |
| 11 | no tolerance loosened, no comparison removed; full suite green | PASS | see the last line of "What I did not do or check" |
| 12 | SUP 02:00 (1) strings on the sketch in the handoff convention, drift until STR-11 | PASS | 5 `derived:string_primary_*` rows: 164.81 vs 166.50, kink centre y 3.5236 vs 5.352, span 115.8625 vs 115.188 (twin computed; the handoff read is 115.175), cam spline 43.1967 vs 43.705 (handoff 43.717), z 25.3888 vs 25.51. Body figures not used (test asserts it). `test_strings_are_compared_on_the_sketch_not_the_body_figures` |
| 12 | (2) trigger finger: blade, not the upper lobe | PASS | pending "partial", CAD value shown = blade front edge 12.539…45.916; bound row `derived:trigger_finger_on_blade` (38.0 inside); 17.86 / 23.61 appear nowhere |
| 12 | (3) nut outline: R 6.750 about N(−1.249, −0.028) vs R 5.4652 about the bore, up to 0.61 mm; no "same outline, wrong pivot" | PASS | in the explained note; the test asserts the phrase is absent |
| 12 | (4) limb width and thickness from the sweep profile; the row says CAD 25 mm strip vs target 20 mm ripped | PASS | `limb_width` source `D2@Sketch3@25mm Limb = 20.0 + 2 x D1@Sketch3 = 2.5`; explained note says "ripped" |
| 12 | (5) cable post centres become comparisons | PASS | `cad_crosscheck:asb:post_pos`, `asb:post_neg` (CAD-02 cylinder axis vs envelope bbox), `asb:post_loop_on_knob` (cable loop centre on the CableKnob-1 axis); all match |

## Assumptions

- `lever.grip_radius_mm` 216.77 in `asbuilt_2026_12_01`: `assumed`. The ArmSpacer-1 centroid is CAD geometry, but CAD-02 says the hand acting there is an assumption. The field stays `pending`.
- Material comparison drops the SolidWorks database suffix (`" (SS)"`, `" (SN)"`). With that rule, the CAD's "7075-T6 (SN)" would match the twin's "7075-T6". "4140 steel" has no SolidWorks spelling in the CAD yet, so whoever assigns it in CAD-05 must check that the names agree. Logged in `ops/decisions/CORE.md`.
- Slider across flats from the CAD-01 mesh: the smaller in-plane part-frame extent of the 4.3x0 slider. Flat faces are exact in a tessellation. The flat length is not read from the mesh, because its round ends are tessellated (7.0904 against 7.1).
- Limb width from the mesh: the part-frame extent along the axis mapped onto B z.
- String rows, twin side: `draw_force._primary_wrap` at the Load pose of CadSnapshot `2026-11-29_baseline`, cam polyline step 0.025 (`simulated`). The cam-point row has a tolerance of 0.05 mm because the tangent point is found on that polyline. The other string rows use 0.01 mm.
- `DIAGNOSED` (new): a cause the CAD lane named, quoted on a drift row whose status does not change. It pins both values, like `EXPLAINED`.
- Tolerances: unchanged (positions 0.01, sizes 0.001, angles 0.01°). The new size rows (limb width, thickness, across flats) use 0.001 mm. The old quoted limb rows used 0.01, so these are tighter.
- Unchanged from CORE-01: E 35 GPa `assumed`, 20 mm limbs, primary +20 mm (Gabriel's decisions), nut pivot z 17.0 (sim).

## Alternatives considered

**Grip radius.** (a) Make the field `Cad` against CAD-02's 216.77. That would present an assumed grip point as a CAD value: CAD-02 itself labels it an assumption, and audit CORE-01.1 finding 4 rejected that presentation. (b) **Kept:** the field stays `pending`, CAD-02's value is shown beside it, and the ArmSpacer range is a compared bound. Under (b), a CAD pass that moves the ArmSpacer still turns a row red (mutation case `m_asb_armspacer_moved`).

**Midarm band in the as-built preset (acceptance line 5, audit CORE-09.1 finding 2).** The CAD pair cannot be written with `t_midarm_mm` and `midarm_gap_half_mm`.

| Option | D2 bending / flank (simulated) | What it costs |
|---|---|---|
| (a) keep ±(0.5…3.0), say plainly that it is not the CAD, row red, request to the owner. **Kept** | 187.47 / 28.91 MPa (not as-built) | the chain figure stays optimistic by 14.5 % until TRIG-17 |
| (b) preset with `midarm_gap_half_mm` 0.0 and `t_midarm_mm` 2.5: centred face-to-face pair −2.5…2.5 | 216.16 / 29.73 MPa | bending within 0.7 % of the CAD band, but the +y band becomes 0…2.5 against the CAD's 0.5…3.0: a second value that matches neither side, the +y flank peak (31.37) is hidden, and the overlap check gets 0.5 mm more clearance than the CAD has |
| (c) add an offset field to `DesignSpec` and use it in `slider_beam` | 214.70 / 31.37 MPa | the right fix; `slider_beam` is TRIG's from this tick (TRIG-17) and SUP's note adds nothing else to this task. Asked in request TRIG-1796098757; the schema field is CORE's to add when TRIG says which form it wants |

(a) is kept because (b) trades a known, red, documented difference for a quieter wrong one, and (c) is not this task's to make.

**Midarm / handle offsets.** (a) `EXPLAINED` entries: they would turn the rows green, but CAD-02 calls both a modelling error or choice, not intent. (b) **Kept:** `DIAGNOSED`, which quotes the source and leaves the rows red. That is what the acceptance line asks ("still return non-zero … an explanation entry quotes that source").

**String twin side.** (a) The handoff sketch numbers (166.495, 115.175, 43.717). (b) **Kept:** the twin's own geometry from `draw_force`. It is the value every draw-force number rests on, and it differs from (a) by 0.013 in span and 0.012 in wrap.

## What I did not do or check

- The secondary (cable) string length is not compared with the CAD sketch (Sketch3 loop 32.04 + 2 × 11.82, 3DSketch1 102.40, cam-plane Sketch2). The twin's `delta_Ls` is still compared with the quoted 165.02 zero only (`MATCH-DOC`). SUP's list names the primary string only.
- CAD-02's `full_draw_pose` (kinematic placement, not a SolidWorks solve) is not read. Its rear pin x −180.7944 would back the quoted −180.8 in `derived:alpha_full_draw`.
- `latch_polygons` (NutV2, Sear, triggers) are not compared with the simulator polygons. That is TRIG-14's work; the nut outline difference is quoted in the explained entry.
- `nut_sear_contact` (contact point 5.4653 from the nut pivot, gap 0.0949) is not compared. The twin has no field for that radius; its field is the edge radius.
- `cam_and_string_z` Preload values (string z 24.0…27.0, centre 25.5) are not compared. The string z row uses Load (25.3888), as CAD-02's sketch read does.
- The pack's Preload transforms and the meshes of other parts are not read.
- I did not rerun the chain on `frozen_2026_11_29` (no input of it changed).
- The merged snapshot's own `linkage`, `slots` and `full_draw_pose` blocks are still not read (audit CORE-09.1, out of scope): the 2026-11-30 files stay the source for R, L, the slots and α. From `pin_paths` only the rear line is read; the front line and the stow arc are compared from the envelope and CAD-00 as before.
- Groove floor z, slider flat and slider bore are still quoted values (`MATCH-DOC`); I did not search the snapshot's latch polygons for them. CORE-13 (CAD-09's second read) is the task for the remaining quoted rows.
- The −y limbs sit 0.1 mm off the mirror in the pack (audit CORE-09.1, out of scope); no row looks at it. The stale gate still goes by folder and file name only.
- The D2 figures with the CAD band are a scratch run of the solver function, not a chain result: no preset or check carries them.
- Test runs: `python -m pytest -q tests/test_drift.py` → 127 passed (121 at the first submission, 84 before the task). Full suite: see the line below.

Full suite, `python -m pytest -q`, on commit `40d746a` (the rework's code commit, on top of the merge of `origin/main` c1e36dc): 248 tests, 0 failed, exit 0, one third-party StarletteDeprecationWarning. Output in `C:\PX2work\run\CORE.scratch\rework\pytest_full.txt`; the count is read from the progress lines (3 x 72 + 32), because the project's `-q -q` prints no total. The commit after `40d746a` changes only this report. `origin/main` has moved since by ops files only (state, decisions, requests, health).

## For the next lane

- **STR (STR-11):** the CAD Load primary string is 164.81 per half (kink centre y 3.5236, the corner one string radius outboard of the nut face y 3.4). draw_force's zero is 166.496. The five `derived:string_primary_*` rows turn green only when the twin and the CAD carry the same string.
- **TRIG / CAD-05:** nut and sear material rows are red until the CAD assigns the material the trigger spec names. The comparison is on the alloy name without the database suffix.
- **CAD:** a new export folder in `data/cad_exports/` needs an entry in `KNOWN_EXPORTS`, or drift exits 3. The readers expect the CAD-02 keys as merged: `y_extents`, `string_seat.seat_channel_C`, `lever_grip`, `materials.assigned`, `limb`, `strings.Load.primary.path_per_half` / `sketch.Sketch2` / `length_mm`, `strings.anchors.secondary`, `nut_pivot.value_B`, `trigger_finger.front_edge`. Renaming one gives `unread` rows with the reason.
- **CORE-02:** hand force 114.0 N at the ArmSpacer centroid (108.7 to 121.7 N over the ArmSpacer) against the 100 N default.
- **TRIG (TRIG-17, slider_beam), request TRIG-1796098757:** the rear-pin load bands are the twin's mirrored pair, not the CAD's. With the CAD bands D2 bending is 214.70 MPa and the +y 2x1 flank 31.37 MPa (simulated), against 187.47 / 28.91. Do not quote 187.5 MPa as as-built. If you want the pair offset as a `DesignSpec` field, ask CORE for it. `mid_bore_inner_y_mm` has no effect on the Winkler result (it only sets the +y 2x1 bore band); the CAD's 3.2 leaves 0.2 mm of y clearance to the +y midarm face 3.0. The result still moves with the solver step (numbers under the chain table).
- **CAD:** the rear stop is now read from `pin_paths.as_drawn.sketches["PinPaths-SliderBody_SlotMaster"].lines` (`p0_B` / `p1_B`), with `pin_paths.rear.x_from` and the `PinPathsLocal` sketch as cross-checks. Keep those keys in the next snapshot.
- `python -m tools.drift --preset asbuilt_2026_12_01` is the as-built check from now on.

## Script behind the CAD-band rows (`C:\PX2work\run\CORE.scratch\rework\midarm_band.py`, scratch, not committed)

```python
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.slider_beam import sim as sb
from px2_twin.sims.carriage_statics.schema import CarriageStaticsOutput

design, cad = load_preset("asbuilt_2026_12_01"), load_snapshot()
res = TwinEngine().run(design, cad, targets=["slider_beam"])
cs = CarriageStaticsOutput(**res.sims["carriage_statics"])
wp = max(cs.points, key=lambda p: max(abs(p.N1_N), abs(p.N2_N)))
fm = -wp.C_N * wp.u_coupler[1]
fp = -wp.N2_N - fm
d2 = sb._build_y_stations(design, cad)[0]["D2"]
dy0 = float(design.solver.beam_dy_mm)
for name, (bm, bp) in {"twin": ((-3.0, -0.5), (0.5, 3.0)), "CAD": ((-2.0, 0.5), (0.5, 3.0)), "centred": ((-2.5, 0.0), (0.0, 2.5))}.items():
    for dy in (dy0, dy0 / 2, dy0 / 4):
        r = sb._solve_beam_on_springs("D2", wp.N2_N, d2, [(*bm, fm / 2), (*bp, fm / 2), (*d2["plate_M"], fp / 2), (*d2["plate"], fp / 2)], design, dy=dy)
        print(name, dy, round(r.sigma_bend_MPa, 3), round(max(f.p_peak_MPa for f in r.flanks), 3))
```

Each plate carries fm / 2 over its own band, as `slider_beam` does today. With the pair as one band carrying fm the CAD case gives 214.38 MPa and 31.37 MPa.
