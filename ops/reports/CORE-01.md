# CORE-01 Drift detector: CAD vs twin parameters

Branch `task/CORE-01`, 10 commits on top of `origin/main` (last merged 2026-11-30 23:2x, includes CAD-00), 2026-11-30. PC WINDER.

## Result

`tools/drift.py` (CLI) and `px2_twin/core/drift.py` (readers, field map, comparison) compare a twin preset with the CAD as built. Also reachable as `px2-twin drift ...`. Every one of the 94 `DesignSpec` leaves is classified exactly once (a test enforces it): 42 have a CAD counterpart and are compared, 6 have a counterpart that no source gives yet (`pending`, listed and not compared), and 46 have none (14 rules/limits, 11 model switches, 11 solver settings, 6 materials, 4 assumed). The check also adds 10 derived rows: crank angle α at stow, catch, full draw and rear stop; crank margin; crank pin at stow; and three symmetry or band checks. It adds 4 `cad_snapshot:` rows (pivots, cable post) and 5 `cad_crosscheck:` rows, which compare two independent CAD reads.

CAD inputs: `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json`, `2026-11-30_latch_parts_side_faces_B.json` and, since this session, CAD-00's `2026-11-30_CAD-00_positions.json` (saved Load pose). Code reads the SolidWorks dimensions, faces and bores from these files (kind `snapshot`). Where no snapshot carries a value, it is quoted with file and section from `Handoff_2026-11-29/CAD_CHANGES_2026-11-29.md`, `HANDOFF.md` or `TRANSLATION_SHEET.md` (kind `document`). The `Claude outputs/CAD_CHANGES_2026-11-29.md` copy named in the task is the 22:54 version, with sections 1–7. The Handoff copy (06:44) is a superset with sections 1–10. Section 1 is byte-identical in both once line endings are normalised (checked with `diff`), so the cited source of the known drift is the same.

| preset | match | drift | explained | pending | info | exit |
|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 40 | 16 | 4 | 6 | 5 | 1 |
| `asbuilt_2026_11_30` (new) | 54 | 2 | 4 | 6 | 5 | 1 |

**CAD-00 cross-check (added this session).** The envelope snapshot and CAD-00's independent read of the saved pose agree on all 5 shared values: R 86.4 / 86.4, L 125.4 / 125.4, α stow 7.01 / 7.013°, rear pin at stow x −19.1777 / −19.1777, lever pivot (−229.8867, 6.0) in both. The new row `derived:crank_pin_stow_B` places the crank pin from the twin's R, L and pivot with the CAD rear pin.
- `asbuilt`: (−144.135, −4.534) against CAD-00's (−144.133, −4.549). The 0.016 mm in z is the 0.0033 mm rounding of the pivot x, magnified about 5× near the stow dead point. The tolerance is 0.01 mm plus that propagated residual, computed in code: 0.027 mm.
- `frozen`: 1.38 mm off. That is its 16th drift.

**Stale-snapshot gate fixed.** The earlier gate only looked for `*asbuilt*.json`, so the CAD-00 file landed without the tool noticing. Now every file in `data/cad_snapshots/` must be listed in `KNOWN_SNAPSHOTS` with what drift does with it; any other file gives exit 3.

The 15 drifts named below, plus `crank_pin_stow_B`, make up the frozen preset's 16. The 15 in the frozen preset are: crank 85.0 vs 86.4, midarm 126.75 vs 125.4, α at stow/catch/full draw/rear stop (6.93/28.59/140.41/148.07 vs 7.01/28.2/133.6/139.69 deg), crank margin 1.04 vs 1.09, grip radius 228.96 vs 227.46, midarm plate at the rear pin 3.0 vs 2.5, stowed lever tip x 1.9 vs −3.042, stowed lever top z −0.65 vs −1.743, nut thickness 6.5 vs 6.8, bolt groove 6.0 vs 3.0, and the 2 symmetry rows below.

The two drifts left on `asbuilt_2026_11_30` are CAD asymmetries that the twin's mirrored models cannot represent. (1) The midarm pair at the rear pin spans y −2.0…3.0, offset +0.5 from the body centre; the twin mirrors it about y 0. (2) The −y CableKnob is at y −27.777 against +27.677 on the other side. Both are filed with CAD as `ops/requests/CAD-1796070246.md`. They stay red on purpose, so the exit code stays 1 until CAD says whether the asymmetries are intended.

**What the as-built linkage does to the chain** (`px2-twin run`, both presets, all values `simulated`; the drift tool itself does not compute these):

| output | frozen_2026_11_29 | asbuilt_2026_11_30 |
|---|---|---|
| max lever hand force | 100.9 N | **108.7 N** (limit 150 N; North Star default about 100 N) |
| lever angle at full draw | 140.5° | 133.7° (CAD states 133.6°) |
| Winkler dowel bending (slider_beam) | 152.9 MPa | **187.5 MPa** / 500 (midarm plate 3.0 → 2.5 mm) |
| Winkler flank pressure | 27.44 MPa | 28.91 / 60 MPa |
| crank margin at stow | 1.08 mm | 1.13 mm (limit 1.0) |
| nut/sear Hertz (WARN, `assumed`) | 1661 MPa | 1624 MPa (nut 6.5 → 6.8) |
| peak hook force, stored energy, strain | 517.0 N, 19.76 J, 1.00 % | unchanged |

The 140° crank cap costs about 8 % hand force and pushes it above the North Star's 100 N default. CORE-02 should pick this up when it adds the targets beside the limits. Both presets keep the same 2 latch FAILs (corner distance, hold angle) because the latch geometry did not change; those belong to the latch/TRIG work.

Also fixed in this task: two unpushed commits from the previous session carried a personal e-mail address as author on this public repository. They were re-authored to the lane identity before the first push.

## Acceptance

| # | Line | Verdict | Evidence |
|---|---|---|---|
| 1 | reports the known drift 85.0 / 126.75 vs 86.4 / 125.4 | PASS | `python -m tools.drift --preset frozen_2026_11_29 --quiet` prints `[DRIFT] lever.crank_radius_mm twin 85 \| CAD 86.4` (source `D6@Sketch1@PlateArm`) and `lever.midarm_length_mm twin 126.75 \| CAD 125.4` (`D14@Sketch1@PlateMidarmV2`), plus α rear stop 148.07 vs 139.69. Test `test_known_drift_crank_and_midarm`. |
| 2 | every DesignSpec value with a CAD counterpart is compared, CAD source named | PASS | 42/42 `Cad` fields reach match/drift/explained on both presets, and every compared row has a non-empty source and kind. Tests `test_every_designspec_leaf_is_classified_once`, `test_cad_fields_are_all_compared`, `test_every_compared_row_names_its_cad_source`. 6 fields are `pending` (CAD counterpart, no source yet). They are listed with the reason; `--strict` fails on them. |
| 3 | frozen presets untouched; corrected values in a new preset | PASS | `data/presets/asbuilt_2026_11_30.json` is new. `test_frozen_files_untouched` pins the SHA-256 of `cad_baseline`, `frozen_2026_11_29`, `frozen_cad_nut_z16` and `2026-11-29_baseline.json`. `test_asbuilt_differs_from_frozen_only_where_the_cad_says` lists the 8 changed fields. `git diff origin/main --stat -- data/presets` shows only the new file. |
| 4 | runs from the CLI, non-zero on unexplained drift | PASS | `python -m tools.drift` and `python -m px2_twin.cli drift` both exit 1 on frozen and on asbuilt (2 asymmetry rows), and 0 when the CAD is made symmetric (`test_cli_zero_when_no_unexplained_drift`). Exit 2 for a usage error. Exit 3 when `data/cad_snapshots/` holds a file not listed in `KNOWN_SNAPSHOTS`, i.e. a CAD pass drift has not seen. So the task note "switch to CAD-02's snapshot when it lands" is enforced, not just remembered. Tests `test_cli_exit_codes` and `test_known_snapshots_cover_the_repo_or_cli_says_stale`. |

Full suite: `python -m pytest -q` → 43 collected, 43 passed, exit 0 (one third-party StarletteDeprecationWarning). Drift tests alone: `python -m pytest -q tests/test_drift.py` → 14 passed.

## Assumptions

- `derived:crank_pin_stow_B` tolerance: 0.01 + the 0.0035 mm CAD-00 frame residual propagated through the linkage = 0.0273 mm (logged in `ops/decisions/CORE.md`).
- Tolerances: lengths 0.01 mm (the envelope's world-to-B residual is 0.0033 mm), angles 0.01°. Quoted document values carry their printed rounding (α catch/full draw ±0.05°, crank margin ±0.005 mm). `assumed`: a choice, not derived.
- `lever.grip_radius_mm` = the PlateArm point farthest from the lever pivot in the saved stow pose (227.462). This is the same definition that gave the old 228.96 (grip point B(−1.24, −5.86), HANDOFF). `simulated` from CAD geometry.
- Explained differences (each pins both values, so a move on either side turns the row back into drift):
  - nut pivot z: 17.0 in the sim, 16.0 in the CAD. Open item, resolves in CAD-02.
  - E: 35 `assumed` (Gabriel), 40 on the CAD card (also `assumed`). Resolves in CORE-03 after the fix #33 test.
  - limb width: 20 (Gabriel's rip decision) vs 25 in the CAD.
  - primary string: +20 mm (Gabriel) vs the CAD Load string.
- Values in `asbuilt_2026_11_30` that are not CAD readings: E 35 GPa `assumed`, limb width 20 and primary +20 from Gabriel's decisions, nut pivot z 17.0 kept per the lane brief. Everything else is copied from `frozen_2026_11_29` or read from the CAD as listed in the preset's `description`.

## Alternatives considered

The only judgement call was whether the derived symmetry rows (midarm −y band, −y cable post) should count as drift. Counting them keeps `asbuilt` at exit 1 until CAD answers. Marking them `explained` would give exit 0 now, but it would explain a difference nobody has confirmed as intended. I chose to count them as drift; the choice is logged in `ops/decisions/CORE.md` and can be reversed by adding one `EXPLAINED` entry.

## What I did not do or check

- The drift check compares parameters, not simulation outputs. Seen while running the chain: the stow sim puts the rear pin at catch at x −35.247 and at stow at −19.215, while the CAD has −35.21 and −19.178. That is a constant 0.037 mm offset coming from the draw-force brace position (brace_x_B −38.047). It is under any physical concern but is not flagged by the tool. It is a candidate for a later "sim output vs CAD" mode.
- The latch polygons (nut, sear and trigger profiles from the STEP study) are not compared with the CAD; only pivots, nut thickness and groove are. The 4 latch rows marked `pending` wait for CAD-02's snapshot.
- The default preset of `px2-twin run` is still `frozen_2026_11_29`. Switching it is for the supervisor (decision logged).
- The STR request `ops/requests/CORE-1796070253.md` (a `section_mode` for a ripped 20 mm strip) is outside CORE-01 and not done here. It needs its own task because it changes the schema.
- CAD-00's Preload pose (a re-solve that floats by −231.72 mm in x) is not read. Only the saved Load pose is used.
- The OneDrive files were only read; nothing was written there (WINDER rule).

## For the next lane

- Run `python -m tools.drift --preset <name>` after every CAD pass. `--json audit_out/drift.json` writes all rows; `--all-presets` checks every preset; `--strict` also fails on `pending`.
- Any new file in `data/cad_snapshots/` (CAD-02's snapshot, or a TRIG candidate) makes drift exit 3 until it is listed in `px2_twin/core/drift.py::KNOWN_SNAPSHOTS`, with a reader in `read_cad` if it is a CAD reading. This is deliberate. The test suite stays green either way, so other lanes are not blocked. TRIG: a new `trigger_v3_*.json` needs one line there (file a request to CORE).
- A new `DesignSpec` field must be added to `FIELD_MAP`, or `test_every_designspec_leaf_is_classified_once` fails.
- CAD: please answer `ops/requests/CAD-1796070246.md` (midarm pair offset, CableKnob-2 y, and the values listed there that the twin needs).
- CORE-02: as-built hand force is 108.7 N (`simulated`), above the 100 N North Star default.
