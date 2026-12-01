# Audit CORE-05 #4 — PASS

Branch `task/CORE-05`, commit `33f5a760559fc29fdfe8e0756e51c277cbaafba9` (base `7519c83ed464`). Auditor AUD-M on the MSI, 2026-12-01. This is a re-audit after audit #3 passed and SUP sent the task back for a merge conflict with main. Commit identities: all 26 commits in `7519c83..HEAD` are `px2-winder px2-winder@users.noreply.github.com`, as both author and committer. Checked with `git log --format='%an %ae %cn %ce' 7519c83..HEAD | sort | uniq -c`.

Scratch (nothing on the branch modified, nothing committed):
- `C:\PX2work\run\AUD-M.scratch\r4`: clone at `33f5a76`, used for the probes and mutations. Each one was restored with `git checkout -- .`, and `git status` is clean afterwards.
- `C:\PX2work\run\AUD-M.scratch\m4`: a simulated merge of the current origin/main `f5a39d9` (85 commits past the branch's base) with `33f5a76`. **The merge is clean, with no conflict.** In it I added a fake `ops/audits/CORE-05.9.md` PASS and ran the hook's two steps: `seed`, then `record --task CORE-05 --commit 33f5a76 --at-merge`. Both exited 0. The only change to the registry is `generated_from.ref`.

Interpreter: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` (written `py` below), run with `PYTHONPATH=.` from the scratch clone. This is a software task and produces no physics numbers. Timings are `measured`, on the MSI.

## What it has to do (A.1, my words)

- `data/validation.json` records, for each engine sim, the passed audit(s) that cover its code and the CAD those audits ran on.
- The engine and the API expose a per-sim flag that the viewer can read.
- The flag drops when the sim's code no longer matches what was audited. Code means the package plus the computing modules it imports.
- The flag also drops when the CAD the sim reads no longer matches. CAD means the engine snapshot plus every CAD file the sim reads directly.
- Changes propagate downstream through the chain.
- Only audits that really reviewed the sim are credited.
- The wording is "audited", never "validated".
- The tests fail when the feature is broken.

This round's specific targets come from the merge with main:
1. The `server.py` conflict resolution (CORE-03 calibration).
2. stow_kinematics arrived from main with STOW-01 (`audits_sims: ['stow_kinematics']`). Its package now reads four CAD files directly, so it needs a correct `CAD_INPUTS` entry and a correct credit.
3. Audit #3's O1 (a test pinning `CAD_INPUTS` to the registry) and O2 (the doc should name calibration).

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Verdict |
|---|---|---|---|
| CAD files the stow_kinematics package reads | grep of the package (non-test and test files) for `read_text`, `json.load`, `open(`, `cad_snapshots`, `cad_exports`, `__file__`. Result: `independent.py:25-27, 283, 306-307` (`2026-11-29_baseline.json`, `2026-12-01_asbuilt.json`, `2026-12-01_asbuilt_2.json`); `stops.py:57-58` (the same two as-built files); `asbuilt_plate.py:26, 67` (`cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json`); the test files read only `I.SNAP_ASBUILT`. `sim.py` reads no file. | The same four files | Agrees. Covering files read only by the independent check, which the engine run never reads, is over-inclusive and errs on the safe side. |
| Who covers stow_kinematics | BOARD STOW-01: lane VIS, which owns `px2_twin/sims/stow_kinematics/`, and `audits_sims: ['stow_kinematics']`. The acceptance says "its audit is of the whole sim as merged". `ops/audits/STOW-01.2.md` is a PASS at `6d8e86d`. | STOW-01, `credited_by: board audits_sims`, commit `6d8e86d` | Agrees |
| CAD the STOW-01 audit saw | The blobs at `6d8e86d` | The registry hashes | Agrees: the blobs at the audited commit, the disk and the registry are identical (below) |
| Calibration (CORE-03) | `server.py` `run_twin` and `run_cycle` pass `calibration` to `ENGINE.run` | The flag ignores it; disclosed in the doc | Agrees (audit #3 O2, now in the doc) |
| Main since base | `git diff --name-only 7519c83 origin/main -- px2_twin tests ops/BOARD.json ops/run/px2ops.py` gives nothing. Only data was added. No new `mass_properties.json` (the new export folders are `*_raw` and `tools/`). | n/a | No effect on the registry, as the hook simulation confirms |

## Findings

None.

## Earlier findings: each checked

| Audit.# | Status | Evidence (my runs) |
|---|---|---|
| 3 merge note (`server.py` conflict) | **Resolved** | `run_twin` passes `calibration=req.calibration` and adds `validation`. `run_cycle` carries both. `git diff 7519c83 HEAD -- px2_twin/api/server.py` shows only the CORE-05 additions on top of main's CORE-03 code. The merge with today's origin/main `f5a39d9` is clean. |
| 3 O1 (`CAD_INPUTS` not pinned) | **Fixed** | `test_cad_inputs_match_the_registry_patterns`. Mutation M2, deleting the `part2_PlateSliderV3.json` line from `CAD_INPUTS["stow_kinematics"]`, fails that test. Mutation M1, deleting the whole stow_kinematics entry, is skipped by the new test (its loop runs over `CAD_INPUTS`) but fails `test_cad_inputs_cover_the_cad_files_sims_name`. Command: `PYTHONPATH=. py -m pytest -q tests/test_validation.py -k "cad_inputs or registry"` after each edit. |
| 3 O2 (calibration in the doc) | **Fixed** | `docs/core/validation.md`, "What the flag does not see", now has a calibration entry |
| 2.1, 1.1–1.4 | **Still fixed** | `seed --check` prints "registry matches the seed" (13.6 s). `py ..\r4_blobcheck.py` checks every code and CAD hash in the registry against the blob at the credited audit's commit and against the disk: 0 mismatches across 60 code files and 110 CAD files. |

## Checked and fine

- **Status** (`py -m px2_twin.core.validation status`, in `r4` and in the hook-run `m4`):
  - audited and chain-current: draw_force (STR-10), stow_kinematics (STOW-01), latch_contact (TRIG-11), shot_energy (BAL-02);
  - unaudited: carriage_statics, slider_beam;
  - gate closed, blocking those two.

  This matches the report's table.
- **Probes on the new stow_kinematics inputs** (real tree, `r4`, each one restored):
  - P1: a newline appended to `part2_PlateSliderV3.json` makes stow_kinematics `changed` (`CAD input … changed since the audit`).
  - P2: a newline appended to `2026-12-01_asbuilt_2.json` makes stow_kinematics `changed`. latch_contact does not read that file and stays audited on its own record.
  - P3: a comment appended to `stops.py` makes stow_kinematics `changed` (`code: …/stops.py changed since audit STOW-01`).

  In all three, latch_contact and shot_energy lose `chain_current` (`upstream ['stow_kinematics']`) and the gate blocks all five.
- **API** (TestClient, `py ..\r4_api.py`):
  - `GET /api/validation` returns 200 in 0.6 s.
  - `POST /api/run` on frozen_2026_11_29 returns 200, both plain and **with the CORE-03 example calibration** (`docs/core/calibration_examples/example_E_slot.json`). Both carry `validation` with the same six flags. This closes audit #3's "not checked" item.
  - `POST /api/cycle` (`u` 0.5, calibrated) returns 200, contract 1.1.0, with `validation`.
  - A bad `cad_snapshot` returns 400.
- **Gaming (F).** `git diff --numstat 7519c83 HEAD -- tests`: only `tests/test_validation.py` (+639 −0, a new file). This round adds one test (+9) and edits none. The stow_kinematics scan failure after the merge was fixed by adding the `CAD_INPUTS` entry, not by touching the test. No threshold, check or existing test changed.
- **Lane paths.** `d2d6076` touches `validation.py`, `data/validation.json`, `docs/core/validation.md` and the report. `33f5a76` touches only the report. The task's total diff against base is the same 11 CORE files as before.
- **Wording.** "validated" appears only in the module docstring, `label_note` and the registry `about` text, each saying that an audit is not a validation.
- **Full suite**, in the simulated merge `m4` (origin/main `f5a39d9` + `33f5a76`, hook run, fake CORE-05 PASS present), one pytest process: **549 passed, 0 failed, 0 skipped**, exit 0, in 1464 s (measured). I counted from the progress dots, because this pytest prints no summary line with `-q`; the progress lines hold no character other than `.`. The count equals the builder's 549. Log: `C:\PX2work\run\AUD-M.scratch\r4_fullsuite.log`.

## Not checked, and why

- **A real `px2ops merge-audited` run.** It pushes to main. I ran the hook's two commands by hand in `m4`, but did not do the amend.
- **Viewer badge rendering.** That is VIS-08, which is not built yet. Only the API side exists, and it was checked. No screenshot was possible.
- **Whether STOW-01's auditor actually covered every file credited to it.** This cannot be checked from files. The board's `audits_sims` and the SUP 16:15 acceptance line say that the audit was of the whole sim.
- **The builder's 549-passed log** (`C:\PX2work\run\CORE.scratch\fullsuite_r3merge.log`). It is on Winder, so I could not read it. My own suite run above replaces it.
- **The builder's mutation script M1–M7.** Not rerun. My own M1 and M2 are listed above.
- **CAD and SolidWorks.** Not relevant to this task. Neither the MCP nor the lock was used.

## Observations (outside the verdict)

- **O1.** The report's log path holds control characters. In `ops/reports/CORE-05.md`, at the two places it says `r3merge`, the bytes are `C:\PX2work<CR>un\CORE.scratch<FF>ullsuite_r3merge.log`: `\r` and `\f` were taken as escapes. Reproduce: `grep -n r3merge ops/reports/CORE-05.md | cat -A`. Only the evidence pointer is affected. The CORE lane should fix it at its next commit on the report.
- **O2.** `test_cad_inputs_match_the_registry_patterns` loops over `CAD_INPUTS`, so a sim deleted from `CAD_INPUTS` but still in the registry is not compared. Today the scan test catches that case for every sim that names a CAD folder in its code. It would not catch it for a sim whose only CAD paths come from data. Looping over the union of both key sets would close this.
- **O3.** The disclosed limits from audits #1–#3 are unchanged: interface modules; the preset, overrides and calibration; the chain after an upstream re-audit.
