# Audit STR-12 #4 — PASS

Branch `task/STR-12`, commit ab52ee4 (base 19fd208; the merge of `origin/main` is d7f225f), 2026-12-02, auditor AUD-W2 on WINDER.

This is a re-audit after audit STR-12.3 (PASS). SUP sent the task back at 21:47 ("tests fail on main after merge: test suite timed out"). Rework 3 changes four files after the merge:
- `draw_force/sim.py`: a memo in front of `_solve`;
- `draw_force/test_memo.py`: new;
- `docs/strings/baseline.md` 10.9: two caveats (my STR-12.3 O1 and O2);
- the report.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-W2.scratch\r4`. In S:
- `head` and `pre` are `git archive` copies of ab52ee4 and d7f225f (the merge before the memo);
- `m_M1`, `m_M2` and `m_M3` are mutants;
- my scripts are in `tools`.

Every number is `simulated` unless labelled otherwise. Suite times are `measured` on WINDER.

## What it has to do (A.1, my words; written before reading the report, `S\A_notes.md`)

The physics scope is unchanged from STR-12.3 (rear-stop statics on the hook-held curve; see that audit). Rework 3 has to make the suite cheaper without changing anything the twin computes. The memo must therefore:
- be a pure cache, bit-identical on every preset, on the first call and on a repeat call;
- key on every input of the solve, including hidden ones: module-level names swapped at run time, instance state, files read during the solve, other modules it calls;
- never hand out an object that aliases the cached one;
- edit no test or threshold;
- have tests that fail when the memo is broken.

## Assumptions: mine vs the builder's

There are no new physical assumptions: `_solve_raw` is the old body, unchanged. On the memo's hidden inputs, my search agrees with the builder's:
- the only run-time swap of a draw_force name in the repo is `string_opt.mesh_track` (`_DF._build_cam_polylines`). The memo bypasses it through `_module_pristine`;
- `_solve_raw` reads no file and no instance attribute other than `self.name`;
- `core.sections.limb_second_moment` is pure. draw_force imports it by name, so a swap in `core.sections` could not reach it anyway;
- sim.py has no module-level mutable constant that an in-place edit could change behind the identity check;
- `extras` is None whenever the memo is used, because root and tip bypass it.

Commands:
- `grep -rn --include=*.py -E "^\s*[A-Za-z_][A-Za-z_0-9]*\.(_[A-Za-z_0-9]+|[A-Z_]{3,})\s*=[^=]" px2_twin docs tools tests`
- `grep -rn --include=*.py -E "monkeypatch|mock\.patch|setattr\(" px2_twin tests tools docs`

## Earlier findings

| Item | Status |
|---|---|
| STR-12.1 #1, STR-12.2 #1 | Fixed in reworks 1 and 2. The code is unchanged since STR-12.3, apart from the memo, and the outputs are bit-identical (below). |
| STR-12.3 O1 (frozen rows past the 140° cap) | Caveat added to baseline.md 10.9. It quotes 148.07° and 139.69°, which match my STR-12.3 numbers. |
| STR-12.3 O2 (flank WARNs before the stop on the cocking path) | Added to 10.9: 34.94 MPa at −173.05 against 33.11 at the stop, which match. |
| SUP 21:47: suite timed out on main | **Not a branch defect.** SUP's own tick of 22:43 (decisions/SUP.md) puts it down to load: the MSI suite took 1764 s against the 1800 s limit, with three suites running, and CAD-03 timed out the same way. SUP raised `test_timeout_s` to 3600 on the MSI. The builder says plainly that the memo does not visibly shorten the suite on a loaded WINDER, and has filed SUP-1796162403. See O1. |

## Findings

None.

## Checked and fine

- **Bit identity of the memo, independent (C).** `S\tools\dump.py` runs a fresh `TwinEngine` on all 7 presets with `timings_ms` and `cache_hits` removed. In `pre` it makes one pass. In `head` it makes two passes, with a `primary_track("mesh")` draw_force solve between them.
  - `cmp pre_eng.pass0.json head_eng.pass0.json`: byte-identical (17 596 825 bytes; first calls, all misses).
  - `cmp pre_eng.pass0.json head_eng.pass1.json`: byte-identical (memo hits, after the mesh-track solve).
  - In pass 1, draw_force takes 113–459 ms per preset against 9.5–11.5 s in pass 0. The memo holds 21 entries for 7 presets, under the cap of 32.
  - Command: `cd S\head && set PYTHONPATH=S\head && PY S\tools\dump.py S\head_eng 2`, the same in `pre` with `1`, then `PY S\tools\cmp.py`.
- **The rear-stop study, regenerated with the memo in place (C).** `PY -m px2_twin.sims.carriage_statics.rear_stop_study` in `S\head` exited 0 in 284 s. `carriage_rear_stop_metrics.json` and `carriage_rear_stop_hand_E35.csv` are byte-identical to the committed files (`cmp`). This study makes many solves in one process across E, μ, presets and kink y, so it exercises the LRU and its eviction.
- **Tests fail when the memo is broken (mutation).** I called `test_memo`'s functions directly, to keep to one pytest process at a time (`S\tools\runmemo.py`).
  - M1: hits returned without deep copies. `test_memo_hit_equals_fresh_solve_and_is_a_copy` fails.
  - M2: `_module_pristine` always True. `test_memo_is_bypassed_while_a_module_function_is_swapped` fails.
  - M3: `kink_y` dropped from the key. `test_memo` passes, but the existing suite catches it: 7 failures under `PY -m pytest -q -rf px2_twin/sims/draw_force/test_hook_points.py px2_twin/sims/carriage_statics px2_twin/sims/string_opt/test_positions.py px2_twin/sims/string_opt/test_cad_path.py px2_twin/sims/shot_dynamics/test_sim.py` in `S\m_M3`: `test_positions` ×4, `test_cad_path` ×1, `shot_dynamics` ×2 (E_shot 18.71 against 18.77).
- **No test, threshold or check edited (F).**
  - `git diff d7f225f HEAD --stat -- tests px2_twin/core px2_twin/api data` is empty. The only test change is the new `test_memo.py`.
  - The merge d7f225f brings exactly the 15 STR-12 files onto main (`git diff --stat 19fd208 d7f225f`).
  - `git diff 69fa532 d7f225f -- px2_twin/sims/carriage_statics px2_twin/sims/draw_force docs/strings` is empty: what I passed in STR-12.3 is unchanged.
- **Lane**: `px2_twin/sims/draw_force/` is STR's (`BOARD.json` lanes.STR.owns).
- **Commit identity**: the 4 new commits are px2-winder noreply as author and committer. There is no personal data in the diff.
- **Full suite**, on `S\head` (archive of ab52ee4): `PY -m pytest -q -p no:cacheprovider --durations=25` exited 0. 565 passed and 1 skipped, with no F and no E.
  - The skip is `web/3d/test_viewer3d.py`, "not a git checkout", which comes from my archive copy. The builder's 566 dots match.
  - Wall time was 43 min 16 s (00:10:59–00:54:15, `measured`), with my two engine dumps and three mutant runs alongside for about 15 min of it.
  - The slowest items are calibration setup 145 s and latch_contact convergence 66–135 s each. No draw_force item is in the top 25 except `test_root`, 79 s, which bypasses the memo by design.
  - Log: `S\suite.log`.

## Out-of-scope observations (do not change the verdict)

- **O1. Suite time at merge is still SUP's to manage.** The memo saves about 10 s per repeat draw_force solve, but the suite on WINDER is still 32–43 min. The cost is in latch_contact convergence tests, calibration setup and engine runs dominated by latch_contact (about 20 s) and shot_dynamics (about 17 s). A merge with the old 1800 s limit would fail again under load; the MSI is at 3600 since 22:43. SUP-1796162403 names the levers.
- **O2. Thread safety.** `_SOLVE_MEMO` is an unlocked OrderedDict. `api/server.py` uses sync endpoints, which FastAPI runs in a threadpool. If another thread evicts a key between `get` and `move_to_end`, the second call raises KeyError: a failed request, not a wrong number. `TwinEngine._cache` (engine.py:146-159) already has the same pattern, so this is not a new kind of risk. One lock around both would close it when the viewer's drag preview sends concurrent runs (CORE / VIS).
- **O3. Side effect.** `_solve_raw` calls `warnings.filterwarnings("ignore")`, which a memo hit now skips. This changes which warnings appear in the output, never a value.
- **O4. Still open from earlier rounds, each with an owner:**
  - the rear-pin x-bending (SUP-1796142351; TRIG-22, now in CORE's lane);
  - the 120 N row on `points` (CORE-1796132778);
  - the plate FE and 7075 (CAD-1796125316);
  - over-push at the stop (SUP-1796132908).

  The pin is still the item the build relies on most.

## Not checked, and why

- **Suite time on the MSI**, where merges run: I am on WINDER and did not run it there. Nothing in this branch can settle it (O1).
- **A concurrent stress test of the memo (O2)**: not run. The engine cache has the same pattern, and the server is local and single-user today.
- **Hidden inputs beyond the repo** (a user script patching numpy or scipy at run time): not considered.
- **The physics of the rear-stop result** (slot friction, the hook-held model, slider_beam, the side load): not re-derived this round. The code is unchanged since STR-12.3, and the outputs are byte-identical to it on the engine and the study (above). My STR-12.3 audit covers it.
- **SolidWorks**: no read. This is not a CAD task, and I am not on the MSI.
- **Carriage tilt, play along y and friction at the kink**: still not modelled, and not assessed. This is unchanged from earlier rounds.
