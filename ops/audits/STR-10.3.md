# Audit STR-10 #3 — PASS

Branch `task/STR-10`, commit `d5379f5`, base `efb8a89`, audited 2026-12-01 by AUD-M2 on MSI.

This re-audit follows `ops/audits/STR-10.2.md` (PASS). SUP sent the task back at 13:39 for a merge conflict with main. The builder then:
- merged origin/main into the branch (STR-11's `length_kink_y` in `draw_force/sim.py`);
- changed the citation to the merged CAD-09 snapshot;
- added two tests;
- reran the study;
- rewrote the E 35 cushion-bound sentence.

Scratch: `C:\PX2work\run\AUD-M2.scratch\str10r3\` (this round); `...\str10\` and `...\str10r2\` (rounds 1 and 2). Unless stated otherwise, commands run from the clone root `C:\PX2work\wt\AUD-M2` with `PYTHONPATH=.` and the task's interpreter.

The merge is clean. `_solve` at HEAD is main's `_solve` plus exactly the root and tip code audited in rounds 1 and 2.
- **Default output.** It is byte-identical to the base on all 10 default paths, including STR-11's new `kink_y` and `length_kink_y` paths on both presets.
- **Study.** All 55 cases reproduce with zero differing leaves.
- **Doc tables.** They are the generator's output verbatim.
- **New tests.** Both fail when the thing they guard is broken.
- **String path.** The root option runs with STR-11's string path, as the report tells STR-03 to do.

I found nothing that needs rework.

## What it has to do (A.1, my words)

Unchanged from audit #1. The notes in `str10\A_notes.md` were written before I read any report.
- **The limb.** The 5.0 mm GFRP limb works as a lever through its holder. Its axis is at 15.000° and its mid-plane passes through B(−286.43, 72.74) at s = 0.
- **The tip load** bends the limb toward −n.
- **The fulcrum** is the CylLimbRetainer's R 100 crown, on the −n face:
  - apex s 15.343, n −2.150;
  - crown face s 10.73–19.96;
  - R 1 blends out to s 9.77 / 20.91.
- **The tail reaction** is taken by the RearLimbHolder flat on the +n face (s −56.3 to −43.0, n +2.500).
- **On the +n face over the crown:**
  - the TPU cushion, with 0.50 mm intended preload (Gabriel);
  - the M3x6 head, 0.50 mm off the straight face.
- **The crown squeeze** of 0.35 mm is also intended preload.
- **Contacts** are one-sided and walk as the root rotates.
- **The tip** is gripped over the last 20 mm: 212 free, 20 rigid, axle offset (10, 7.76).
- **How it must be solved and judged.** Solved inside the whole mechanism at every draw position, at E 30 / 35 / 40, at full draw and at the rear stop. Judged against 517 / 600 N and 1.0 %. Nothing is fixed here.

New this round: main now carries STR-11, a second string path (`length_kink_y`). The merge must leave every default path of draw_force bit-identical. The root and tip options must still work on the new path, because the report tells STR-03 to combine them.

## Assumptions: mine vs the builder's

No change since audit #1; the table there stands.

The merged snapshot `data/cad_snapshots/2026-12-01_asbuilt_2.json`, key `limb_root`, gives the same values as `RootGeometry` for all four limbs:
- crown R 100.0, apex 15.3429 / −2.15, blends 9.7733 / 20.9126, blend R 1.0;
- rear flat n 2.5 over s −56.3..−43.0;
- cushion flat n 2.0 over s 8.4345..15.4345, body s 3.4345..20.4345;
- head n 3.0 at s 11.9345;
- opening 4.15, squeeze 0.85;
- clamp y +72.7404 / −72.8404.

I read these from the file myself, and the builder's new test checks them. The task did not touch the snapshot (`git diff efb8a89 HEAD -- data` is empty).

## Earlier findings: were they fixed?

Audit #1 had four findings. Audit #2 confirmed all four fixed and passed the task. They are still fixed: every case and table they concerned reproduces unchanged (below).

Audit #2 made two out-of-scope notes:

| Note in audit #2 | Status |
|---|---|
| The doc still said "CAD-09 in rework" | **Done.** root.py, root_study.py (and so the JSON's `geometry_provenance`) and root_model.md cite `2026-12-01_asbuilt_2.json` key `limb_root`. The new test `test_geometry_is_the_merged_cad09_snapshot` guards it. |
| At E 35, 50 × 15 is about 15 N under the 100 × 15 bound | **Done.** The recommendation now says to take the E-scaled estimate (about 553 N) or obtain a valid run, not 50 × 15. See the out-of-scope note on the bias of that estimate. |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | None. | | |

## Checked and fine

- **Default unchanged after the merge (acceptance 1).** I hashed the full JSON dumps at base `efb8a89` (`git archive`) and at HEAD on these paths, for `frozen_2026_11_29` and for `cad_baseline`:
  - `SIM.run`;
  - `solve_at_string_x` at x −60 / −120 / −183 / −185.5 / −190 / −200, with no kink argument, with `kink_y=3.5236`, with `length_kink_y=3.5236`, and with both (`kink_y=2.0`, `length_kink_y=3.5236`).

  All 10 hashes are identical. At HEAD, `run_with` without options gives the same bytes as `solve_at_string_x` on every path, and returns `extras = None`.
  - Frozen: `bd6950e9…`, 517.012 N, 19.762 J, 1.0004 %. This is the same hash as round 2.
  - cad_baseline: `68b890ad…`, 1053.531 N, 44.409 J, 1.1898 %.

  Command: `python -I -c "import sys; sys.path.insert(0,'.'); exec(open(r'<scratch>/str10r3/tools/dump_default3.py').read())"`, run once in `str10r3\base_efb` and once in the clone. Outputs: `dump_base.txt`, `dump_head.txt`.
- **The merge itself.** `git diff efb8a89 HEAD -- px2_twin/sims/draw_force/sim.py` contains only the root and tip plumbing that audits #1 and #2 reviewed, plus `length_kink_y` in `run_with`. STR-11's hunks are main's, unaltered. Since `7b21c31` (audit #2), root.py changed only in a docstring and a comment, and root_study.py only in a docstring and the provenance string. HEAD merges cleanly into today's origin/main `78189ed` (`git merge-tree` exit 0).
- **Reproduction (C).** I ran `python -m px2_twin.sims.string_opt.root_study --out <scratch>\str10r3\study_rerun.json --workers 4` (about 14 min on MSI) and compared it leaf by leaf with the committed `docs/strings/root_model_results.json`:
  - 55 / 55 cases match, with 0 differing leaves (`runtime_s` ignored) and no top-level difference;
  - the run log is identical line for line except for run times.

  Script: `python -I <scratch>\str10r3\tools\compare_study.py docs/strings/root_model_results.json <scratch>\str10r3\study_rerun.json`. Output: `compare_rerun.txt`.
- **Doc = generator.** `python -m px2_twin.sims.string_opt.root_tables docs/strings/root_model_results.json`: all 295 non-blank generator lines are verbatim in root_model.md. Its output is byte-identical to round 2's (`str10r2\tables_committed.md`). The only table rows in the doc that the generator does not print are the STR-05 comparison table in §2, which is hand-made and was reviewed in rounds 1 and 2.
- **The new tests bite.** I ran each in a mutated copy of HEAD:
  - Crown apex 15.3429 → 15.3439 in `RootGeometry`: `test_geometry_is_the_merged_cad09_snapshot` and `test_geometry_matches_cad09` fail (`str10r3\mutA`).
  - `length_kink_y` dropped from the `run_with` call: `test_run_with_passes_the_string_path` fails (`str10r3\mutB`).
- **The root option works on STR-11's string path, as the report tells STR-03.** I ran `run_with(..., length_kink_y=3.5236)` on frozen, rigid and with root + tip. Results are `simulated`, E is `assumed`, and these are my scratch runs:

  | E 35 / E 40, full draw | Rigid | Root + tip | Root + tip, TPU 50 × 5 | Root + tip, screw stop |
  |---|---|---|---|---|
  | Force at the nut, N | 511.8 / 584.9 | 505.6 / 577.8 | 515.9 / 588.2 | 552.7 / 631.6 |
  | Rear stop, N | 630.3 / 720.4 | 617.4 / 705.6 | 628.5 / 716.8 | 672.6 / 768.6 |
  | Strain, bending, % | 1.005 | 0.975 | 0.996 / 0.994 | 1.072 |

  - Every sweep starts at the brace and closes W − ΔU within −0.7 to −1.9 mJ.
  - Lp0 is 164.810, the STR-11 value.
  - The root deltas match those on the default path: −6.2 N here against −6.5 N.

  Command: `python <scratch>\str10r3\tools\kink_combo.py 35 <out.json>` and `... 40 <out.json>`. Logs: `kink_combo_E35.log` / `_E40.log`.
- **Gaming (F).**
  - `git diff --name-only efb8a89 HEAD` lists 12 files. All are in the STR lane (`px2_twin/sims/draw_force/`, `px2_twin/sims/string_opt/`, `docs/strings/`) or the task report and its archive.
  - No existing test, threshold, check, tolerance band, preset or snapshot is changed; the only test changes are the two new tests.
  - The validity flag still uses draw_force's own end-of-sweep test and STR-01's 0.01 J.
- **Provenance (H).**
  - Results are `simulated`. E, the TPU modulus and width, and the axial reaction point are `assumed`.
  - The geometry is "nominal CAD geometry", with the snapshot key cited.
  - The 553 N E-scaled figure is called "an estimate, not simulated".
  - Nothing is called measured or validated.
- **Hygiene.** All task commits are authored and committed by `px2-winder@users.noreply.github.com`. The diff contains no credentials, personal addresses or user paths. Line endings are unchanged: every changed file is CRLF at `7b21c31` and at HEAD, as the builder's session note says.
- **Physics.** The root code is unchanged since round 1, so my independent root solver's agreement with the builder's model still stands (`str10\indep_root.py`). At E 35, full draw, it gives contact s 19.989, rotation 4.410°, lift 0.862 mm and strain 0.9715 %.
- **Tests.** `python -m pytest -q -p no:cacheprovider` at `d5379f5` on MSI: exit 0, 417 pass marks, 0 F, 0 E, about 19 min (`str10r3\pytest_full.log`). That is the same count as the builder's log. The clone was clean afterwards.

## Out of scope, does not change the verdict

- **The E-scaled 553 N for TPU 100 × 15 at E 35 is biased low, and "the screw stop is larger" is a tie, not established.**
  - The builder's own valid cushion cases show the E 35 force above the E 40 force × 35/40, and the gap grows with cushion stiffness:

    | Cushion stiffness, E_TPU × width (MPa·mm) | 125 | 250 | 500 | 750 |
    |---|---|---|---|---|
    | E 35 force minus scaled E 40 force, N | +0.65 | +1.23 | +2.18 | +2.92 |

  - Extrapolated to 1500 (`assumed`), the gap is about +5 N, so 100 × 15 at E 35 would be about 558 N. That equals the screw stop's 557.8 N within about 1 N.
  - The screw stop still leads at the rear stop: 653.5 N against an estimate of about 650 N. It also leads in strain: 1.077 % against about 1.075 %.
  - Nothing moves today: STR-03 takes the larger of all the bounds, and they tie.
  - Once CAD fixes the screw, the cushion bound governs at E 35. STR-03 should then add about 5 N to the scaled estimate or get a valid 100 × 15 run, and not use 553 N as is.
  - Numbers: `root_model_results.json`, cases `root+tip_tpu*_E35/E40`.
- **The CAD string path (STR-11) with the root, for STR-03.** On the CAD's string at its nut, root + tip with the head as a stop gives 631.6 N at full draw and **768.6 N** at the rear stop at E 40. That rear-stop value is above the 746.8 N the study reports on the default string. These are my scratch numbers, `simulated`, and not part of this task's acceptance. STR-11's hook-seated states (598.5 N at E 35 on the outer hook face) were not combined with the root by anyone. That combination belongs to STR-03.
- **Carried from audits #1 and #2, still open for STR-08 and CAD:**
  - The limb bears on the R 1.0 front blend at about 27 N/mm (E 40, rear stop). Hertz p0 is about 300 MPa, `assumed`.
  - The limb lifts 0.55–0.91 mm against the 0.50 mm gap to the M3 head.
  - With a stiff cushion, the brace pose is set by the cushion pinch alone.

## Not checked, and why

- **SolidWorks.** Not opened. This is not a CAD task, and the merged and audited CAD-09 snapshot equals the twin's values.
- **STR-11's physics** (the string-path model itself). It was audited under STR-11. Here I checked only that its default paths are bit-identical after the merge and that the root option runs on its path.
- **Main's code outside draw_force** (CORE, BAL, VIS changes brought in by the merge). Exercised only through the full suite.
- **Which E 35 brace equilibrium is physical for TPU 100 × 15**, and why the refine-4 / refine-8 meshes stall. Not re-investigated; unchanged since round 2, and declared in the doc. As in round 2, I accept the twice-halved mesh as holding in value over 51.5–145.61 mm of draw, not as a complete sweep.
- **The E 35 100 × 15 value.** I did not run it; the ~558 N above is an extrapolation, labelled `assumed`.
- **Not modelled by the builder, and not required by the task:** the right side's mirror plane, the upper limbs as separate cases, friction, 3D effects across the width, and the latched position with the root.
- **The 236k-line results JSON.** Compared by value only; I did not inspect its formatting.
- **The builder's own scratch files** (`C:\PX2work\run\STR.scratch\...` on Winder). Not readable from MSI; I reproduced the claims from the repository instead.
