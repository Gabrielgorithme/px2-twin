# Drift detector (CORE-01)

Compares the CAD as built with a twin preset, field by field, and exits non-zero on any difference nobody has explained.

```
python -m tools.drift                                  # preset frozen_2026_11_29 (the twin's default)
python -m tools.drift --preset asbuilt_2026_11_30 --quiet
python -m tools.drift --all-presets --json audit_out/drift.json
python -m px2_twin.cli drift --preset asbuilt_2026_11_30   # same, through the twin CLI (run from the repo root)
```

| Exit | Meaning |
|---|---|
| 0 | no unexplained drift |
| 1 | unexplained drift, or a CAD value the tool is built to read could not be read (`unread`); with `--strict`: also any CAD value still `pending` |
| 2 | usage error (unknown preset, missing or unparsable snapshot file), or `data/cad_snapshots/classification.json` missing or malformed (also with `--allow-stale`) |
| 3 | a file in `data/cad_snapshots/` is not listed under `snapshots` in `data/cad_snapshots/classification.json` (`KNOWN_SNAPSHOTS`), or an entry of `data/cad_exports/` is not listed under its `exports` (`KNOWN_EXPORTS`): a CAD pass drift has not seen; classify the entry, or pass `--allow-stale` |

A match printed as `MATCH-DOC` has a value quoted from a document on its CAD side, not a snapshot read. It cannot turn red after a CAD pass until a snapshot exports that value. The count is printed under each preset and listed in the JSON (`match_on_document_only`).

## How it works (`px2_twin/core/drift.py`)

1. **CAD readings** (`read_cad`). Every value carries its source.
   - `snapshot`: read by code from `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json` (geometry), `2026-11-30_latch_parts_side_faces_B.json` (nut faces) and `2026-11-30_CAD-00_positions.json` (CAD-00: saved Load pose, mechanism stowed; pin positions and the component list with file, configuration, suppression flag and transform).
   - `document`: quoted from `CAD_CHANGES_2026-11-29.md` (the 2026-11-30 06:44 copy in `Handoff_2026-11-29`, which has sections 7–10 that the `Claude outputs` copy lacks), `HANDOFF.md` or `TRANSLATION_SHEET.md`, with the section. Used only where no snapshot carries the value. The rear stop x −183.52 that the envelope file contains is in this class: the export was given that number as an input and wrote it back. Since the CORE-09 rework it is only a cross-check; the rear stop itself is read from the PinPaths sketch in the CAD-02 snapshot.
   - **A feature is found by where it is, never by the size the twin expects.** One reader function per feature group, each declaring the keys it must produce:

     | Reading | How the feature is located | What is reported |
     |---|---|---|
     | rear slot z, width, rear end | the opening of `SliderBody_MidPlateV2-1` that contains the rear pin of the saved pose | centre line and spacing of its two longest straight edges (the round ends must agree with them); centre of the rear round end |
     | front slot z and width | the opening that contains the CAD-00 front pin | same |
     | stow curve centre, inner and outer wall, Rc | in the front slot, the one centre that carries two arcs of different radius | centre; Rc = inner wall + half the slot width |
     | slots of the other three plates | the same two openings in `SliderBody_OutPlateV2-1` and the two mirror plates | one tuple per plate (rear z, rear width, rear end x, front end x, front z, front width, curve centre x and z, inner wall R, outer wall R) |
     | carriage dx | CAD-00 front and rear pin | √(pin spacing² − (front slot z − rear slot z)²) |
     | stow arc angle, Rc from the pin | CAD-00 front pin about the CAD curve centre | angle from +z; distance |
     | closer rod: present, position | the `3x7.5 Dowel` components of `A. Slider-1` in CAD-00 | present = both unsuppressed (one of two is `unread`); position = their axis in the carriage frame C (origin rear pin, front pin at C(dx, zF − zR)), converted with `core/frames.py` |
     | limbs per cam | unsuppressed `25mm Limb` components of `A. Riser-1` | count on the +y side and on the −y side |
     | carriage pin Ø (rear, front) | the dowel component of `A. Slider-1` on each pin axis in CAD-00 | the pin instances have no geometry in any snapshot; the shank Ø is read on the envelope's instance of the same part file and configuration (`A. Arm-1/3x33 Dowel-1`). Another file or configuration: `unread` |
     | carriage plate y | `PlateSliderV3` component of `A. Slider-1` | y of its origin plane |
     | midarm attach offset, bore Ø, bands | the hole of each midarm plate nearest the rear pin | its centre minus the pin; 2 r; the y levels of the faces that carry it |
     | crank pin Ø, crank-pin bore Ø | shank end face of `3x27 Dowel-1`; the `PlateArm-1` hole nearest the crank pin | 2 r |
     | nut thickness, bolt groove | outermost `NutV2-1` side faces; the two faces between them | y distance |
     | lever reach, tip x, top z | `PlateArm-1` outer loops in the stow pose (and `PlateArm_ M-1` for the mirror check) | extreme points |
     | crank margin at stow | CAD R + L − distance from the saved rear pin to the lever pivot bore | mm |
     | R, L, pivots, α | the SolidWorks dimensions and landmark bores recorded in the envelope | as recorded |
     | rear stop x | in the CAD-02 snapshot's `pin_paths.as_drawn` sketch `PinPaths-SliderBody_SlotMaster`, the one line parallel to x that holds the rear pin of the saved pose | x of its rear end (−183.5197); z of the line |

   - A reader that cannot find its feature (part gone, slot not straight, walls and round ends disagreeing, a third face in the nut groove, one closer-rod stub of two, the CAD-00 file missing) does not raise. Its keys go to `Readings.failed` with the reason, and every row that needs them gets status **`unread`**, which fails the run like a drift. `pending` is reserved for values the CAD does not contain (no stop feature, no finger pad, no grip feature) or that no read gives (the contact edge radius).
2. **Field map** (`FIELD_MAP`). Every leaf of `DesignSpec` is listed once, either as `Cad` (compared) or `NotCad` with a category and a reason: `assumed`, `material`, `model`, `rule`, `solver`, or `pending` (a CAD counterpart is meant, but the CAD has no feature for it or no read gives it; the reason names which). `tests/test_drift.py` fails if a new DesignSpec field is not classified.
3. **Tolerances.** Positions 0.01 mm (the twin holds B positions to 2 decimals; the world-to-B residual is 0.0033 mm). Sizes 0.001 mm: radii, widths, thicknesses and diameters do not depend on the frame and the snapshots give them to 1e-6; the stow-curve wall clearance is 0.05 mm in all, so a size row has to see a few micrometres. Angles 0.01°. A quoted value carries its printed rounding.
4. **Derived rows.** Consequences of the twin's numbers compared with the CAD:
   - crank angle α at stow, catch, full draw and rear stop; crank margin at stow; crank pin position at stow;
   - mirror models: the −y midarm band, the −y cable post, the −y limb count;
   - the front slot width; the stow curve's outer wall as `stow_kinematics` computes it (√(Rc² + (flat/2)²) + across-flats/2 + clearance) and its centre z (zF − Rc);
   - dowels: the twin's one diameter against the front carriage pin, the crank pin and the PlateArm bore that holds the crank pin;
   - the carriage plate: band inside the liner gap, and its upper edge against the plate's origin plane y;
   - four bounds (a bound is green when respected and does not give a CAD value for the field): `grip_radius_within_lever_reach`, `rear_stop_within_rear_slot` (the twin's rear stop must be in front of the rear round end of the CAD slot, margin 1.45 mm), `rear_pin_fits_midarm_bore` (Ø3.0 in Ø3.1), `nock_tang_fits_groove` (tang ≤ CAD groove 3.0).
5. **CAD cross-checks** (`cad_crosscheck:` rows). CAD against CAD; the `twin` column holds the first source. A disagreement is a drift: one of the two is wrong, or the CAD changed between them, or the twin's single value cannot describe both.
   - two sources of one value: R, L, α at stow, rear pin at stow, lever pivot (envelope against CAD-00); Rc from the slot walls against the CAD-00 front pin; arc angle, carriage dx, closer rod and crank margin against the documents;
   - the four slot plates: `slots:<plate>` compares each of the other three plates with `SliderBody_MidPlateV2-1`, the plate the field rows are read from, at 0.001 mm;
   - mirror sides: body plate y levels, liner gap, midarm attach offset, lever reach and tip.
6. **CAD snapshot layer.** With `--cad` (default `2026-11-29_baseline`), the twin's `CadSnapshot` pivots and cable post are checked against the same readings.
7. **Explanations** (`EXPLAINED`). An explained difference pins both the twin value and the CAD value, a reason and the task that resolves it. If either side moves, the row becomes `drift` again.

Rules and limits (`stow.zmax_mm`, `lever.max_cad_angle_deg`, the lever-space rule) are shown as `info` beside the CAD value they refer to. They are never compared and never changed by this tool.

**Grip radius.** `lever.grip_radius_mm` is where the hand acts. The CAD has no grip feature (CAD-02), so the field stays `pending`. Beside it the tool shows CAD-02's proposed point, the ArmSpacer-1 centroid at R 216.7747, which CAD-02 itself labels an assumption. Two bounds are compared: the grip radius must not exceed the lever's farthest point (227.462), and it must lie on the ArmSpacer (203.21…227.46 from the pivot). `frozen_2026_11_29` fails both: its grip point B(−1.24, −5.86), R 228.96, is beyond the lever as built.

**Materials.** `latch.nut_material_name` and `latch.sear_material_name` are compared with the material the CAD assigns (CAD-02 `materials.assigned`, cross-checked against the CAD-01 pack). The comparison drops the SolidWorks database suffix (`6061-T6 (SS)` → `6061-T6`) and nothing else. Both rows are red on every preset (twin 7075-T6 and 4140 steel, CAD 6061-T6 in the 2026-12-01 snapshot). The live builds in `data/twin/builds` name the sear 7075-T6 (all-7075, Gabriel 12-17); the presets stay as merged. They are not explained and not copied into a preset: the nut and the sear hold the string, the material is set by the trigger spec (TRIG-09, TRIG-10) and assigned in the CAD by CAD-05.

**Strings.** The Load primary string is compared in the handoff convention, +y half: straight + kink arc + span + cam wrap spline. The twin side is computed by `draw_force`'s own `_primary_wrap` at the Load pose with the CadSnapshot (the string every draw-force number rests on, 166.496 per half). The CAD side is CAD-02's sketch read (164.810). The body volume / area figures of the snapshot are not lengths and are not used. Rows `derived:string_primary_half`, `_parts`, `_kink_centre`, `_z`, `_cam_point`: drift, not explained, until STR-11 has run the CAD string. `limbs_strings.delta_Lp_mm` is still counted from the twin's zero and keeps its explanation (Gabriel's +20 mm).

**Diagnosed rows.** `DIAGNOSED` entries attach a cause named by the CAD lane to a drift row without changing its status: the row stays red and the note says "Cause named, still red". Like explanations they pin both values. Two today: the midarm pair offset (A. Arm mate Distance1 = 0.55) and CableKnob-2 / A. Handles (HandleMiddle 21.1 with the one-sided mate Coincident5).

**Midarm pair.** The twin holds `t_midarm_mm` 2.5 and `midarm_gap_half_mm` 0.5: two plates mirrored about y 0 with a 1 mm gap, ±(0.5…3.0). The CAD pair is face to face with no gap, +y plate 0.5…3.0 and −y plate −2.0…0.5 (CAD-02). The plate thickness is a CAD value; the half gap is not: 0.5 is the joint face of a pair that sits 0.5 mm off centre. `DesignSpec` cannot hold an off-centre pair, so no preset can carry the CAD band and `derived:midarm_neg_band_y` stays red. `slider_beam` loads the rear pin over the twin's bands; with the CAD bands its D2 dowel bending is 214.70 MPa and its flank pressure 31.37 MPa, against 187.47 and 28.91 (simulated, audit CORE-09.1 finding 2, report CORE-09). A request to the TRIG lane (TRIG-17) carries these numbers.

**Dowel diameter.** `plates_sliders.dowel_d_mm` is used by `carriage_statics` and `slider_beam` for the two carriage pins. The field row is the rear pin. The crank pin is a separate row and a change there is not reported on the field.

**Rear stop.** `carriage.rear_stop_x_B` is compared with the rear end of the rear-pin line of the PinPaths sketch, x −183.5197, which CAD-02 read from `SliderBody_OutPlateV2-1` with `ISketch.GetLines2` (`pin_paths.as_drawn` in `2026-12-01_asbuilt.json`). Four cross-checks stand beside it: the quoted −183.52 (`doc:rear_stop_x`; the envelope export's α at the rear stop was computed with that quoted x, so `derived:alpha_rear_stop` uses it too), CAD-02's slot-derived value `pin_paths.rear.x_from` (`asb:rear_stop_x_slot`), the second sketch `PinPathsLocal` (`asb:rear_stop_x_local`) and the line's z against the rear slot centre line (`asb:rear_path_z`). The bound row stays: the rear slot's round end is centred at x −184.97. Until audit CORE-09.1 the row was `MATCH-DOC` on the quoted value and a CAD pass that moved the rear stop was not seen.

## State on 2026-12-01 (CORE-09: CAD-02 snapshot and CAD-01 pack read)

| Preset | match | of which MATCH-DOC | drift | unread | explained | pending | info |
|---|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 92 | 7 | 27 | 0 | 4 | 5 | 5 |
| `asbuilt_2026_11_30` | 108 | 9 | 11 | 0 | 4 | 5 | 5 |
| `asbuilt_2026_12_01` | 110 | 9 | 9 | 0 | 4 | 5 | 5 |

133 rows per preset: 55 field rows (45 compared, 5 pending, 5 info), 31 derived, 43 cross-checks, 4 snapshot-layer rows.

The 9 drifts of `asbuilt_2026_12_01`: the two CAD asymmetries (midarm pair at y −2.0…3.0; CableKnob-2 at y −27.7769), both with a cause named by CAD-02 and still red; nut and sear material; the five Load primary string rows.

The 5 `pending` fields: nut stop angles (2, not in the CAD: no stop feature), trigger finger radius (partial: no pad feature; bounded by the blade's front edge 12.54…45.92), nut/sear contact edge radius (no read gives which edge carries the contact), grip radius (no grip feature; CAD-02's ArmSpacer centroid 216.77 shown beside it).

The 9 compared rows that still rest on a quoted value (`MATCH-DOC`): `carriage.hx`, α at catch and at full draw, the carriage plate thickness quoted 1.9 against the twin's band, groove floor z, `delta_Ls`, slider bore, slider flat, slot wall clearance. Limb width, thickness and card E, slider across flats and the carriage plate band are now read (CAD-02, CAD-01 pack); the quoted values are cross-check rows. The rear stop is read from the PinPaths sketch (CAD-02); its quoted value is a cross-check row too.

## When the next CAD pass lands

Any new file in `data/cad_snapshots/` or new entry in `data/cad_exports/` makes the tool exit 3 until it is classified in `data/cad_snapshots/classification.json` with what drift does with it. Since CORE-28 that file is the only source of `KNOWN_SNAPSHOTS` / `KNOWN_EXPORTS` (`px2_twin/core/drift.py` loads it on every access) and it belongs to the CAD lane, whose folder it sits in.

**A CAD task adds its own classification entry on its own branch.** A new CAD snapshot or export pack no longer needs a CORE task to get past the guard. The entry goes under `snapshots` (file name) or `exports` (folder name) and starts with one of:

- `read: ...` (or `read (...)`) only if `px2_twin/core/drift.py` really reads it: today the four files `ENVELOPE_FILE`, `LATCH_FACES_FILE`, `POSITIONS_FILE`, `ASBUILT_FILE` and the pack `PACK_DIR`. These five must stay classified with an entry starting `read`; anything else is a malformed file.
- `not read yet: ...` for a CAD reading whose values the twin will compare once a reader exists. Write what it holds. The reader (a function in `read_cad`, `FIELD_MAP` / `EXPLAINED` entries, a snapshot name constant) is still a CORE task: file a request to CORE.
- `not a CAD reading: ...` for design candidates, keep-outs, tools and the classification file itself.

The guard is the same as before: no entry, exit 3. A missing file, invalid JSON, a duplicate key, a top-level key other than `about`, `version` (1), `snapshots`, `exports`, an empty table, a blank or non-string description, or one of the five read files missing or not labelled `read` raises `ClassificationError` and the CLI exits 2, with or without `--allow-stale`. Nothing falls back to an empty table. `--classification PATH` points the CLI at another file (tests use it).

`tests/test_drift.py` accepts either state for the committed folders (exit 3 with unknown entries, otherwise 1), so a new CAD file does not break other lanes' test suites. `tests/test_drift_classification.py` covers the file: an entry read from it, an unclassified snapshot or export still giving 3, a removed entry giving 3, and 15 malformed variants plus a missing file each giving 2.

## Tests

`tests/test_drift.py` edits copies of the snapshot files the way a CAD pass would (slot wider by 0.4 mm or by 4 µm, slot moved or shortened, curve wall changed on one plate, bore moved, closer rod moved, suppressed or deleted, limb removed, pin replaced by another part, part removed, file missing) and runs the real readers. Every reader has at least one such case (`test_every_reader_has_a_mutation_case`). The CAD-02 snapshot and the CAD-01 pack (transforms, mass properties and the five meshes the readers use) are copied and edited the same way. On a CAD copy with the two known asymmetries removed, and with the twin's nut/sear materials and string written into the copy, the CLI exits 0; each edit must turn the named row into `drift` with the new CAD value, or into `unread` with the reason. Two tests check that an edit on one plate or one pin is not reported on another.
