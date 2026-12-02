# Audit BAL-08 #5 — PASS

Branch `task/BAL-08`, commit `937e1218ed59d98ba528ab60e0cdfcf0730b3798`.
- Base `bd3f32e61625`.
- Audit #4 passed at `9d961449`. This round is `9d961449..937e1218`: merge `e03d76e9` of origin/main (CORE-37) plus a report commit.

Date 2026-12-02. Auditor AUD-W on WINDER.
- `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.
- Commands run from `C:\PX2work\wt\AUD-W` with `PYTHONPATH=.`.
- Logs are in `C:\PX2work\run\AUD-W.scratch\bal08r5\`.

Round 5. Audit #4 passed. Afterwards, the merge at 03:02 failed `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name` because CORE-37 was not yet on main.

The SUP note of 03:05 sets this round's scope: merge origin/main, run the bolt package and `tests/test_validation.py`, resubmit, "no other change; nothing in the audited results is reopened".

Per protocol I checked two things:
- that this round's diff is what SUP asked for;
- that the merge introduced no regression into the audited results.

## What it has to do (A.1, my words)

The audited bolt design is unchanged from audit #4. It must still:
- produce the same results once CORE-37's `CAD_INPUTS['bolt']` entry is on the branch;
- pass `test_cad_inputs_cover_the_cad_files_sims_name`.

No geometry, load, label or test may change.

## Assumptions: mine vs the builder's

| Item | Mine | Builder | Agree? |
|---|---|---|---|
| Change in BAL-08 paths since audit #4 | Should be the report only | Report only | yes. `git diff --stat 9d961449 HEAD -- px2_twin/sims/bolt docs/ballistics ops/reports/BAL-08.md` shows only `ops/reports/BAL-08.md`, +4 −3 |
| Upstream inputs the bolt reads | Unchanged | Unchanged | yes, details below |
| CORE-37 entry | `bolt` → `2026-12-01_asbuilt.json` + newest mass export | same | yes. This matches `design.NUT_SNAPSHOT` and `latest_cad_export()` |

### Upstream inputs (my check)

The merge brought in 12 non-ops files:
- CAD-03 snapshot, tools and reads;
- `CAD_CHANGES_2026-12-01.md`;
- `data/validation.json`;
- `docs/core/validation.md`;
- `core/validation.py`, which adds the 13-line guarded `CAD_INPUTS['bolt']` entry.

None of them is a sim, a preset, the engine or `cad_import`.

The bolt's two data lookups are unaffected:
- `load_snapshot()` defaults to the fixed `2026-11-29_baseline`, not "newest" (`core/cad_import.py:240`).
- `latest_cad_export()` picks the newest folder that holds a mass file. The only new export folder is `tools/`, which has none.

## Earlier findings

| # | Status | Evidence |
|---|---|---|
| Audit #4 O12 (full suite depends on CORE-37) | Closed | CORE-37 is on the branch (`15bfa3d` via `e03d76e`). `test_cad_inputs_cover_the_cad_files_sims_name` passes, and the rest of `tests/test_validation.py` passes too. |
| Audit #4 O10, O11 | Unchanged, still out of scope | No doc or result changed. |

## Findings

None.

## Checked and fine

- **Tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/sims/bolt tests/test_validation.py tests/test_drift.py tests/test_line_endings.py`:
  - 180 passed (180 dots, no F/E), rc 0, 3 min 33 s (`tests.log`);
  - this matches the report's "180 passed".
- **C. Reproduction after the merge.**
  - `PY -m px2_twin.sims.bolt.study frozen_2026_11_29 > study.txt`: identical to `docs/ballistics/bolt_study_frozen_2026_11_29.txt` except one trailing empty line from stdout capture.
  - `PY docs/ballistics/bolt_checks.py`: byte-identical to `bolt_checks.txt`.
- **F. Gaming.**
  - `git diff --name-only 9d961449 HEAD` touches no test, threshold, limits or preset file.
  - The CORE-37 change to `core/validation.py` came from main, audited under CORE-37, not authored here.
  - Since the base, the branch's own changes stay inside the lane's paths (`git diff --name-only bd3f32e6 HEAD`).
- **Merge.** The combined diff of `e03d76e9` shows no conflict hunks in bolt paths, and `git merge-tree --write-tree origin/main HEAD` is clean against current origin/main.
- **Report edits.** The +4/−3 lines say what happened:
  - acceptance 4 is restated with the CORE-37 blocker closed;
  - a new acceptance row 6 is added;
  - CORE-37 is marked merged;
  - the validation test is now passing.

  No result number changed.
- **Snapshot source.** `2026-12-01_asbuilt.json` is the only as-built snapshot with `latch_polygons.parts.NutV2-1`; `_asbuilt_2` and `_asbuilt_3` have none. So the CORE-37 entry and `NUT_SNAPSHOT` point at the right file.
- **Commit identity.** Both commits are `px2-winder@users.noreply.github.com`. No personal data.

## Not checked, and why

- **Full suite.** Not run, per protocol: it runs in `merge-audited` on MSI. Acceptance line 4's "full suite green" is confirmed there, not here.
- **EA sweep rerun (`bolt_bal03_ea_sweep.py`, ~170 s), dt convergence, part sanity (E), geometry, BAL-03 contact model.** These are untouched since audit #4, which reproduced the sweep byte for byte and checked convergence at ζ 0.2. The inputs they read did not change in this merge (see Assumptions). Per the re-audit rule they are not reopened.
- **SolidWorks.** Not opened. This is not a CAD task, and the bolt is not in the CAD.
- **Images.** None rendered. Nothing visual changed.

## Out of scope (do not change the verdict)

- **O10 and O11 from audit #4 stand.** Each applies only if its mass is picked:
  - O10: B154 sits at 0.95 × constant-load Euler at 600 kN, ζ 0.2.
  - O11: B400's steel tang is at 1.14 × at Kt 2.

  Both belong to BAL-05 once Gabriel picks a mass.
- **The CORE-37 guard in `core/validation.py` (`if (... / "bolt" / "sim.py").is_file()`)** becomes inert once this merges. Its own comment says a later CORE task can fold it into the dict. That is CORE's lane, not BAL-08's.
