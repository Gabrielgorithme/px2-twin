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
| 2 | usage error (unknown preset, missing or unparsable snapshot file) |
| 3 | a file in `data/cad_snapshots/` is not listed in `KNOWN_SNAPSHOTS` (a CAD pass drift has not seen); add a reader or classify the file, or pass `--allow-stale` |

A match printed as `MATCH-DOC` has a value quoted from a document on its CAD side, not a snapshot read. It cannot turn red after a CAD pass until a snapshot exports that value. The count is printed under each preset and listed in the JSON (`match_on_document_only`).

## How it works (`px2_twin/core/drift.py`)

1. **CAD readings** (`read_cad`). Every value carries its source.
   - `snapshot`: read by code from `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json` (geometry), `2026-11-30_latch_parts_side_faces_B.json` (nut faces) and `2026-11-30_CAD-00_positions.json` (CAD-00: saved Load pose, mechanism stowed; pin positions and the component list with file, configuration, suppression flag and transform).
   - `document`: quoted from `CAD_CHANGES_2026-11-29.md` (the 2026-11-30 06:44 copy in `Handoff_2026-11-29`, which has sections 7–10 that the `Claude outputs` copy lacks), `HANDOFF.md` or `TRANSLATION_SHEET.md`, with the section. Used only where no snapshot carries the value. The rear stop x −183.52 is in this class although the envelope file contains it: the export was given that number as an input and wrote it back.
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

   - A reader that cannot find its feature (part gone, slot not straight, walls and round ends disagreeing, a third face in the nut groove, one closer-rod stub of two, the CAD-00 file missing) does not raise. Its keys go to `Readings.failed` with the reason, and every row that needs them gets status **`unread`**, which fails the run like a drift. `pending` is reserved for values no source gives at all.
2. **Field map** (`FIELD_MAP`). Every leaf of `DesignSpec` is listed once, either as `Cad` (compared) or `NotCad` with a category and a reason: `assumed`, `material`, `model`, `rule`, `solver`, or `pending` (a CAD counterpart exists but no source gives its value yet). `tests/test_drift.py` fails if a new DesignSpec field is not classified.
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

**Grip radius.** `lever.grip_radius_mm` is where the hand acts. No CAD source defines that point, so the field is `pending`, not compared. The tool shows the lever's farthest point from the pivot beside it (227.462) and checks only that the grip radius does not exceed it. `frozen_2026_11_29` fails that check: its grip point B(−1.24, −5.86), R 228.96, is 1.5 mm beyond the lever as built.

**Dowel diameter.** `plates_sliders.dowel_d_mm` is used by `carriage_statics` and `slider_beam` for the two carriage pins. The field row is the rear pin. The crank pin is a separate row and a change there is not reported on the field.

**Rear stop.** `carriage.rear_stop_x_B` is compared with the quoted −183.52 only (`MATCH-DOC`). What the CAD geometry says about it is the bound row: the rear slot's round end is centred at x −184.97.

## State on 2026-12-01

| Preset | match | of which MATCH-DOC | drift | unread | explained | pending | info |
|---|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 62 | 10 | 17 | 0 | 4 | 9 | 5 |
| `asbuilt_2026_11_30` | 77 | 12 | 2 | 0 | 4 | 9 | 5 |

97 rows per preset: 55 field rows (41 compared, 9 pending, 5 info), 21 derived, 17 cross-checks, 4 snapshot-layer rows.

The two drifts left on `asbuilt_2026_11_30` are CAD asymmetries that the twin's mirror models cannot represent: the midarm pair sits at y −2.0…3.0 at the rear pin (the twin mirrors the +y plate about y = 0), and CableKnob-2 is at y −27.777 against +27.677. Both are with the CAD lane.

The 9 `pending` fields: slider y extents (2), nut stop angles (2), trigger finger radius, nut/sear contact radius, nut and sear material names, grip radius.

The 14 compared fields that still rest on a quoted value: limb width, thickness and E card; both string deltas; string seat (`hx`, and `zs` together with the CAD slot z); rear stop x; carriage plate thickness; slider flat, across flats and bore; slot wall clearance; groove floor z. Request `CAD-1796083011` asks for them in the next export.

## When CAD-02 lands

Any new file in `data/cad_snapshots/` makes the tool exit 3 until it is listed in `KNOWN_SNAPSHOTS` with what drift does with it (a reader in `read_cad`, or "not a CAD reading"). A snapshot with a new file name also needs its name in `ENVELOPE_FILE` / `LATCH_FACES_FILE` / `POSITIONS_FILE`. `tests/test_drift.py` accepts either state for the committed folder (exit 3 with unknown files, otherwise 1), so a new CAD file does not break other lanes' test suites. Readings that the new snapshot supplies should replace the `document` ones, and the `pending` fields should become `Cad` entries.

## Tests

`tests/test_drift.py` edits copies of the snapshot files the way a CAD pass would (slot wider by 0.4 mm or by 4 µm, slot moved or shortened, curve wall changed on one plate, bore moved, closer rod moved, suppressed or deleted, limb removed, pin replaced by another part, part removed, file missing) and runs the real readers. Every reader has at least one such case (`test_every_reader_has_a_mutation_case`). On a CAD copy with the two known asymmetries removed the CLI exits 0; each edit must turn the named row into `drift` with the new CAD value, or into `unread` with the reason. Two tests check that an edit on one plate or one pin is not reported on another.
