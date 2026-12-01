# Audit CORE-27 #1 — PASS
Branch `task/CORE-27`, commit 96ce8904edf5 (base c70014f809ba), audited on WINDER by AUD-W, 2026-12-01.

## What it has to do (A.1, my words)
The drift CLI refuses (exit 3, STALE) any file in `data/cad_snapshots/` or entry in `data/cad_exports/` that is not listed in `KNOWN_SNAPSHOTS` / `KNOWN_EXPORTS`. CAD-11 adds one snapshot and one raw-export directory, so CAD-11's branch fails five drift tests and cannot submit, and CORE-25 (the readers) waits on CAD-11. The task registers exactly those two names, honestly worded as "not read yet / not read directly, readers in CORE-25", and changes nothing else. The guard must still refuse anything else that is new. The result must stay green when merged with CAD-11, and with CORE-23 in either order. No physical quantity is involved.

## Assumptions: mine vs the builder's
| Item | From the primary source | Builder | Match |
|---|---|---|---|
| New top-level names CAD-11 adds under `data/cad_*` | `git diff origin/main...origin/task/CAD-11 --name-status -- data`: `cad_snapshots/2026-12-01_cam_grooves_hooks.json`, `cad_exports/2026-12-01_CAD-11_raw/` (12 files), `cad_exports/tools/build_cad11.py` (`tools` already classified) | the same two names | yes |
| Snapshot content behind the wording | top-level keys `cam` (primary_track, cable_track, groove_section), `hooks` (bearing_edge, edge_break, ...), `tip_clamps_right` | "cam groove tracks, hook bearing edge, right tip clamps" | yes |
| Raw export | part-level JSON reads (`cad11_leftcam_*`, `cad11_clamps_*`, `cad11_plateslider_*`, ...) | "raw SolidWorks part reads behind the snapshot" | yes |
| CORE-23 status | merge 9b2a5fa is on origin/main and is an ancestor of HEAD (`git merge-base --is-ancestor 9b2a5fa HEAD`) | already contained | yes |
| Numbers | none produced | "Assumptions: none" | yes |

## Findings
None that change the verdict.

## Checked and fine
- **Scope (B, F).** `git diff c70014f809ba HEAD --stat`: only `px2_twin/core/drift.py` (+4, two dict entries) and `ops/reports/CORE-27.md`. No test, tolerance, comparison or guard edited. `unclassified_snapshots()` / `unclassified_exports()` (drift.py:1837-1847) are unchanged. The wording mirrors the CORE-19 entries (`2026-12-01_asbuilt_2.json`, `2026-12-01_CAD-09_raw`).
- **Reproduce (C), merge order 1:** HEAD + origin/task/CAD-11 (1d5aa2a), scratch merge 55746da, clean. `python -m pytest -q tests/test_drift.py`: 127 passed. The five named tests (`test_cli_exit_codes`, `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, `test_missing_positions_file_is_a_failure_not_a_skip`, `test_unparsable_snapshot_is_exit_2`, `test_quoted_matches_are_tagged_in_the_cli`) PASSED with `-rA`. `python -m tools.drift --quiet` exits 1, the same as current main (9c54b10, exit 1).
- **Reproduce (C), merge order 2:** origin/task/CAD-11, then current origin/main, then 96ce890; scratch merge e06ec67, clean. drift.py is byte-identical to the branch's. test_drift: 127 passed, the five named tests pass, CLI exits 1.
- **Control:** origin/task/CAD-11 alone: CLI exits 3 with STALE for exactly `2026-12-01_cam_grooves_hooks.json` and `2026-12-01_CAD-11_raw`; test_drift has failures. This reproduces the deadlock the task is meant to break.
- **Guard still bites (on merge 55746da):** an unregistered probe snapshot `data/cad_snapshots/zz_audit_probe.json` gives exit 3. An unregistered probe export dir `data/cad_exports/zz_audit_probe/` gives exit 3. Both probes were removed afterwards.
- **The tests depend on the change (mutation):** removing the `2026-12-01_CAD-11_raw` entry on the merge makes `test_quoted_matches_are_tagged_in_the_cli` fail. Removing the snapshot entry makes `test_cad02_snapshot_and_cad01_pack_are_classified_and_read` fail. The file was restored and the tree is clean.
- **Full suite on the branch (my run):** `python -m pytest -q -rfE -p no:cacheprovider` at 96ce890 in `C:\PX2work\wt\AUD-W`: 370 passed, 0 F/E/s, exit 0, finished 13:37:40 (about 30 min). Log: `C:\PX2work\run\AUD-W.scratch\full_branch.log`. This matches the builder's 370 (their log `C:\PX2work\run\CORE.scratch\full27b.log` exists and ends with EXIT 0 at 13:07:41).
- **Provenance (H):** no numbers are reported. Nothing is called validated.

## Not checked, and why
- The full suite on the merge with CAD-11: the acceptance asks only for test_drift there. The merge adds data, a CAD tool script and docs, and no `px2_twin`/`tests` code (`git diff origin/main...origin/task/CAD-11 --name-only -- px2_twin tests` is empty).
- CAD-11's snapshot values themselves (geometry, frames, units): out of scope. They are registered as "not read yet" and belong to the CAD-11 audit and to CORE-25.
- A, D, E and G as physical checks (loads, convergence, part sanity, CAD comparison): not applicable. This is a registry entry with no geometry or simulation.
- Merges with future branches (CORE-13, CORE-25): they do not exist on origin yet.

## Out of scope / notes for the lane (do not change the verdict)
- `ops/reports/CORE-27.md` line 30-31: the two log paths contain literal control bytes. `\r` became 0x0D and `\f` became 0x0C, so `C:\PX2work\run\CORE.scratch\full27b.log` reads as `C:\PX2workun\CORE.scratchull27b.log`. Commit 1a1be8a ("fix log path") did not fix it. Reproduce: `grep -n "Log:" ops/reports/CORE-27.md | od -c | sed -n '12,14p'`. The evidence file exists and agrees with my rerun, so the acceptance is still met. The likely cause is report text passed through an escape-interpreting shell (`echo -e` / printf); the CORE lane should write paths with forward slashes or through the Write tool.
- For CORE-25: when the readers land, both entries must change from "not read yet" to "read: ...", as the builder's hand-off says.
