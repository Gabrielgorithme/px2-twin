# Audit CORE-19 #1 — PASS
Branch `task/CORE-19`, commit 4bb9e06 (code 1b0dc48), base 29127ac. Audited 2026-12-01 by AUD-M2 on MSI.

## What it has to do (A.1, my words)
The drift detector refuses to run (CLI exit 3, five tests in `tests/test_drift.py` fail) when `data/cad_exports/` or `data/cad_snapshots/` holds an entry it has not classified. CAD-09 adds the folder `data/cad_exports/2026-12-01_CAD-09_raw/` and the file `data/cad_snapshots/2026-12-01_asbuilt_2.json`. This task has to record both as known but not read yet, with the readers coming in CORE-13. It must not weaken the guard and must change nothing else. No physical quantity is involved: no loads, frames, materials or numbers.

## Assumptions: mine vs the builder's
| Item | From the primary source (CAD-09 branch c1a168a) | Builder | Same? |
|---|---|---|---|
| New export entry name | `2026-12-01_CAD-09_raw` (`git ls-tree origin/task/CAD-09 data/cad_exports`) | same | yes |
| New snapshot name | `2026-12-01_asbuilt_2.json` | same | yes |
| asbuilt_2 already in KNOWN_SNAPSHOTS on main? | no (`git show origin/main:px2_twin/core/drift.py \| grep asbuilt_2`: no hit) | no, so classified | yes |
| The raw folder is the source of asbuilt_2 | `build_cad09.py` lines 14/17: `RAW = .../2026-12-01_CAD-09_raw`, `OUT = .../2026-12-01_asbuilt_2.json`; snapshot field `"raw": "data/cad_exports/2026-12-01_CAD-09_raw/"` | "raw SolidWorks reads behind asbuilt_2.json" | yes |
| Anything else new under exports/snapshots in CAD-09 | only `tools/` (already classified) | same | yes |
| Readers owned downstream | CORE-13's acceptance on BOARD names asbuilt_2.json and "classified in KNOWN_SNAPSHOTS with readers" | "readers come in CORE-13" | yes |

## Findings
None that change the verdict.

## Checked and fine
| Check | Result | Reproduce |
|---|---|---|
| Diff scope | +3 lines in `px2_twin/core/drift.py`, two dict entries only, plus the report. No change under `tests/`, to `unclassified_exports`, `unclassified_snapshots`, the exit-3 path, tolerances or FIELD_MAP | `git diff 29127ac4a324 4bb9e06 --stat` |
| Wording like CAD-02_raw | "not read directly: the raw SolidWorks reads behind data/cad_snapshots/2026-12-01_asbuilt_2.json, which is not read yet (readers come in CORE-13)". The snapshot entry starts with "not read yet", so it doesn't claim to be a read (the test convention is that "read" entries start with `read`) | `git show 4bb9e06:px2_twin/core/drift.py \| sed -n 47,72p` |
| Deadlock reproduced (control) | origin/main (89db95f) + CAD-09 (c1a168a), without CORE-19: `tests/test_drift.py` gives the 5 failures named in SUP-1796107978: `test_cli_exit_codes` (3 == 1), `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, `test_missing_positions_file_is_a_failure_not_a_skip`, `test_unparsable_snapshot_is_exit_2`, `test_quoted_matches_are_tagged_in_the_cli` | worktree `AUD-M2.scratch/m_nofix`, merge of origin/main and origin/task/CAD-09; `python -m pytest -q -p no:cacheprovider tests/test_drift.py` |
| Fix, branch + CAD-09 (acceptance) | clean merge; `tests/test_drift.py` 127 passed | `AUD-M2.scratch/m_cad09` (merge 6fc7658 of 4bb9e06 and c1a168a), same command |
| Fix, current main + branch + CAD-09 (the real merge) | clean merge (main changed drift.py at FIELD_MAP lines ~1199, no conflict); 127 passed | `AUD-M2.scratch/m_main` (2e9aa09), same command |
| Branch alone | `tests/test_drift.py` 127 passed | `C:\PX2work\wt\AUD-M2`, same command |
| Guard still refuses an unknown export | on the m_main merge with an empty `data/cad_exports/ZZ_unknown_pack/` added: the same 5 tests fail again | `mkdir data/cad_exports/ZZ_unknown_pack` in m_main, rerun, then `rmdir` |
| Guard still refuses an unknown snapshot | on m_main with a copy `data/cad_snapshots/ZZ_unknown.json`: `test_cad02_snapshot_and_cad01_pack_are_classified_and_read` fails | copy the file in, rerun (the copy was moved to `AUD-M2.scratch/ZZ_unknown.json.moved` afterwards) |
| Full suite on the branch | exit 0: 301 passed, 1 skipped, 1 warning (Starlette deprecation). Ran 09:15 to 09:39 (about 25 min, PC under load). The skip is `tests/test_px2ops_identity.py::test_printed_fix_as_printed_keeps_a_hand_resolved_merge[bash]` ("no bash": Git Bash not found from the background shell). Rerun alone, that file gives 21 passed with no skip. It is ops tooling, not touched by this diff. The builder reported 302 passed with no skip, which matches once the skip is counted | `python -m pytest -q -p no:cacheprovider` at 4bb9e06; log `C:\PX2work\run\AUD-M2.scratch\core19_full.log` |
| Provenance | no numbers introduced; nothing to label | — |

## Not checked, and why
- The contents of `asbuilt_2.json` and the raw reads: not read, and not in scope. That is CORE-13 (it was CAD-09's audit before that).
- Sections D, E and G (convergence, part sanity, reality cross-check) do not apply: no solver, geometry or part is touched.
- I did not open the builder's full-suite log. The report gives its path mangled (`C:\PX2workun\CORE.scratchull19.txt`: `\r` and `\f` were read as escape characters), so I could not find it. My own full-suite run above stands in for it.
- I did not check other open branches for new unclassified entries. Only CAD-09's tree was checked.

## Out of scope (does not change the verdict)
1. Builder report: both scratch paths are mangled by escape characters (`C:\PX2workun\CORE.scratch\merge19`, `...ull19.txt`), so the evidence it cites cannot be found from the report.
2. Until CORE-13 lands, drift will run green with CAD-09's second as-built read classified but unread. Every value CAD-09 measured (string seat at two μ regimes, plate y bands, slots, limb tip clamp) is still compared only against the earlier sources. That is what the task asked for and CORE-13 owns it. But a green drift run between the CAD-09 merge and CORE-13 does not mean "agrees with CAD-09".
3. The scratch worktrees `AUD-M2.scratch/{m_cad09,m_main,m_nofix,cad09_only}` are left in place (no deletion). They are registered as git worktrees of `C:\PX2work\wt\AUD-M2`.
