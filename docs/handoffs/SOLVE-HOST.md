# SOLVE-HOST: the solve PC comes from one settings file, and new results name the PC; the runner's part is a patch to land

## Result (session 1, 2026-12-28)
Status: ready. **Coordinator: land `docs/handoffs/_log/SOLVE-HOST_run2.patch` before the 31st** (`run2/` is closed to workers).
- On the branch: `tools/fe/case.py` reads `C:/PX2work/run2_state/solve_host.json` (`host`, `ssh_config`, `threads`, `ram_gb`, all
  required). Per value: environment, then file, then Winder (6 threads, 16 GB). A file that is there but unusable stops every
  `tools/fe` call, cached ones too, with one line naming the file and the fault; nothing is sent to Winder.
- Each new result has `pc` (computer name given by the PC that ran CalculiX), in `result.json`, the summary's first line, the runner's
  "solve done" line (`pc=NAME`) and `pyjob`'s return. Old records have none and read as before.
- In the patch only: the runner's RAM budget from the file, the "solve PC ..." line in its log at start, `solve_host` in its heartbeat,
  its refusal in its own log, a README line, two tests. Until it lands the runner follows the file for host, ssh config and
  threads, but keeps the 16 GB budget and doesn't announce its PC.
- Cache: 60 stored keys recomputed equal before and after, and a stored case (`001816c20445e0cf`) found again without a solve both times.
- End to end with the patched runner on its own empty cache, queue and log: one cube solved on Winder and one here, named `WINDER` and
  `MSI`; with a broken file the runner exits 1. The live runner was not touched: all this counts **from its next start**.
- Not tested: a real second host (no new PC yet). The host switch is tested up to the ssh command only.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Stored keys equal before / after | 60 of 60 | all | - | measured | this handoff |
| Runner's RAM budget, no file / 32 GB file | 12.5 / 28.5 GB | - | - | computed (RAM - 3.5) | the patch's test |
| Tests, branch | 22 new + 14 `test_winder_compute.py` pass | - | - | measured | `tests/test_solve_host.py` |
| Tests, with the patch | 24 + 14 pass | - | - | measured | the patch |

## What follows the setting
| Place | Follows? |
|---|---|
| `fe.solve(where="winder")`, `run_ccx`, `pyjob`, direct ssh when the runner is down | yes |
| `winder_runner.py` (`keep_runner.ps1` and `start_run.ps1` only start it: no change needed) | yes; RAM with the patch |
| Slow tests after a merge (`winder_suite.py`; `run2.py` `winder_ssh_config`) | no, Winder on purpose (PLAN.md 1.8): its test clone is there |
| SolidWorks on Winder (`winder_sw.py`, its tunnel, `sw_watchdog.py winder`) | no, Winder on purpose |
| Caps per solve: 12 GB, 250 000 nodes (`ccx.py`) | no, fixed in the code; PLAN.md leaves them for the first days |
| Folders on the solve PC (`fe_jobs`, `ccx_solver`, `winder_py`) | same paths on either PC |
| `winder_away.json` | **shared**: it stops the solves on the solve PC and also Winder's slow tests and SolidWorks lane. After the switch it can't say "only Winder is away" |

## Decisions
- 2026-12-28 Decided: the runner's part as a patch; alternative: editing `run2/` on the branch, which is sent back. Same way as RUN-SMOOTH.
- 2026-12-28 Decided: the file is read once per process; alternative: at each call. An edit during a solve would fetch its result from another PC.
- 2026-12-28 Decided: a broken file also stops local and cached calls; alternative: only ssh. One rule, no silent case.
- 2026-12-28 Decided: `where` stays `"winder"` (it is in callers and keys) and means "the solve PC"; `pc` tells which one.
- 2026-12-28 Decided: the name comes from the solving PC itself, not from the setting, so a solve redone here while Winder is away says `MSI`.

## Next steps
1. Coordinator, from a coord worktree on main after this merges: `git apply docs/handoffs/_log/SOLVE-HOST_run2.patch`, run
   `tests/test_solve_host.py tests/test_winder_compute.py`, land. Restart the runner between solves; its log must show "solve PC winder (default)".
2. Equal-numbers test on the new PC, before the switch and without touching the live runner: in one shell set `PX2_FE_CACHE` to a **new
   empty folder**, `PX2_FE_SSH_HOST` and `PX2_FE_SSH_CONFIG` to the new PC, then solve. Without the empty folder the stored Winder result
   comes back. The runner's queue is in the cache folder, so these solves go straight over ssh. Check that `r["pc"]` is the new PC.
3. Switch: create `STOP_RUNNER`, stop the runner after a "solve done" line, write the file, remove `STOP_RUNNER`, start the keeper. Example:
   `{"host": "<alias>", "ssh_config": "C:/PX2work/run2_state/<folder>/ssh_config", "threads": 8, "ram_gb": 32}`.
   Back to Winder: the same steps, with the file moved to `_archive/`.
