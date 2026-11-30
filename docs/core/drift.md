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
| 1 | unexplained drift (with `--strict`: also any CAD value still `pending`) |
| 2 | usage error (unknown preset, missing file) |
| 3 | a file in `data/cad_snapshots/` is not listed in `KNOWN_SNAPSHOTS` (a CAD pass drift has not seen); add a reader or classify the file, or pass `--allow-stale` |

## How it works (`px2_twin/core/drift.py`)

1. **CAD readings** (`read_cad`). Every value carries its source.
   - `snapshot`: read by code from `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json` (SolidWorks dimensions `D6@Sketch1@PlateArm` and `D14@Sketch1@PlateMidarmV2`, pivot bores, plate side faces, slot arcs, midarm and lever outlines, CableKnob boxes) and `2026-11-30_latch_parts_side_faces_B.json` (NutV2 faces). If present, `2026-11-30_CAD-00_positions.json` (CAD-00, saved Load pose) is read as a second, independent source: rear, front and crank pin at stow, R, L, α.
   - `document`: quoted from `CAD_CHANGES_2026-11-29.md` (the 2026-11-30 06:44 copy in `Handoff_2026-11-29`, which has sections 7–10 that the `Claude outputs` copy lacks), `HANDOFF.md` or `TRANSLATION_SHEET.md`, with the section. Used only where no snapshot carries the value.
2. **Field map** (`FIELD_MAP`). Every leaf of `DesignSpec` is listed once, either as `Cad` (compared, tolerance 0.01 mm / 0.01°, or the rounding of a quoted value) or `NotCad` with a category and a reason: `assumed`, `material`, `model`, `rule`, `solver`, or `pending` (a CAD counterpart exists but no source gives its value yet). `tests/test_drift.py` fails if a new DesignSpec field is not classified.
3. **Derived rows.** Consequences of the twin's numbers compared with what the CAD states: crank angle α at stow, catch, full draw and rear stop, crank margin at stow, and two symmetry checks (the −y midarm plate, the −y cable post) for models that mirror the +y side.
4. **CAD cross-checks** (`cad_crosscheck:` rows). CAD against CAD: R, L, α at stow, rear pin at stow and lever pivot from the envelope versus CAD-00. A disagreement is a drift, because one of the two reads is wrong or the CAD changed between them. In these rows the `twin` column holds the envelope value. The derived row `crank_pin_stow_B` places the crank pin from the twin's R, L and pivot with the CAD rear pin and compares it with CAD-00. Its tolerance is 0.01 mm plus the 0.0035 mm frame residual propagated through the linkage (0.027 mm; near stow the linkage magnifies a pivot error about 5×).
5. **CAD snapshot layer.** With `--cad` (default `2026-11-29_baseline`), the twin's `CadSnapshot` pivots and cable post are checked against the same readings.
6. **Explanations** (`EXPLAINED`). An explained difference pins both the twin value and the CAD value, a reason and the task that resolves it. If either side moves, the row becomes `drift` again.

Rules and limits (`stow.zmax_mm`, `lever.max_cad_angle_deg`, the lever-space rule) are shown as `info` beside the CAD value they refer to. They are never compared and never changed by this tool.

## State on 2026-11-30

| Preset | match | drift | explained | pending | info |
|---|---|---|---|---|---|
| `frozen_2026_11_29` | 40 | 16 | 4 | 6 | 5 |
| `asbuilt_2026_11_30` | 54 | 2 | 4 | 6 | 5 |

The two drifts left on `asbuilt_2026_11_30` are CAD asymmetries that the twin's mirror models cannot represent: the midarm pair sits at y −2.0…3.0 at the rear pin (the twin mirrors the +y plate about y = 0), and CableKnob-2 is at y −27.777 against +27.677. Both are with the CAD lane.

## When CAD-02 lands

Any new file in `data/cad_snapshots/` makes the tool exit 3 until it is listed in `KNOWN_SNAPSHOTS` with what drift does with it (a reader in `read_cad`, or "not a CAD reading"). `tests/test_drift.py` accepts either state for the committed folder (exit 3 with unknown files, otherwise 1), so a new CAD file does not break other lanes' test suites. Readings that the new snapshot supplies should replace the `document` ones, and the `pending` fields should become `Cad` entries.
