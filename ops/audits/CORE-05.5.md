# Audit CORE-05 #5 — PASS

Branch `task/CORE-05`, commit `335c20a4ffb82bd1fdfb77132de6020fea8a5547` (base `4dcdb34e55d9`). Auditor AUD-W on Winder, 2026-12-01. This is a re-audit: audit #4 passed, then SUP sent the task back at 20:47 because `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name` failed on main after BAL-03 brought in `shot_dynamics`. Commit identities: all 30 commits in `4dcdb34e..HEAD` are `px2-winder@users.noreply.github.com`, as both author and committer (`git log --format='%ae %ce' 4dcdb34e..HEAD | sort | uniq -c`).

Scratch (nothing on the branch modified, nothing committed):
- `C:\PX2work\run\AUD-W.scratch\c5`: a clone at `335c20a`, used for the probes. Each probe was restored with `git checkout -- .`, and `git status` is clean afterwards.
- `C:\PX2work\run\AUD-W.scratch\m5`: a simulated merge of origin/main `cf07ef9` (21:39) with `335c20a`. **The merge is clean.** In it I added a fake `ops/audits/CORE-05.9.md` PASS and ran the hook's two steps, `seed` and then `record --task CORE-05 --commit 335c20a --at-merge`. Both exited 0. The only change to the registry is `generated_from.ref`. `status` gives the same seven rows as on the branch.

Interpreter: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` (written `py` below), run with `PYTHONPATH=.` from the scratch clone. This is a software task and produces no physics numbers. Timings are `measured`, on Winder.

## What it has to do (A.1, my words)

- `data/validation.json` records, for each engine sim, the passed audit(s) that cover its code and the CAD those audits ran on.
- The engine and the API expose a per-sim flag that the viewer can read. The viewer badges on `chain_current`.
- The flag drops when the sim's code no longer matches what was audited. Code means the package plus the computing modules it imports.
- The flag also drops when the CAD the sim reads no longer matches. CAD means the engine snapshot plus the CAD files the sim reads directly.
- Upstream sims propagate the flag through `requires`.
- Only audits that really reviewed the sim are credited. The wording is "audited", never "validated".

This round's target is the new engine sim `shot_dynamics` (BAL-03, merged from main). It needs a `CAD_INPUTS` entry that covers every CAD file it reads, and a correct credit.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Verdict |
|---|---|---|---|
| CAD files shot_dynamics reads itself | grep of the package (`read_text`, `read_bytes`, `open(`, `json.load`, `cad_exports`, `cad_snapshots`, `DATA_DIR`, `__file__`). `sim.py:54,59` reads `data/cad_snapshots/2026-12-01_asbuilt.json`. `study.py` writes outputs only (`open(..., "w")`). | `["data/cad_snapshots/2026-12-01_asbuilt.json"]` | Agrees |
| CAD read through upstream code | `build.py:74,77` calls `shot_energy.masses.load_mass_model(design, cad, ...)` with the default `cad_export="auto"`. That reads the newest `data/cad_exports/<id>/` (JSON files and STL meshes). `requires = ["draw_force", "latch_contact", "shot_energy"]` (`sim.py:171`). | Not in shot_dynamics' `CAD_INPUTS`. Covered by the chain: shot_energy goes `changed` and shot_dynamics loses `chain_current`. | Agrees with the documented design: upstream packages are covered by `chain_current`. Probe P2 below confirms it. See O1 for the limit this leaves. |
| Code closure | `build.py`/`model.py`/`sim.py` import `draw_force.sim` and `shot_energy.masses`, both of which are upstream through `requires` | 12 files: the package, plus `cad_import.py`, `frames.py` and the `__init__` files | Agrees |
| Credit | BOARD: lane BAL owns `px2_twin/sims/shot_dynamics/`. BAL-03 outputs are that package. `ops/audits/BAL-03.3.md` line 1 is `# Audit BAL-03 #3 — PASS`. | BAL-03, commit `63c71c9`, `credited_by: lane BAL owns the package` | Agrees. All 12 code blobs and the `2026-12-01_asbuilt.json` blob at `63c71c9` equal the registry hashes and the disk (0 mismatches). |
| Main since base | `git diff --stat 4dcdb34e origin/main -- px2_twin tests ops/BOARD.json ops/run/px2ops.py data/cad_snapshots` is empty | n/a | No effect on the registry, as the hook simulation confirms |

## Findings

None.

## Earlier findings: each checked

| Audit.# | Status | Evidence |
|---|---|---|
| SUP 20:47 (scan test fails on main) | **Fixed** | `CAD_INPUTS["shot_dynamics"]` was added. `git diff --numstat 4dcdb34e HEAD -- tests` shows only `tests/test_validation.py` +639 −0, the same new file as before, so no test was edited. The full suite passes in the simulated merge (below). |
| 4 O1 (control characters in the report) | **Fixed** | `cat -A` on the report's suite-log lines shows no `^M` or `^L` |
| 4 O2 (pin test loops over `CAD_INPUTS` only) | Open, observation | `tests/test_validation.py:304`. See O3. |
| 1.1–1.4, 2.1, 3 O1/O2 | **Still fixed** | `py -m px2_twin.core.validation seed --check` prints "registry matches the seed" (12.7 s). `status`: draw_force STR-10, stow_kinematics STOW-01, latch_contact TRIG-11, shot_energy BAL-02 and shot_dynamics BAL-03 are audited and chain-current. carriage_statics and slider_beam are unaudited. The gate is closed, blocking those two. |

## Checked and fine

- **Probes**, in `c5` through `TwinEngine().validation()` (`py ..\c5_probe.py`), each one restored:
  - P1, a newline appended to `2026-12-01_asbuilt.json`: shot_dynamics, latch_contact and stow_kinematics go `changed` (`CAD input … changed since the audit`). shot_energy loses its chain.
  - P2, one byte appended to `cad_exports/2026-11-30_v1/meshes/25mm_Limb__Default.stl`: shot_energy goes `changed`. shot_dynamics stays `audited` on its own flag, but `chain_current` becomes False (`upstream ['shot_energy']`) and the gate blocks it.
  - P3, a comment appended to `shot_dynamics/model.py`: shot_dynamics goes `changed` (`code: … changed since audit BAL-03`). Nothing else moves.
  - P4, a comment appended to `shot_energy/masses.py`: shot_energy goes `changed`. shot_dynamics loses `chain_current`.
- **Gaming (F).** No test, threshold or check definition changed. The fix adds a `CAD_INPUTS` entry and reseeds the registry. `ca0582c` touches only `validation.py` (+5) and `data/validation.json`.
- **Lane paths.** The task's own commits touch CORE files and the board-named output `data/validation.json`. Everything else in `4dcdb34e..HEAD` comes from merges of origin/main.
- **Wording.** "audited" / `audit_current`. No new use of "validated".
- **Builder's suite log** `C:\PX2work\run\CORE.scratch\fullsuite_r5.log` (on Winder, so I could read it): 588 progress dots and no failure marker in the progress lines.
- **`tests/test_validation.py` in the simulated merge `m5`** (hook run, fake CORE-05 PASS present): 38 collected, exit code 0, 77 s (measured). This file is the only one that reads `ops/audits`, the registry or `CAD_INPUTS`. It holds both the test SUP reported and the audit-#1 Finding 3 regression.

## Not checked, and why

- **The full suite in my own simulated merge.** I started it, but Winder was saturated: three pytest runs (BAL, TRIG and mine) plus `string_opt cam_variants --procs 4`. After 12 min it had done 70 of about 560 tests, with no failure so far. I stopped it, following the SUP 01:50 note on load, and recorded `event info`. Instead I rely on three things. First, the builder's 560-passed log on the same merged code tree (`ea2d37b` = origin/main `4dcdb34` + `ca0582c`). Second, origin/main `cf07ef9` has no change under `px2_twin`, `tests`, the board or `px2ops.py` since `4dcdb34`. Third, `tests/test_validation.py` passed in the merged state with the fake PASS. The remaining risk is a test outside `test_validation.py` that depends on the fake PASS file or on `generated_from.ref`. I know of none.

- **A real `px2ops merge-audited` run.** It pushes to main. I ran the hook's two commands by hand in `m5`, without the amend.
- **Viewer badge rendering.** That is VIS-08, not built yet. Only the API side exists, and audits #2–#4 checked it. No screenshot was possible. I did not rerun the API calls this round, because `server.py` is unchanged since audit #4 (`git diff 33f5a76 HEAD -- px2_twin/api` is empty).
- **Whether BAL-03's audit covered every file credited to it.** This cannot be checked from files.
- **Mutation of the new `CAD_INPUTS` entry.** Not run, because only one pytest may run at a time on Winder. By reading: deleting the entry fails `test_cad_inputs_cover_the_cad_files_sims_name`, which is the failure SUP reported. Changing its patterns fails `test_cad_inputs_match_the_registry_patterns`.
- **CAD and SolidWorks.** Not relevant to this task. Neither the MCP nor the lock was used.

## Observations (outside the verdict)

- **O1. shot_dynamics reads the CAD export through shot_energy's code, so after an upstream re-audit it shows as current.** shot_dynamics calls `load_mass_model` itself (`build.py:77`), so its bolt numbers depend on the newest `data/cad_exports/<id>/`. Its own record does not hash that folder; only the chain does (probe P2). If a new export lands and BAL re-audits only shot_energy on it, shot_dynamics reads `chain_current` without anyone having reviewed its numbers on that export. This is a case of the disclosed limit "upstream results after an upstream re-audit" (`docs/core/validation.md:58`). It could be closed for nothing by adding `data/cad_exports/*{mass_properties.json}/**` to `CAD_INPUTS["shot_dynamics"]`. The supervisor should keep it in mind when it opens a shot_energy re-audit.
- **O2. The state tables still list six sims.** `docs/core/validation.md:76-87` ("State on 2026-12-01 … origin/main 7519c83 merged") and the report's "State now" say "two of the six engine sims", and they omit shot_dynamics. The `CAD_INPUTS` paragraph of the doc (line 42) lists what latch_contact, stow_kinematics and shot_energy read, but not shot_dynamics' `2026-12-01_asbuilt.json`. The code and the registry are right; only the prose is out of date. The CORE lane should add the row and the sentence at its next commit on the doc.
- **O3.** Unchanged from audit #4 O2: `test_cad_inputs_match_the_registry_patterns` loops over `CAD_INPUTS` only.
- **O4.** The disclosed limits from audits #1–#4 are unchanged: interface modules; the preset, overrides and calibration; the chain after an upstream re-audit.
