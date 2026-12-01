# Audit CORE-01 #1 — REWORK

Branch `task/CORE-01`, commit `9dc446d`, base `2561a6e`, 2026-11-30, auditor AUD-W on WINDER.
All commands run from the audited clone root (`C:\PX2work\wt\AUD-W`) with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` (written `python` below). Audit scripts are in `C:\PX2work\run\AUD-W.scratch\`.

The tool finds the known drift, the frozen files are untouched and the builder's numbers reproduce. It is sent back because the CAD readers look for the values the twin already has: when the CAD moves away from one of them, the tool either stays silent (exit 0 demonstrated) or dies with a traceback instead of reporting the drift. That is the one thing a drift detector must not do.

## What it has to do (A.1, my words)

After each CAD pass, take every twin parameter that describes something drawn in SolidWorks, put the CAD value beside it with the place it was read, and fail loudly (non-zero exit) on any difference nobody has explained. It must do that for CAD changes nobody has announced yet, not only for the ones already written in the change log. It must report the known case (crank 85.0 / midarm 126.75 in the preset, 86.4 / 125.4 in the CAD), must not touch frozen presets, and must put corrected values in a new preset. A value it cannot read must be visible as not compared, never counted as agreeing.

## Assumptions: mine vs the builder's

Mine, from `CAD_CHANGES_2026-11-29.md` (both copies; section 1 is the same in both), the two 2026-11-30 snapshots and `schema.py`, before reading the report:

| Item | Mine | Builder | Difference |
|---|---|---|---|
| Frame | B = SolidWorks world in Load; P differs by 5.24 | same; envelope landmark residual 0.0033 mm, +5.24 hint rejected in the snapshot | none |
| Crank R / midarm L | 86.4 / 125.4 from the SolidWorks dimensions | read from `source_dims`, cross-checked with CAD-00 | none |
| α stow / catch / full draw / rear stop | 7.01 / 28.2 / 133.6 / 139.7° | derived rows, same values | none |
| Midarm plate at the rear pin | 2.5 mm (change log §4) | 2.5, read from the faces carrying the rear-pin bore (0.5…3.0) | none; I re-read the faces |
| Nut | 6.8 thick, groove 3.0, floor z 22.5, pivot z 16.0 in CAD vs 17.0 in the sim | same; pivot kept as an explained difference | none |
| Carriage dx, stow Rc, stow arc | should come from the CAD pin positions (rear and front pin at stow are in the CAD-00 snapshot) | dx and arc quoted from documents; Rc from an arc searched by its expected radius | finding 3 |
| Slot width, slot z, dowel Ø | read from the plate geometry | read from arcs selected by the expected radius / expected z | findings 1 and 2 |
| Grip radius | where the hand acts; old value 228.96 at grip point B(−1.24, −5.86) | farthest point of PlateArm from the pivot, 227.462 | finding 4 |
| Limb width, E, primary string | twin differs from CAD on purpose (Gabriel's decisions) | 3 explained rows that pin both values | none |
| Materials (nut, sear) | the CAD assigns materials; a counterpart exists | classed "no CAD counterpart" | finding 5 |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **A real CAD change gives exit 0.** `front_curve_R` is read by searching MidPlateV2 for an arc of R 14.9 ± 0.005 about c0 and adding 2.1. If the CAD curve changes, no such arc exists, the reading is absent, the row becomes `pending`, and `pending` does not count without `--strict`. Same mechanism for `midarm_attach_offset` (`carriage.qx/qz`, searched as an R 1.55 bore within 1 mm of the pin z) and `bolt_groove_width` (only read if exactly 2 inner faces). Acceptance 4 ("returns non-zero on unexplained drift") is not met for these fields. | Scratch copy of the snapshots with the inner wall R 14.9 → 15.9 (CAD Rc 18.0 against twin 17.0) and the two known asymmetries removed: `stow.Rc_mm` `pending`, counts match 55 / pending 7 / drift 0, **`RESULT: no unexplained drift`, exit 0**. With the asymmetries left in, the exit stays 1 but no row names Rc. | `python C:\PX2work\run\AUD-W.scratch\check2.py` (last line), or `python C:\PX2work\run\AUD-W.scratch\mutate.py` (line `front_curve`) |
| 2 | **Other CAD changes crash the tool instead of being reported.** `slot_width` = 2 × the radius of arcs selected as R 2.1 ± 0.005; `dowel_d` = 2 × the radius of a circle selected as R 1.5; `rear_slot_z` / `front_slot_z` from arcs selected within 0.5 mm of z 6.0 / 17.0; the midarm bands from holes within 0.02 mm of the slider pin. These readings can only return the expected value or raise. No drift row, no `--json` output, only `IndexError: list index out of range`. The process exit is 1, so it is not a silent pass, but the tool does not say what drifted, and "twin 4.2 \| CAD 4.2 match" on the unmodified CAD is true by construction, not by measurement. | Four scratch CAD changes, each an `IndexError` traceback: slot width 4.2 → 4.4; rear slot z 6 → 7; crank-pin bore Ø3 → Ø4; midarm rear bore 1.5 mm off the slider pin. (Front slot z 17 → 18 also crashes in `mutate.py`.) | `python C:\PX2work\run\AUD-W.scratch\mut_one.py slot_width C:\PX2work\run\AUD-W.scratch\m_slot_width` then `python -m tools.drift --snapshot-dir C:\PX2work\run\AUD-W.scratch\m_slot_width --preset asbuilt_2026_11_30 --quiet`; same with `rear_slot_z`, `dowel`, `midarm_bore` |
| 3 | **The CAD-00 front pin is in the snapshot and is not read, although the code and the doc say it is.** `KNOWN_SNAPSHOTS` says "rear/front/crank pin", `docs/core/drift.md` says "rear, front and crank pin at stow"; `read_cad` reads only the rear pin, the crank pin and the pivot. `carriage.dx` and `stow.arc_deg` are compared with constants typed into `drift.py` from documents, and `stow.Rc_mm` with the arc of finding 1, while the report states that documents are used "where no snapshot carries a value". The front pin gives all three from the CAD itself. | CAD-00 `load_saved_pose.front_pin_B_xz` = (1.2853, −4.1127), rear pin (−19.1777, 6.0). Pin spacing 22.8254 mm against the twin's √(20² + 11²) = 22.8254. Distance from c0 (−15.21, 0) = 17.0003 (Rc 17.0). Arc angle 104.0° (104.0). These agree today; the tool would not notice if they stopped agreeing. | `python C:\PX2work\run\AUD-W.scratch\check2.py` (first two lines); `grep -n "front_pin" px2_twin/core/drift.py` returns only the document constant `front_pin_C` |
| 4 | **`lever.grip_radius_mm` 227.46 is presented as read from the CAD and as "the same definition that gave 228.96"; that equivalence is an assumption and its only source argues against it.** The CAD number is the outline corner farthest from the pivot, B(−3.042, −10.746). `TRANSLATION_SHEET.md` line 38 gives the old grip point as B(−1.24, −5.86) and, in the same row, the stowed lever tip at x −1.82, so the old grip point was not on the lever outline as that row describes it. The drift row then reports `match` because the preset value was produced by the same reader. Standard H / CLAUDE.md: the label must be true. | 228.96 → 227.46 is −0.66 % on the lever arm, i.e. 108.7 N instead of about 108.0 N hand force (`simulated`), right at the North Star's 100 N question. Preset `description`: "Changed, each read from the CAD: … grip radius 228.96 -> 227.46". Report: "`simulated` from CAD geometry". | `python C:\PX2work\run\AUD-W.scratch\check2.py` (line `PlateArm farthest sampled pt`); `grep -n "grip point" "C:\Users\gabri\OneDrive\PX2\Handoff_2026-11-29\TRANSLATION_SHEET.md"` |
| 5 | **Two fields with a CAD counterpart are classed as having none.** `latch.nut_material_name` and `latch.sear_material_name` are `NotCad("material", "…CAD materials not read by any snapshot yet")`. A counterpart that exists but is not read is the tool's own definition of `pending`. As classed they are in neither the compared list nor the pending list, and `--strict` does not see them. Acceptance 2 says every value with a CAD counterpart. The same tool does compare the limb E with the CAD material card. | 2 fields of the 46 "no counterpart". The change log names CAD materials (§4: PlateMidarmV2 7075-T6). | `python -m tools.drift --preset asbuilt_2026_11_30 \| grep -i material` prints only the limb E row |
| 6 | **No test exercises a reader.** Every "detects a CAD change" test edits the `readings` dictionary after `read_cad` has run (`r2["crank_R"].value = 86.5`, `r2["nut_pivot"].value = …`). No test changes a snapshot file, so findings 1 and 2 pass the suite. Standard, software: tests must fail when the feature is broken. | 14 drift tests, 0 that modify snapshot content (the only file-level test adds an unknown file name for the exit-3 gate). | `grep -n "value = " tests/test_drift.py`; `python C:\PX2work\run\AUD-W.scratch\mutate.py` |

What a fix has to achieve (the lane chooses how): each reading found by where the feature is (which part, which loop, which hole), with its size and position then reported whatever they are; a `Cad` field whose reading is missing counts as a failure, not as `pending`; no uncaught exception on a changed snapshot; tests that mutate snapshot copies for each reader; the front pin read; grip radius labelled for what it is; the two material names moved to `pending`.

## Checked and fine

- **Acceptance 1.** `python -m tools.drift --preset frozen_2026_11_29` prints `lever.crank_radius_mm twin 85 | CAD 86.4` (source `D6@Sketch1@PlateArm`) and `lever.midarm_length_mm twin 126.75 | CAD 125.4` (`D14@Sketch1@PlateMidarmV2`), exit 1. Counts reproduce: frozen 40 match / 16 drift / 4 explained / 6 pending / 5 info; asbuilt 54 / 2 / 4 / 6 / 5, exit 1.
- **Acceptance 3.** `git diff --stat 2561a6e HEAD` shows 7 files, all new except 9 lines added to `px2_twin/cli.py`. No frozen preset, no existing test, no threshold and no check definition is touched (standard F). The new preset differs from `frozen_2026_11_29` in the 8 fields the report lists.
- **Explained rows pin both sides.** Moving either the twin or the CAD value turns the row back into `drift` (tests, and my `lever_pivot` / `crank` mutations).
- **Mutations that are detected:** crank dimension 86.4 → 87 (2 new drift rows), rear stop x −183.52 → −182 (2), OutPlate y range (1), nut faces ±3.4 → ±3.5 (1), lever pivot z (3), liner gap closed to 8.5…9.5 (1). `python C:\PX2work\run\AUD-W.scratch\mutate.py`.
- **Independent re-read of the snapshot values:** midarm faces carrying the rear-pin bore are 0.5 / 3.0 (+y plate) and −2.0 / 0.5 (−y plate); CableKnob centres y +27.677 / −27.777; liner faces 8.0 and 10.0; PlateArm max x −3.042. All equal to the tool's readings.
- **Document quotes** (carriage plate 1.9, closer rod C(5.32, 11), string seat C(−2.8, 19.5), flats 3.0, across flats 4.1, bore 3, limb 25 × 5, EX 40 GPa, string half-lengths 166.50 / 165.02, clearance 0.05, front-pin boss C(20, 11), groove floor z 22.5) are each present in the cited file.
- **Chain table in the report reproduces exactly** (`python -m px2_twin.cli run --preset <p> --out …`, all `simulated`): hand force 100.9 → 108.7 N, lever angle at full draw 140.5 → 133.7°, Winkler dowel bending 152.9 → 187.5 MPa, flank 27.44 → 28.91 MPa, crank margin 1.08 → 1.13 mm, nut/sear Hertz 1661 → 1624 MPa (`assumed`), same 2 latch FAILs on both presets.
- **`derived:crank_pin_stow_B` tolerance** 0.0273 mm: residual 0.0158 mm, derived from the 0.0035 mm pivot rounding and logged in `ops/decisions/CORE.md`. It is a new check, not a loosened one, and the frozen preset still fails it by 1.38 mm. Not gaming.
- **Stale gate.** An unknown file in the snapshot folder gives exit 3; `--allow-stale` overrides (test, and seen in my scratch runs).
- **Commit identity.** All 10 commits in `2561a6e..HEAD` carry `px2-winder@users.noreply.github.com` as author and committer. No personal address in any file (`grep -rIl gmail . --exclude-dir=.git` is empty).
- **Tests.** `python -m pytest -q tests/test_drift.py`: 14 passed. Full suite: 43 passed, exit 0, as the report says.
- **`--all-presets --json`** runs on the 5 presets and writes the JSON (to my scratch folder).
- Decisions and the CAD request exist (`ops/decisions/CORE.md`, 4 CORE-01 entries; `ops/requests/done/CAD-1796070246.md`).

## Out of scope, no effect on the verdict

- The −y midarm plate reads as the mirror of the +y plate shifted by exactly +1.0 mm in y (face levels −5.95 / −5.0 / −2.95 / −2.0 / 0.5 against 0.5 / 3.0 / 6.0 / 6.95). That looks like a mate or part error in the CAD rather than an intended asymmetry. The builder filed it; keeping the row red is the right call.
- The CAD crank reaches 139.69° at the rear stop; the twin's `lever.max_cad_angle_deg` is 135. The tool shows this as `info` (a rule, correctly not edited). The sim checks the angle at full draw only (133.7°, 1.3° margin, WARN). Someone should decide whether the rear-stop angle belongs in a check; that is CORE-02 or the supervisor.
- As-built hand force 108.7 N (`simulated`) is above the North Star's 100 N default. The builder flagged it for CORE-02.
- `asbuilt_2026_11_30` keeps `out_bore_outer_y_mm` 14.5 and `mid_bore_inner_y_mm` 4.5, values from before the slider change of change log §4. They are honestly `pending`, but they feed `slider_beam`, so the 187.5 MPa as-built figure rests on pre-change slider extents and on a mirrored midarm band. The preset `description` does not list them among the values kept.
- `px2-twin drift` imports `tools.drift`, which is not part of the installed package; it works only from the repository root. Documented by the builder.
- `test_known_snapshots_cover_the_repo_or_cli_says_stale` accepts exit 3 or exit 1 depending on the folder. It cannot fail on a wrong classification; the reason is written in the decisions log.

## Not checked, and why

- **SolidWorks itself.** WINDER has no CAD access. The three snapshot files are taken as true; my only check on them is that the envelope and CAD-00 agree with each other and with the change log.
- **Whether each document value still holds in the CAD today.** Flats 3.0, across flats 4.1, bore 3, carriage plate 1.9 and the string seat come from the 2026-11-29 handoff; change log §4 altered the sliders afterwards. Only a CAD read can settle them.
- **Latch polygons, nut stop angles, trigger finger radius, nut/sear contact radius.** Not compared by the tool (`pending`), so nothing to audit.
- **The Preload pose** in CAD-00. The tool does not read it and neither did I.
- **The simulations behind the chain table.** I reran them and the numbers match the report; I did not audit the sims.
- **Convergence (D).** Nothing is integrated. The one sampled quantity, the lever reach, falls on a segment end point (my end-point-only read gives the same 227.462), so the 400-point arc sampling does not affect it. I did not test sampling sensitivity for other part shapes.
- **Screenshots.** The deliverable is a text CLI; its output is quoted above instead.
- Nothing was skipped in the test suite, but note its cost: `python -m pytest -q` gives 43 passed, 1 warning in 562.55 s (9 min 22 s) on WINDER. The latch tests take 135 s and 91 s. One of my runs was cut at the 10-minute limit of my own tooling while the chain runs were going at the same time; the rerun alone passed.
