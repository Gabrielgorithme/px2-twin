# Audit CORE-05 #2 — REWORK

Branch `task/CORE-05`, commit `dbf6c6f3f2db5d7e78c3996475872e19be328296` (base `afca5004174d`). Auditor AUD-M2 on the MSI, 2026-12-01. Commit identities: all 18 commits in `afca5004174d..HEAD` are `px2-winder <px2-winder@users.noreply.github.com>`, author and committer (`git log --format='%an %ae %cn %ce' afca5004174d..HEAD | sort | uniq -c`).

Scratch, nothing on the branch modified:
- `C:\PX2work\run\AUD-M2.scratch\p`: clone at `dbf6c6f`, used for probes and mutations, restored with `git checkout -- .` after each one.
- `C:\PX2work\run\AUD-M2.scratch\m`: simulated merge. origin/main `88f55eb` merged with `dbf6c6f`, a fake `ops/audits/CORE-05.9.md` PASS added, the hook's two steps run (`seed`, then `record --task CORE-05 --commit dbf6c6f --at-merge`), merge amended. `seed` took 11.6 s and `record` 1.2 s (measured). The only registry difference from the branch's file is `generated_from.ref`.

Interpreter: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` (`py` below), run with `PYTHONPATH=.` from the scratch clone. This is a software task. The physics numbers below are engine outputs I reran (`simulated`) or CAD-derived inputs (`assumed`, the twin's own label). Timings are `measured`.

## What it has to do (A.1, my words)

- `data/validation.json` records, per engine sim, the audit(s) that passed its code and the CAD that audit ran on.
- Engine and API expose a per-sim flag the viewer can read.
- The flag must drop when either of two things is no longer what was audited:
  - **the code that produces the sim's numbers**: the package plus the computing modules it imports;
  - **the CAD the sim's numbers come from**: the engine snapshot plus every CAD file the sim reads directly.
- Upstream sims propagate through the chain.
- The record must be true: only audits that really reviewed the sim are credited.
- Wording: "audited", never "validated".
- Software standard: the tests fail when the feature is broken.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Verdict |
|---|---|---|---|
| CAD files shot_energy reads in `SIM.run` | `shot_energy/sim.py:96` calls `load_mass_model(design, cad)` with `cad_export="auto"`, which resolves to the newest `data/cad_exports/<id>/`. `masses.py:205-209` reads `mass_properties.json`, `groups.json` and `transforms.json`. **`masses.py:173-185` (`_mesh_xy_load`) reads the binary STL meshes** named in `transforms.json` (`meshes/25mm_Limb__Default.stl`, `LimbClamp`, `ExtLimbClamp`, `LimbClampSpacer` and their mirrors). They are called from `_apply_cad_tip_limb` (`masses.py:337, 350`) and set `limb_tip_rigid_length` and `cad_tip_clamp_grip`. | `CAD_INPUTS["shot_energy"]` = the three JSON files only. The doc says `CAD_INPUTS` covers "the CAD files a sim reads directly". | **Differs: Finding 1.** |
| CAD files latch_contact reads | `asbuilt_geometry.py:34` reads `2026-12-01_asbuilt.json`. `trigger_v3.py:123` reads the keep-out. `sim.py:1980-2037` reads profile specs from `data/cad_snapshots/`; the only preset that names one names `trigger_v3_candidate.json`. | `2026-12-01_asbuilt.json`, `trigger_v3_*.json` | Agrees. A spec file under another name, set by overrides, is not covered; that falls under O2 (preset and overrides). |
| CAD read by draw_force, stow_kinematics, carriage_statics, slider_beam | Grep of non-test code for file reads (`read_text`, `read_bytes`, `open(`, `json.load`, `__file__`, `DATA_DIR`, `cad_exports`, `cad_snapshots`): none. `draw_force/root.py` names `2026-12-01_asbuilt_2.json` in docstrings only. | none | Agrees. |
| Code of a sim | Package plus imported `px2_twin` modules. `sections.py` sets draw_force's stiffness. `frames.py` and `cad_import.py` are used by all sims. | Static import closure, minus `CORE_INTERFACE` (`schema.py`, `registry.py`, `engine.py`, `paths.py`) | Agrees with my reading. The interface exclusion is the compromise audit #1 pointed to, and it is disclosed. No sim imports `engine.py` in its `SIM.run` path: grep shows only `masses.py:958` (`main`) and `study.py:51`. |
| Credit | Board lanes and owns; each branch's own diff | `merge-base..commit` diff plus owning lane, or `audits_sims` | Agrees. |
| Frame, units | n/a (no geometry produced) | | |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **A changed CAD file that shot_energy reads leaves shot_energy `audited`.** The engine run of shot_energy reads the limb and clamp STL meshes of the newest CAD export (`masses.py:173-185`, called at `:337` and `:350`). They set `limb_tip_rigid_length`, which feeds the tip rigid mass and the virtual mass. `CAD_INPUTS["shot_energy"]` hashes only `mass_properties.json`, `groups.json` and `transforms.json`, so an in-place change to a mesh is not seen. This fails acceptance line 1 ("a sim whose … CAD snapshot changed since its audit shows as not validated"). It also contradicts the doc ("plus the CAD files a sim reads directly"). The guard test added for audit #1's O5, `test_cad_inputs_cover_the_cad_files_sims_name`, cannot catch this: it only asserts that a sim naming a CAD folder has *some* `CAD_INPUTS` entry, and the mesh path comes from `transforms.json` data, not from a string in the code. A deleted mesh is not seen either: `_mesh_xy_load` returns None and the value silently falls back. | Scratch edit: `meshes/25mm_Limb__Default.stl` vertices × 1.02. frozen_2026_11_29 on 2026-11-29_baseline:<br>`limb_tip_rigid_length` **50.00 → 55.24 mm** (assumed, CAD-derived)<br>`m0_g` **0.48539 → 0.48583 g** (simulated)<br>`dry_fire_nock_mps` **147.37 → 146.40 m/s** (simulated)<br>`dry_fire_rigid_bound_mps` **283.46 → 283.34** (simulated)<br>Full shot_energy result sha `378f727f…` → `1061ab95…`.<br>Flag after the edit: **shot_energy `audited`, audit_current True, reasons []**. | In `C:\PX2work\run\AUD-M2.scratch\p`:<br>`PYTHONPATH=. py ..\mesh_probe.py` (baseline)<br>`py ..\stl_scale.py data/cad_exports/2026-11-30_v1/meshes/25mm_Limb__Default.stl 1.02`<br>`PYTHONPATH=. py ..\mesh_probe.py` (after the edit)<br>`git checkout -- data` |

What would make this a pass:
1. Cover every file shot_energy reads from the export: at least `data/cad_exports/*/meshes/*.stl`. Hashing the whole newest export folder is simpler and on the safe side.
2. Add a test that edits one of those meshes in a copy and expects `changed`.
3. Correct the doc's `CAD_INPUTS` sentence. Say in the doc what the CAD scan test checks and what it cannot check (paths built from data).
4. Reseed if the registry format changes, and rerun the suite.

## Earlier findings (audit CORE-05.1): each checked

| # | Status | Evidence |
|---|---|---|
| 1 own-diff crediting | **Fixed** | The registry credits latch_contact to TRIG-11 only and draw_force to STR-10 only; CORE-19 and BAL-02 no longer appear against packages they did not change. Every latch_contact, `frames.py` and `cad_import.py` blob at TRIG-11's commit `28470bf` equals HEAD (`git rev-parse` per file). Mutation `mb = base` in `own_changes` fails `test_seed_credits_only_the_branch_own_changes_newest_first` and `test_real_tasks_credited_only_for_packages_they_changed`. Mutation "touched_own only" (owner lane check dropped) fails `test_credits_rule`. |
| 2 imported core code | **Fixed** | Auditor #1's probe (`limb_second_moment` × 1.005) now gives draw_force `changed`, reason `code: px2_twin/core/sections.py (imported) changed since audit STR-10`. Downstream sims lose `chain_current`. An appended comment line in `frames.py` gives draw_force, latch_contact and shot_energy `changed`. Command: `sed -i 's#return i_25 \* (width / 25.0)#return 1.005 * i_25 * (width / 25.0)#' px2_twin/core/sections.py; PYTHONPATH=. py -m px2_twin.core.validation status`. The decision log line 39 supersedes line 32 and corrects the golden-test claim. `docs/core/check_presets_bit_identical.py` exists. |
| 3 test fails once CORE-05 passes | **Fixed** | Uses `NOT-A-TASK`. The full suite runs in the simulated merge with a fake CORE-05 PASS present: see below. |
| 4 audit order | **Fixed** (by construction and tests) | Newest first in `seed` and `record`. Today every sim has one audit, so the real file cannot show a mixed order. |

## Checked and fine

- **Full suite**, simulated merge `C:\PX2work\run\AUD-M2.scratch\m`, fake CORE-05 PASS present, one pytest process: **471 passed, 0 failed**, exit code 0. The count comes from the progress dots: with `-q` this pytest printed no summary line. Log: `C:\PX2work\run\AUD-M2.scratch\fullsuite.log`. The builder had not run the full suite on the final commit; this run covers that.
- `tests/test_validation.py`: **30 passed** in 63 s (measured), MSI.
- `py -m px2_twin.core.validation seed --check` in my clone prints "registry matches the seed" (13.1 s, measured). `status` reproduces the report's table.
- API on real data (TestClient):
  - `GET /api/validation` returns 200 in 0.47 s with `label_note`, and the same six statuses and gate as the report (gate closed).
  - A bad `cad_snapshot` returns 400.
  - `POST /api/cycle` (`u` 0.5) returns 200, contract `1.1.0`, and carries `validation`.
- **Gaming (F).** `git diff afca5004174d HEAD --stat`: the only test file is the new `tests/test_validation.py`. No threshold, check or existing test was changed.
- **Lane paths** are as audit #1 found. The new commits touch only `validation.py`, `tests/test_validation.py`, the docs, the report and `data/validation.json`.
- **Wording.** Flags say `audited` and `audit_current`. "Validated" appears only in the board-given file name and in `label_note`.
- **Audit-report parsing.** No first line in `C:\PX2work\main\ops\audits\*.md` contains "PASS" without being a PASS verdict, so the `"PASS" in head` test is safe on today's files.
- **Main drift since base.** origin/main is 11 commits ahead of base, and only `ops/BOARD.json` changed among the inputs (HOLD-WRAPUP dependencies and notes; no `owns` or `audits_sims` change). The hook's seed in the simulated merge gives identical `sims`.
- **Interface modules.** No sim's `SIM.run` path imports `core/engine.py`. `engine.py` is imported only by `masses.main`, `study._setup` and string_opt, which is not an engine sim.

## Not checked, and why

- **A real `px2ops merge-audited` run.** It would push to main. The hook's two commands were run by hand in the simulated merge.
- **Viewer rendering of the badge.** That is VIS-08, not built yet. Only the API side exists, and it was checked. No screenshot was possible.
- **Builder mutations M3, M5, M6, M7.** Not rerun; I reran M1 and M4 (above) myself.
- **Whether each credited auditor actually reran the sim on the files credited to it** (TRIG-11 vouching for the whole latch_contact package). This cannot be checked from files. The builder states it as an assumption.
- **Float identity of results across the two PCs.** Not relevant to the flag.
- **CAD and SolidWorks.** Not relevant to this task. Neither the MCP nor the lock was used.

## Observations (outside the verdict)

- **O1.** `data/validation.json` `generated_from.ref` is `55b2ceb`, not the branch head `89bd93b` or later. The `sims` content matches the seed, and the hook rewrites the ref at merge. Cosmetic.
- **O2.** Unchanged from audit #1 and disclosed: the flag ignores the preset and overrides. That includes a latch `profile_spec_file` override naming a snapshot outside `trigger_v3_*`.
- **O3.** Disclosed: a result-changing edit to `core/schema.py` defaults is not flagged. The guard is the CORE bit-identity rule (`docs/core/check_presets_bit_identical.py`). I agree that this is the right trade today. The supervisor should keep `audits_sims` re-audits in mind whenever a CORE task declares a result change.
- **O4.** `CAD_INPUTS` cannot see a CAD path built from data. A data-driven sim (meshes named in `transforms.json`) will always beat a code scan. Finding 1's fix should pick a broad pattern (whole export folder) rather than chase file names.
