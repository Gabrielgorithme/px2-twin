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

## How it works (`px2_twin/core/drift.py`)

1. **CAD readings** (`read_cad`). Every value carries its source.
   - `snapshot`: read by code from `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json`, `2026-11-30_latch_parts_side_faces_B.json` and `2026-11-30_CAD-00_positions.json` (CAD-00, saved Load pose, mechanism stowed).
   - `document`: quoted from `CAD_CHANGES_2026-11-29.md` (the 2026-11-30 06:44 copy in `Handoff_2026-11-29`, which has sections 7–10 that the `Claude outputs` copy lacks), `HANDOFF.md` or `TRANSLATION_SHEET.md`, with the section. Used only where no snapshot carries the value.
   - **A feature is found by where it is, never by the size the twin expects.** One reader function per feature group, each declaring the keys it must produce:

     | Reading | How the feature is located | What is reported |
     |---|---|---|
     | rear slot z, slot width | the opening of `SliderBody_MidPlateV2-1` that contains the rear pin of the saved pose | centre line and spacing of its two longest straight edges; the round ends must agree with them |
     | front slot z and width | the opening that contains the CAD-00 front pin | same |
     | stow curve centre, inner and outer wall, Rc | in the front slot, the one centre that carries two arcs of different radius | centre; Rc = inner wall + half the slot width |
     | carriage dx | CAD-00 front and rear pin | √(pin spacing² − (front slot z − rear slot z)²) |
     | stow arc angle, Rc from the pin | CAD-00 front pin about the CAD curve centre | angle from +z; distance |
     | midarm attach offset, midarm bands | the hole of each midarm plate nearest the rear pin | its centre minus the pin; the y levels of the faces that carry it |
     | dowel Ø, crank-pin bore Ø | shank end face of `3x27 Dowel-1`; the `PlateArm-1` hole nearest the crank pin | 2 r |
     | nut thickness, bolt groove | outermost `NutV2-1` side faces; the two faces between them | y distance |
     | lever reach, tip x, top z | `PlateArm-1` outer loops in the stow pose | extreme points |
     | R, L, pivots, rear stop, α | the SolidWorks dimensions and landmark bores recorded in the envelope | as recorded |

   - A reader that cannot find its feature (part gone, slot not straight, walls and round ends disagreeing, a third face in the nut groove, the CAD-00 file missing) does not raise. Its keys go to `Readings.failed` with the reason, and every row that needs them gets status **`unread`**, which fails the run like a drift. `pending` is reserved for values no source gives at all.
2. **Field map** (`FIELD_MAP`). Every leaf of `DesignSpec` is listed once, either as `Cad` (compared, tolerance 0.01 mm / 0.01°, or the rounding of a quoted value) or `NotCad` with a category and a reason: `assumed`, `material`, `model`, `rule`, `solver`, or `pending` (a CAD counterpart exists but no source gives its value yet). `tests/test_drift.py` fails if a new DesignSpec field is not classified.
3. **Derived rows.** Consequences of the twin's numbers compared with what the CAD states: crank angle α at stow, catch, full draw and rear stop; crank margin at stow; two symmetry checks (the −y midarm plate, the −y cable post) for models that mirror the +y side; the front slot width; the stow curve's outer wall as `stow_kinematics` computes it (√(Rc² + (flat/2)²) + across-flats/2 + clearance) and its centre z (zF − Rc); the PlateArm bore that holds the crank pin against the dowel Ø; and `grip_radius_within_lever_reach`.
4. **CAD cross-checks** (`cad_crosscheck:` rows). CAD against CAD, two independent sources of one value: R, L, α at stow, rear pin at stow and lever pivot from the envelope versus CAD-00; Rc from the slot walls versus the CAD-00 front pin; the arc angle and the carriage dx from the CAD-00 pins versus the change log. A disagreement is a drift, because one of the two is wrong or the CAD changed between them. In these rows the `twin` column holds the first source. The derived row `crank_pin_stow_B` places the crank pin from the twin's R, L and pivot with the CAD rear pin and compares it with CAD-00. Its tolerance is 0.01 mm plus the 0.0035 mm frame residual propagated through the linkage (0.027 mm; near stow the linkage magnifies a pivot error about 5×).
5. **CAD snapshot layer.** With `--cad` (default `2026-11-29_baseline`), the twin's `CadSnapshot` pivots and cable post are checked against the same readings.
6. **Explanations** (`EXPLAINED`). An explained difference pins both the twin value and the CAD value, a reason and the task that resolves it. If either side moves, the row becomes `drift` again.

Rules and limits (`stow.zmax_mm`, `lever.max_cad_angle_deg`, the lever-space rule) are shown as `info` beside the CAD value they refer to. They are never compared and never changed by this tool.

**Grip radius.** `lever.grip_radius_mm` is where the hand acts. No CAD source defines that point, so the field is `pending`, not compared. The tool shows the lever's farthest point from the pivot beside it (227.462) and checks only that the grip radius does not exceed it. `frozen_2026_11_29` fails that check: its grip point B(−1.24, −5.86), R 228.96, is 1.5 mm beyond the lever as built.

## State on 2026-12-01

| Preset | match | drift | unread | explained | pending | info |
|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 47 | 16 | 0 | 4 | 9 | 5 |
| `asbuilt_2026_11_30` | 61 | 2 | 0 | 4 | 9 | 5 |

The two drifts left on `asbuilt_2026_11_30` are CAD asymmetries that the twin's mirror models cannot represent: the midarm pair sits at y −2.0…3.0 at the rear pin (the twin mirrors the +y plate about y = 0), and CableKnob-2 is at y −27.777 against +27.677. Both are with the CAD lane.

The 9 `pending` fields: slider y extents (2), nut stop angles (2), trigger finger radius, nut/sear contact radius, nut and sear material names, grip radius.

## When CAD-02 lands

Any new file in `data/cad_snapshots/` makes the tool exit 3 until it is listed in `KNOWN_SNAPSHOTS` with what drift does with it (a reader in `read_cad`, or "not a CAD reading"). A snapshot with a new file name also needs its name in `ENVELOPE_FILE` / `LATCH_FACES_FILE` / `POSITIONS_FILE`. `tests/test_drift.py` accepts either state for the committed folder (exit 3 with unknown files, otherwise 1), so a new CAD file does not break other lanes' test suites. Readings that the new snapshot supplies should replace the `document` ones, and the `pending` fields should become `Cad` entries.

## Tests

`tests/test_drift.py` edits copies of the snapshot files the way a CAD pass would (slot wider, slot moved, curve radius changed, bore moved, part removed, file missing) and runs the real readers. Every reader has at least one such case (`test_every_reader_has_a_mutation_case`). On a CAD copy with the two known asymmetries removed the CLI exits 0; each edit must turn the named row into `drift` with the new CAD value, or into `unread` with the reason.
