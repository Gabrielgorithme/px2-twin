# Audit CORE-37 #1 — PASS
Branch `task/CORE-37`, commit `1219c278`, base `0ad332bd`. Audited 2026-12-02 by AUD-M on MSI.

## What it has to do (A.1, my words)
`data/validation.json` / `validation.evaluate` decides whether a sim is still `audited` by hashing its code and the CAD files it reads. Files the sim reads directly (outside the engine's `CadSnapshot`) are found only through the hand-written `CAD_INPUTS`. The `bolt` sim (BAL-08, extended by BAL-05) reads CAD files directly, so it needs an entry that covers every CAD file it can read, including a future export that would become the newest one. The entry must not break `test_cad_inputs_cover_the_cad_files_sims_name` on main, where `px2_twin/sims/bolt` does not exist yet. No test, check or existing entry may change. This is software. It has no load path, material or physical part, so audit sections D and E do not apply.

## Assumptions: mine vs the builder's
I listed the bolt package's file reads myself from `origin/task/BAL-05` (`77ca633`) before reading the builder's report. I grepped every non-test `.py` file in `px2_twin/sims/bolt` and read the call sites:
- `design.NUT_SNAPSHOT` = `data/cad_snapshots/2026-12-01_asbuilt.json`, used by `read_nut` in sim.py and study.py.
- `shot_energy.masses.latest_cad_export()`: the newest `data/cad_exports/<id>/` that holds `mass_properties.json`. Its `transforms.json` and the STL files named in it (`_part_B`) feed `read_guide` and `read_spring`. Used by sim.py, study.py and rail_study.py.
- `load_mass_model(design, cad)` (shot_energy, `cad_export="auto"`): the same export folder.
- `load_snapshot()`: the engine snapshot. `cad_snapshot_audited` already fingerprints it.
- `design.STR11_METRICS` = `docs/strings/cad_string_path_metrics.json`. This file is not CAD.
- No read of `2026-12-01_asbuilt_2`, `trigger_v3_*` or any `*_raw` export.

The builder's list matches mine. There are no differences to explain. shot_energy is in `BoltSim.requires`, so a change to `masses.py` code is covered by `chain_current`, not by this entry. That is correct.

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | None that warrant rework. | | |

## Checked and fine
- **Diff scope (F).** Only `px2_twin/core/validation.py` (+13), `docs/core/validation.md` (+1) and the report changed. No test, threshold, check or existing `CAD_INPUTS` entry was touched. `git diff 0ad332bd 1219c278 --stat`.
- **On the branch (bolt absent).** `CAD_INPUTS` keys are `latch_contact, shot_dynamics, shot_energy, stow_kinematics`; the guard keeps `bolt` out. `python -m pytest -q tests/test_validation.py tests/test_drift.py tests/test_line_endings.py`: exit 0.
- **On the scratch merge of current `origin/main` (`0d593c6`) + `1219c278` + `origin/task/BAL-05` (`77ca633`).** No conflicts, in `C:\PX2work\run\AUD-M.scratch\merge`. `CAD_INPUTS` contains `bolt`. `python -m pytest -q tests/test_validation.py tests/test_drift.py tests/test_line_endings.py px2_twin/sims/bolt`: exit 0. Main has moved 45 files since the builder's base; the result still holds.
- **Fingerprint content (C).** I computed it with my own script (`scratch/fp.py`, `PYTHONPATH=. python ../fp.py` from the merge). bolt has 103 files and shot_energy 102. The only difference is `data/cad_snapshots/2026-12-01_asbuilt.json`. `latest_cad_export()` returns `2026-11-30_v1`. Its `transforms.json`, `meshes/BoltGuide__Default.stl` (component `A. Slider-1/BoltGuide-1`) and `meshes/BoltSpring__Default.stl` (component `A. Handles-1/BoltSpring-1`) are all in the set. Of the 102 files in the only export folder with a mass file, none is left uncovered. This matches the report exactly.
- **The test catches a missing entry.** I replaced the guard with `if False:` on the merge, and `test_cad_inputs_cover_the_cad_files_sims_name` failed at line 557 with `('bolt', ["design.py: 'cad_snapshots'", … "data/cad_exports/" …])`. I then restored the file; `git status` is clean. So the entry is what makes the test pass, and the test was not bypassed.
- **The guard is not gaming (F).** The guard depends on the package folder being present (`sims/bolt/sim.py`), not on a test outcome. The test's subset assertion (`set(CAD_INPUTS) <= discovered sims`) still runs unchanged on main, and the coverage assertion still applies to bolt once it exists. Acceptance line 3 asked for exactly this kind of resolution: no edit to a test or check.
- **Provenance (H).** The report gives no numbers that need a label. The new doc line in "What the flag does not see" is accurate: `STR11_METRICS` is read in `sim.py` lines 69 and 81 on BAL-05.

## Not checked, and why
- **Full suite (acceptance line 4).** Not run. The auditor protocol forbids it; the single full run is `merge-audited` on MSI. The builder also did not run it, citing the 2026-12-02 lane rule. That line is therefore open until merge-audited runs.
- **`seed` / `record` with bolt.** Not run. bolt has no passed audit yet, so there is nothing to record. I did not test `_cad_inputs_at` against historical commits for bolt.
- **Alt branch `alt/CORE-37/b`.** Not run. The builder states it fails on main by construction, which is consistent with the mutation result above.
- **The bolt sim's own physics.** Out of scope; that is BAL-08 and BAL-05's audit.

## Out of scope (no effect on verdict)
- O1. The guard makes `CAD_INPUTS` depend on the filesystem. If BAL-08 or BAL-05 is ever merged without this branch, the coverage test fails on that merge, which is the right outcome. After the bolt package is on main, the guard should be folded into the dict literal, as the builder notes (request SUP-1796171618).
- O2. `docs/strings/cad_string_path_metrics.json` (STR-11 output) moves bolt results without moving the flag. It is documented and a request is filed. It deserves a real fingerprint mechanism for non-CAD cross-lane data, not only a doc line.
- O3. Merge order: BAL-08 and BAL-05 must merge after or with this branch.
