# Audit CAD-14 #1 — PASS
Branch `task/CAD-14`, commit e222fa70fb9a (base 0a225d031ef6), 2026-12-02, auditor AUD-M on MSI.

## What it has to do (A.1, my words)
Change the material of the two carriage hook plates (`PlateSliderV3`, +y, and its derived mirror `PlateSliderV3_M`, −y) from 6061-T6 to 7075-T6. The goal is more yield margin at the string-seat notch, which takes the string's side load (y) at the rear stop. Nothing else may change: no geometry, mate, position or rename, and no other part. Expected effect: mass × 2810/2700 = +4.07 % per plate, the same centre of mass, inertia × 1.0407. The change has to be documented (before/after material, Δmass per part and for the assembly) behind a pre-edit backup. Acceptance 3 is conditional: if STR-16 had already said 7075 is not enough, the report had to say so.

## Assumptions: mine vs the builder's
| Item | Mine (from the primary sources) | Builder | Diff |
|---|---|---|---|
| Load on the notch | STR-12 (main): 271.0 N per plate at the rear stop at E 35, 309.7 N at E 40 (`simulated`); hand bracket 225–450 / 257–515 MPa (`assumed` model) | same, quoted | none |
| Load path / support | SliderSpacer strut backs the plates at seat height, gap 0 (CAD-11 read quoted in BOARD STR-16) | SliderSpacer noted as derived and unchanged, "if it carries the side load, STR should say so" | none; it belongs to STR-16 |
| Material allowable | 7075-T6 typical yield ≈ 505 MPa, minimum ≈ 455–503 depending on the source (BOARD STR-16 uses 503 min; STR-12 uses ~455) | card 505 typical, ~455 minimum quoted from STR-12 | consistent; both labelled `assumed` |
| Density | 2700 → 2810 kg/m³ | same | none |
| Frame | mass props in Load = B | Load = B via the CAD-01 landmarks | none |
| STR-16 state | not started on origin/main (no `ops/state/STR-16.json`, checked 02:3x) | not started at 02:15 | none |

## Findings
No blocking finding.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none | — | — |

## Checked and fine
- **Material in the CAD (independent SolidWorks read, read-only, lock held):** both part files `Default`: `7075-T6, Plate (SS)`, density 2810. PlateSliderV3 1.881183 g, 669.46006 mm³. PlateSliderV3_M 1.829926 g, 651.21919 mm³. Both match the report to 1e-6. SliderSpacer is still 6061-T6, 0.937483 g. What's Wrong is empty on all three parts.
- **Mass arithmetic by hand:** 669.4601 × 2.70/2.81 mg/mm³ = 1.80754/1.88118 g; 651.2192 → 1.75829/1.82993 g; Δ sum 0.14528 g. PX2 Load mass read by me: 2070.0265 g, which equals the report.
- **Only the intended files changed:** sha256 of every one of the 157 files in the backup against the live OneDrive files shows exactly 4 differences: `PlateSliderV3.SLDPRT`, `PlateSliderV3_M.SLDPRT`, `A. Slider.SLDASM`, `PX2.SLDASM` (mtimes 02:18:49–53). This is the report's save list. I reran the comparison after my session and got the same 4, so the audit wrote nothing.
- **Backup:** `_backups/PX2_backup_2026-12-02_CAD-14_SW.zip`, 157 files, testzip None, sha256 30c76c9a…6bcc as reported, mtime 02:16, after the task started (02:15:40) and before the first saved edit (02:18:49).
- **Mates:** my read-only open of PX2 (Load, 12.0 s) gives mate counts PX2 26, A. Arm 26, A. Slider 97, A. Handles 43, A. Riser 46, A. Cam 19, MirrorA. Cam 15. These are identical to `mates_before.json`. The only errors are the six known MirrorA. Cam concentric mates (code 48). Both plate instances are resolved (suppression state 2) and reference `Default`.
- **Reproduction:** `python data/cad_exports/tools/build_cad14.py --check` gives 31/31 and a byte-identical rebuild.
- **Gaming (F):** the diff touches no test, threshold, check or preset. The only change outside new files is 2 added entries in `data/cad_snapshots/classification.json`, both "not read yet" / "not read directly". That is consistent with no drift reader consuming them.
- **Tests:** `python -m pytest -q -p no:cacheprovider tests/test_drift.py tests/test_line_endings.py tests/test_drift_classification.py`: all pass, no failure.
- **Provenance (H):** masses, inertias and cards are labelled `assumed`, STR loads `simulated`; "validated" appears nowhere.
- **Acceptance 3:** STR-16 is still not started, so N/A. The report nevertheless states plainly that the bracket does not show 7075 sufficient. That is the right disclosure.

## Out of scope (do not change the verdict)
1. **7075-T6 is not yet shown sufficient for the notch.** STR-12's bracket upper bound at E 40 is 515 MPa against 505 typical and ~455–503 minimum, and at E 35 it is 450 MPa. At 600 N overload it will be higher still. This is STR-16's question, and the builder says so. Because the plate is 1.9 mm 7075 (under the 2.0 mm thin-section trigger) and carries a load-bearing notch, STR-16 must also address the thin section: the +50 % / −0.1 mm cases, the SliderSpacer strut as support, and fatigue at 1e5. If 7075 fails, a geometry task follows. The material change itself is strictly an improvement over 6061 and is reversible.
2. **The export pack `2026-11-30_v1/mass_properties.json` still lists 6061 and the old masses.** It is superseded by this snapshot until CAD-07 regenerates the pack. The builder flagged it.
3. **SliderSpacer stays 6061-T6.** If STR-16 finds the strut loaded significantly in the side-load path, its material should be reviewed too.
4. **What's Wrong discrepancy:** my read-only open shows an empty What's Wrong on PX2. The builder reported one known `MirrorA. Cam-3` warning after rebuild. My open did not rebuild, so the difference is expected and benign.

## Not checked, and why
- **Interference at the five poses:** not rerun. No geometry changed (volumes equal to 1e-6 mm³) and no file other than the 4 saved ones changed. Position checks were the builder's. I did not repeat the 211-component transform comparison; I only read the two plate transforms.
- **Preload configuration:** not activated. Switching re-solves free mechanisms and I must not leave an unsaved state. The parts have only `Default`, which both configurations reference, so the material is the same in both.
- **Inertia tensor and its sign-convention conversion:** I did not re-read `GetMomentOfInertia`. I relied on the builder check `*_inertia_B_equals_CAD01_pack_x_density_ratio`, which passed in my rerun of `--check`.
- **Material card values** (E 72, yield 505, UTS 570): not read from the .sldmat. They are standard SolidWorks library values and are labelled `assumed`.
- **Strength of the notch:** no FE. That is STR-16's scope, not this task's.
- **Full pytest suite:** not run, per protocol.
