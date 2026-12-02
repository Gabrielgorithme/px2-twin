# CAD-14 PlateSliderV3 material to 7075-T6 (rear-stop side load on the notch)
Branch `task/CAD-14`, 2 own commits, 2026-12-02, PC MSI. One CAD edit: a material assignment, with no geometry change. Masses, centres of mass and inertias are `assumed` (CAD volume × SolidWorks database density). The material cards are `assumed` (SolidWorks library, typical values). Loads quoted from STR-12 are `simulated`. Nothing is measured.

**PC.** SolidWorks answered the first ping. PX2 opened in 19.1 s and reopened in 16.4 s. No hang, no restart, no permission denial.

## Result

| Part (instance) | Before | After | Mass before → after | Δ |
|---|---|---|---|---|
| `PlateSliderV3` (`A. Slider-1/PlateSliderV3-4`, +y) | 6061-T6 (SS) | **7075-T6, Plate (SS)** | 1.807542 → **1.881183 g** | **+0.073641 g** |
| `PlateSliderV3_M` (`A. Slider-1/PlateSliderV3_M-2`, −y, derived mirror part, own material) | 6061-T6 (SS) | **7075-T6, Plate (SS)** | 1.758292 → **1.829926 g** | **+0.071634 g** |
| PX2 assembly (physical total and carriage group) | | | | **+0.145275 g** |

- Volumes are unchanged: 669.4601 and 651.2192 mm³, the same to 1e-6 mm³ and equal to the CAD-01 pack.
- SolidWorks' own PX2 mass (Load, hidden parts counted) went from 2069.8812 to 2070.0265 g. That difference equals the sum of the two part changes to within 1e-6 g.
- New card: E 72.0 GPa, density 2810 kg/m³, yield 505 MPa, UTS 570 MPa (typical values).

Files:
- `docs/cad/CAD_CHANGES_2026-12-02_CAD-14.md`: before and after, why, checks, what the twin must update.
- `data/cad_snapshots/2026-12-02_CAD-14_carriage_plate_material.json`: per part, the material before and after, volume, mass, and the centre of mass and inertia tensor in frame B (Load). It also holds the assembly change, a frame check, mates and positions.
- `data/cad_exports/2026-12-02_CAD-14_raw/`: the raw SolidWorks reads.
- `data/cad_exports/tools/build_cad14.py`: builds the snapshot. **31/31 checks pass**, and `--check` rebuilds it byte-identical.
- `data/cad_exports/tools/sw_reads_cad14.py`: the SolidWorks calls, in the order they were run.
- `data/cad_snapshots/classification.json`: two new entries, both "not read yet" / "not read directly".

Noticed and handled:
- **`SliderSpacer` is derived from PlateSliderV3** (in-context Stock feature). It keeps its own 6061-T6 (0.937483 g), was not changed and was not saved. The rebuild flagged it dirty, but its geometry did not change.
- **SolidWorks gives `GetMomentOfInertia(0)` off-diagonals as +∫xy dm, while the pack uses the tensor convention.** The builder converts them. The check `*_inertia_B_equals_CAD01_pack_x_density_ratio` failed until that conversion was made, which confirms the convention.

## Acceptance
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, run from the clone root.

| # | Line | Result | Number | Command / where |
|---|---|---|---|---|
| 1 | Both PlateSliderV3 instances in 7075-T6; the change log lists the material before and after, and the mass change of each part and of the assembly | **PASS** | both instances: `7075-T6, Plate (SS)` (was `6061-T6 (SS)`), re-read after save and reopen; +0.073641 / +0.071634 g, assembly +0.145275 g | `PY data/cad_exports/tools/build_cad14.py --check` (checks `*_material_after_is_7075_T6_plate`, `sum_of_part_changes_equals_assembly_change_1e-6g`); change log "What was" / "What is" |
| 2 | No geometry change; backup zip before the first edit; ping first, save after the step; CAD audit checklist passes, no rebuild error, no missing mate | **PASS** | Backup: `_backups/PX2_backup_2026-12-02_CAD-14_SW.zip`, 157 files, testzip None, sha256 30c76c9a…6bcc, made after the ping and before the edit. Geometry: volumes equal to 1e-6 mm³. No feature error. Mate counts unchanged. Mate errors: only the 6 known MirrorA. Cam ones (48), the same before and after. What's Wrong: only the known `MirrorA. Cam-3` warning. Positions: 211 components, max \|ΔT\| 1.4e-16 m after save and reopen. Landmark parts on their CAD-01 pose (residuals 0.0033 mm stand). No rename. Saved: both plates, A. Slider, PX2. Interference not rerun: nothing moved and no geometry changed | builder checks `*_volume_unchanged_1e-6mm3`, `mate_errors_*`, `whats_wrong_*`, `no_component_moved_1e-9m`, `landmark_*`; change log "Checks" |
| 3 | If STR-16 is merged when this starts and says 7075-T6 is not enough, the report says so | **N/A, stated** | STR-16 was not started at 02:15 (no `ops/state/STR-16.json` on origin/main 0a225d0). Against STR-12's hand bracket (`assumed` model, `simulated` loads), 7075 is **not yet shown sufficient**. At E 40 the upper bound, 515 MPa, is above the card's 505 typical and above the ~455 minimum. At E 35, 450 MPa is 1 % under the minimum. The lower bounds (225 / 257) are about half the yield. STR-16's plate FE decides | change log "What the twin must update" |

Tests: `PY -m pytest -p no:cacheprovider -o addopts="" tests/test_drift.py tests/test_line_endings.py tests/test_drift_classification.py` gives **154 passed**. I did not run the full suite (CPU rule; the merge step runs it). `PY -m tools.drift` gives exit 1, not the stale exit 3. Its output is byte-identical to the same run on the main clone (0a225d0), so CAD-14 adds no drift row. No test, threshold or drift reader was touched.

## Assumptions
- Material cards are the SolidWorks library cards: `7075-T6, Plate (SS)` and `6061-T6 (SS)`. These are typical values (`assumed`), not design minimums. I picked the plate card over `7075-T6 (SN)` because the part is plate stock. Both cards have the same E, density and yield.
- Mass, centre of mass and inertia: CAD volume × database density, uniform (`assumed`).
- Load world = B: taken from the CAD-01 manifest. I re-checked it here only by showing that the landmark components' Load transforms are identical to CAD-01's. I did not re-measure the pivot holes.

## Alternatives considered
None built. SUP chose 7075-T6 (decision 2026-12-01 13:18). STR-12 compared t 2.5 outward and 6061 under +50 % load. Within 7075, `7075-T6, Plate (SS)` and `7075-T6 (SN)` have the same properties. I picked the plate card for its name.

## What I did not do or check
- **Strength:** no FE and no check that 7075 is enough. That is STR-16's job. The bracket upper bound at E 40 exceeds 7075's yield (see acceptance 3).
- **Preload configuration:** I did not activate it, because switching re-solves the free mechanisms. The parts have only the `Default` configuration, which both PX2 configurations reference, so the material is the same in both.
- **Interference:** not rerun. No geometry or position changed (max \|ΔT\| 1.4e-16 m).
- **Export pack:** not regenerated. `2026-11-30_v1/mass_properties.json` still says 6061-T6 and the old masses for these two instances. This snapshot supersedes them until CAD-07.
- **SliderSpacer:** still 6061-T6. It is a separate part outside this request. If it carries the side load too, STR should say so.
- `A. Arm`, `MirrorA. Cam` and `SliderSpacer` were flagged dirty and were closed without saving. The first two were flagged on open, before any edit.

## For the next lane
- **STR (STR-16):** the CAD now assigns 7075-T6 to both hook plates (card E 72.0 GPa, yield 505 typical). Masses and the inertia tensor in B are in the snapshot under `parts`. If 7075 is not enough, geometry needs a new CAD task built on STR-16's alternatives.
- **CORE / VIS:** use `data/cad_snapshots/2026-12-02_CAD-14_carriage_plate_material.json` for these two components' material and mass until the pack is regenerated. Both new names are classified "not read yet". No drift reader reads carriage plate material or mass. If one is wanted, a CORE task can read `parts.*.material_after.name`.
- **BAL:** nothing to do. The launch models read only cam and limb-tip groups.
- **Gabriel (machining):** both hook plates are now 7075-T6.
