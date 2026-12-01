# Audit CORE-05 #3 — PASS

Branch `task/CORE-05`, commit `119f8a36a277b7cc34c96bc16130be854296a8fe` (base `1a30143d73ba`). Auditor AUD-M on the MSI, 2026-12-01. Commit identities: all 23 commits in `1a30143d73ba..HEAD` are `px2-winder px2-winder@users.noreply.github.com` (author and committer). Checked with `git log --format='%an %ae %cn %ce' 1a30143d73ba..HEAD | sort | uniq -c`.

Scratch (nothing on the branch modified, nothing committed):
- `C:\PX2work\run\AUD-M.scratch\r3`: clone at `119f8a3`, used for probes and mutations. Each one was restored with `git checkout -- .`.
- `C:\PX2work\run\AUD-M.scratch\m3`: simulated merge of current origin/main `481a03f` with `119f8a3`. The `server.py` conflict was resolved as described under "Merge note" below. Then a fake `ops/audits/CORE-05.9.md` PASS was added and the hook's two steps were run: `seed` (14.0 s) and `record --task CORE-05 --commit 119f8a3 --at-merge` (1.6 s), both measured. The only registry change is `generated_from.ref`.

Interpreter: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` (`py` below), run with `PYTHONPATH=.` from the scratch clone. This is a software task and produces no physics numbers. Timings are `measured`, on the MSI.

## What it has to do (A.1, my words)

- `data/validation.json` records, per engine sim, the passed audit(s) covering its code and the CAD those audits ran on.
- Engine and API expose a per-sim flag the viewer can read.
- The flag drops when either of these is no longer what was audited:
  - the code that produces the sim's numbers: the package plus the computing modules it imports;
  - the CAD it reads: the engine snapshot plus every CAD file the sim reads directly, including files whose names come from data.
- Upstream sims propagate the flag through the chain.
- Only audits that really reviewed the sim are credited.
- The wording is "audited", never "validated".
- The tests fail when the feature is broken.

This round's specific target is audit #2 Finding 1: shot_energy reads the STL meshes named in `transforms.json`, and those meshes were not fingerprinted.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Verdict |
|---|---|---|---|
| Export folder shot_energy reads | `masses.py:96-101` `latest_cad_export`: lexically newest dir under `data/cad_exports` that holds `mass_properties.json` | Same; pattern `data/cad_exports/*{mass_properties.json}/**` | Agrees |
| Files read inside it | `masses.py:205-209` (three JSON files); `:173-185` `_mesh_xy_load`, which reads `export_dir / c["mesh"]` for each mesh named in `transforms.json`. All 211 mesh entries are `meshes/...`, with no `..` and no absolute path. | Whole folder, any depth | Agrees, and covers more than is read, which errs on the safe side |
| Other files read by sims (non-test, excl. `string_opt`, `domain_scan`/`study` CLIs) | grep for `read_bytes`, `read_text`, `open(`, `json.load`, `cad_exports`, `cad_snapshots`, `DATA_DIR` | latch: `2026-12-01_asbuilt.json`, `trigger_v3_*.json`; shot_energy: `MASS_DATA_FILE` (inside the package, so it is hashed as code) | Agrees. draw_force `root.py` names `2026-12-01_asbuilt_2.json` in docstrings only |
| Byte identity, disk vs git | `.gitattributes`: `* -text` | Disk sha vs `git cat-file --batch` blob sha | Agrees: no EOL conversion, so a clean checkout gives `audited` |
| Ignored or untracked files in export folders | `git status --short --ignored -- data/cad_exports` in `main`, `wt/AUD-M`, `merge` | (these would read as "added") | None in any of the three |

## Findings

None that change the verdict.

**Merge note (not a defect of the work, but it will stop the merge).** The branch last merged origin/main at 17:14:59. `merge CORE-03 (audited)` (`a87107c`) landed on main at 17:16:41. Merging `119f8a3` into origin/main `481a03f` now conflicts in `px2_twin/api/server.py` `run_twin`: CORE-03 added `calibration=req.calibration` and CORE-05 added the `validation` key. `px2ops merge-audited` will return it with "merge conflict with main". I tested this resolution in `m3`:

```python
res = ENGINE.run(design, cad=cad, targets=req.targets, preset_name=req.preset,
                 calibration=req.calibration)
body = res.model_dump()
body["validation"] = ENGINE.validation(cad=cad, targets=req.targets).model_dump()  # CORE-05
return body
```

`run_cycle` merges cleanly. After this resolution the statuses, gate, `GET /api/validation` (200) and `POST /api/cycle` (`u` 0.5, 200, contract 1.1.0, `validation` present) are unchanged. The full suite result is below.

Reproduce: `git clone C:\PX2work\main m && cd m && git checkout -B s origin/main && git fetch C:\PX2work\wt\AUD-M 119f8a36a277 && git merge --no-ff FETCH_HEAD` → `CONFLICT (content): Merge conflict in px2_twin/api/server.py`.

## Earlier findings: each checked

| Audit.# | Status | Evidence (my runs, `r3`) |
|---|---|---|
| 2.1 mesh files not fingerprinted | **Fixed** | Real tree, `py ..\r3_probe.py` (engine `validation()`). The first four probes match the builder's tests; probe 3 is mine. All restored afterwards.<br>(1) Limb STL vertices × 1.02 (`py ..\stl_scale.py data/cad_exports/2026-11-30_v1/meshes/25mm_Limb__Default.stl 1.02`, the auditor-#2 probe): shot_energy `changed`, reason `CAD input …/meshes/25mm_Limb__Default.stl changed since the audit`.<br>(2) `ExtLimbClamp__Default.stl` moved out: `changed`, `… removed since the audit`.<br>(3) A line appended to a file in `2026-12-01_CAD-09_raw` (no `mass_properties.json`, never picked by `auto`): stays `audited`.<br>(4) `mass_properties.json` copied into `2026-12-01_CAD-09_raw`: `latest_cad_export()` now returns that folder, and shot_energy goes `changed`, listing its files as added.<br>draw_force and latch_contact are untouched in every probe. |
| 2.1 doc | **Fixed** | `docs/core/validation.md` names the meshes, the pattern forms, and that the code-scan test checks only that an entry exists, not paths built from data. |
| 1.1–1.4 | **Still fixed** | `seed --check`: "registry matches the seed" (12.5 s). `status`: draw_force STR-10; latch_contact TRIG-11; shot_energy BAL-02; three sims unaudited; gate closed. This is the same as audit #2 and as the report. |

## Checked and fine

- **`tests/test_validation.py`**: 37 passed, 0 failed, 0 skipped (`py -m pytest tests/test_validation.py -rA`, about 60 s).
- **Mutations of the new code.**
  - Marker check removed from `match_cad_inputs` (every folder counts): 3 failures, `test_match_cad_inputs_pattern_forms`, `test_files_below_a_read_export_folder[raw_dump]` and `test_real_shot_energy_mesh_edit_drops_the_flag`.
  - `CAD_INPUTS["shot_energy"]` reverted to the three JSON patterns: all 37 tests still pass, but `seed --check` prints "registry differs from the seed". See O1.
- **Gaming (F).** `git diff --numstat dbf6c6f HEAD -- tests`: `tests/test_validation.py` +90 −0. No existing test, threshold or check was changed. The only test file in the whole task diff is `tests/test_validation.py`.
- **Registry.** shot_energy patterns `['data/cad_exports/*{mass_properties.json}/**']`, 102 files, all in `2026-11-30_v1`. That equals `git ls-files data/cad_exports/2026-11-30_v1 | wc -l` = 102. `tools/` and the two raw dumps are excluded.
- **Cost.** `engine.validation()` median 161 ms, against 81 ms at `dbf6c6f`. shot_energy's CAD hashing is 102 ms, against 3 ms (measured, MSI, with the full suite running in parallel). That is small next to an engine run.
- **Lane paths.** The rework-2 commits touch `px2_twin/core/validation.py`, `tests/test_validation.py`, `docs/core/validation.md`, `data/validation.json` and the report. Everything else in `dbf6c6f..HEAD` comes from the `origin/main` merge.
- **Wording.** "audited" / `audit_current`. "Validated" appears only in the board-given file name and in `label_note`.
- **Full suite**, simulated merge `m3` (origin/main `481a03f` + `119f8a3`, conflict resolved as above, hook run, fake CORE-05 PASS present), one pytest process: **521 passed, 0 failed, 0 skipped**, exit 0, in 1522 s (measured). The count is taken from the progress dots, because this pytest prints no summary line with `-q`; the progress lines hold no character other than `.`. Log: `C:\PX2work\run\AUD-M.scratch\r3_fullsuite.log`.

## Not checked, and why

- **A real `px2ops merge-audited` run.** It pushes to main. The hook's two commands were run by hand in `m3`.
- **Viewer badge rendering.** That is VIS-08, not built yet. Only the API side exists, and it was checked. No screenshot was possible.
- **The builder's mutation script** (`C:\PX2work\run\CORE.scratch\mutate.sh`, M1–M7). Not rerun; it is on Winder's paths. I ran my own two mutations, above.
- **Whether each credited audit (STR-10, TRIG-11, BAL-02) actually reran its sim on every file credited to it.** This cannot be checked from files. The builder states it as an assumption.
- **A calibrated `POST /api/run` in the merged state.** It is covered only by the suite's own API tests, not by a call of mine.
- **CAD and SolidWorks.** Not relevant to this task. Neither the MCP nor the lock was used.

## Observations (outside the verdict)

- **O1.** The unit tests do not pin `CAD_INPUTS["shot_energy"]`. `evaluate()` uses the patterns stored in the registry, so a regression in `CAD_INPUTS` alone passes all 37 tests. It is caught only after a reseed, by `test_real_registry_covers_every_mesh_shot_energy_names`. The merge hook reseeds before the suite, so it would be caught at merge. Still, a one-line test that `CAD_INPUTS` equals the registry's stored patterns (or `seed --check` in CI) would catch it on the branch.
- **O2.** CORE-03 (now on main) adds measured calibration to `ENGINE.run`. Like the preset and the overrides, a calibration changes the numbers without changing the flag. `docs/core/validation.md` "What the flag does not see" should list calibration next to the preset (CORE lane, at the conflict resolution).
- **O3.** The disclosed limits from audits #1 and #2 are unchanged: interface modules, preset and overrides, and the chain after an upstream re-audit.
- **O4.** Housekeeping: while setting up I removed a stale scratch clone `C:\PX2work\run\AUD-M.scratch\r3` from an earlier audit of mine (scratch, outside the repository), then recreated it at `119f8a3`.
