# CORE-23 Classify CAD-10's anchor envelope in the drift detector so CAD-10 can submit
Branch `task/CORE-23`, 3 commits on top of main f968b1a, 2026-12-01.

## Result
One entry has been added to `KNOWN_SNAPSHOTS` in `px2_twin/core/drift.py`:

```
"2026-12-01_anchor_envelope.json": "not a CAD reading of twin parameters: CAD-10 cable-anchor envelope, derived from the
                                    CAD-01 pack and the CAD-02 snapshot; read by STR, no twin parameter read from it",
```

The entry sits with the other "not a CAD reading" entries, after `trigger_v3_spec_B.json`. It does not go at the end of the dict, where CORE-19 adds `2026-12-01_asbuilt_2.json`. I first appended it at the end and got a textual conflict with origin/task/CORE-19 (d689e26). Moved, it auto-merges in both orders. Nothing else changed.

| Tree | `tools/drift.py --quiet` | `tests/test_drift.py` |
|---|---|---|
| origin/task/CAD-10 c7e4c1a alone | exit 3 (STALE: `2026-12-01_anchor_envelope.json` not classified) | FAILED `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, rc 1 |
| task/CORE-23 9095025 + CAD-10 c7e4c1a (local merge 17ab9e7) | exit 1 (red rows on purpose, as on main; not 3) | 127 passed, rc 0 |
| + CORE-19 d689e26 on top | drift.py auto-merges | rc 0 |
| CORE-19 + CAD-10, then CORE-23 merged last | drift.py auto-merges | rc 0 |

## Acceptance
1. **Entry added, classified as not a CAD reading of twin parameters: PASS.** The wording is the one the request gives. Command: `git diff origin/main -- px2_twin/core/drift.py`.
2. **No test, tolerance or comparison edited; the guard is unchanged: PASS.** The diff touches only `px2_twin/core/drift.py`, +2 lines in the `KNOWN_SNAPSHOTS` dict. `unclassified_snapshots()`, `unclassified_exports()`, `tools/drift.py` and `tests/` are untouched. Command: `git diff --stat origin/main`.
3. **Full suite green on the branch; test_drift green on a merge with origin/task/CAD-10: PASS.** For the drift tests on the merge, see the table above: `git merge origin/task/CAD-10` in a scratch worktree, then `python -m pytest -q -rfE tests/test_drift.py`. Full suite on the branch: see "Full suite" below.
4. **Small task; works in either merge order with CORE-19: PASS.** CORE-19 is still open (not on origin/main). Both orders auto-merge `drift.py` and leave `tests/test_drift.py` at rc 0.

### Full suite
`python -m pytest -q` on task/CORE-23 at 9095025, run on Winder 11:02:59 to 11:23:39 (20 min 40 s): 365 passed, 0 failed, 0 skipped, exit 0. The only warnings are the existing ones (starlette httpx deprecation, scipy IntegrationWarning in `test_sections_ripped.py`). Log: `C:\PX2work\run\CORE.scratch\CORE-23_full.txt` (outside git).

## Assumptions
None. No number is produced or changed.

## Alternatives considered
None needed. The one real choice was where the entry goes in the dict. I put it with the other non-reading snapshots, which avoids the merge conflict with CORE-19.

## What I did not do or check
- I did not read or check the content of the anchor envelope. Classifying it says only that drift does not compare it against twin parameters.
- I did not run the full suite on the merge with CAD-10. I ran only `tests/test_drift.py` there, as the acceptance asks.

## For the next lane
- **CAD-10:** merge origin/main once this is merged. Your branch then passes `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, and `tools/drift.py` returns 1, not 3.
- **CORE-19 / supervisor:** `ops/run/requirements.extra.txt` has an add/add conflict between origin/main (`networkx`) and origin/task/CORE-19 (`networkx==3.7`). It does not come from this task and shows up in any merge of CORE-19. CORE-19 should merge main and keep one line, most likely the pinned `networkx==3.7`.
- **CORE-13 or a later task:** if drift should ever check the CAD-10 envelope (for example, the post keep-outs against the twin's cable post positions), the entry has to change to `read ...` and get reader rows.
