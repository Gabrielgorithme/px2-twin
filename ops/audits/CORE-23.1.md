# Audit CORE-23 #1 — PASS
Branch `task/CORE-23`, commit 3227d91 (base f968b1a), audited 2026-12-01 on MSI by AUD-M.

## What it has to do (A.1, my words)
Drift refuses any file in `data/cad_snapshots/` that `KNOWN_SNAPSHOTS` does not classify (tools/drift.py exits 3, and `test_cad02_snapshot_and_cad01_pack_are_classified_and_read` fails). CAD-10 adds `2026-12-01_anchor_envelope.json`. The task adds exactly one entry that classifies it truthfully as not a CAD reading of twin parameters. The guard, the tests, the tolerances and the comparisons stay as they are. The entry must merge with CAD-10 and, in either order, with CORE-19, which edits the same file, and `tests/test_drift.py` must stay green. It has no physical part, load or frame, so sections A.2, D, E and G of the standard do not apply.

## Assumptions: mine vs the builder's
- **The file is not a reading of twin parameters.** I read the envelope on origin/task/CAD-10 (c7e4c1a, 194 764 bytes). Its top-level keys are provenance, frame_check, cad02_snapshot, cad02_cited, full_draw, pose_margin, z_band, carriers, anchors and limb_width. Those are derived keep-outs and anchor picks for STR. The CAD values it holds (LeftCam origin z, CableKnob groove, the full-draw pose) are cited from `2026-12-01_asbuilt.json`, which drift already reads as `ASBUILT_FILE`. Its provenance says `measured_values: 0`, and SolidWorks was not opened. The builder's classification agrees, although the builder says it did not read the file. That is accepted, because the request worded the entry; I did the check here instead.
- **Nothing parses the entry text.** The only `startswith` checks are on `ASBUILT_FILE` and `PACK_DIR` (`tests/test_drift.py:199-200`), so the wording has no effect on behaviour.

## Findings
None that change the verdict.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none | — | — |

## Checked and fine
- **Diff scope (F).** 2 files: `px2_twin/core/drift.py` +2 lines inside `KNOWN_SNAPSHOTS`, and `ops/reports/CORE-23.md`. `tests/` and `tools/` have 0 diff lines. `unclassified_snapshots()` and `unclassified_exports()` are untouched. Reproduce: `git diff --stat f968b1a 3227d91`, and `git diff f968b1a 3227d91 -- tests tools | wc -l` gives 0.
- **Failure without the fix.** origin/task/CAD-10 alone: `python -m tools.drift --quiet` gives rc 3, and `tests/test_drift.py` FAILS `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`.
- **CORE-23 + CAD-10** (scratch merge): drift rc 1 (the intended red rows, as on main; not 3), and `tests/test_drift.py` gives 127 passed, rc 0.
- **CORE-23 + CAD-10, then CORE-19**: `drift.py` auto-merges and holds both entries (lines 56 and 61). Drift rc 1, and test_drift gives 127 passed.
- **CORE-19 + CAD-10, then CORE-23**: `drift.py` auto-merges. Drift rc 1, and test_drift gives 127 passed.
  Both orders hit an add/add conflict in `ops/run/requirements.extra.txt` (main `networkx` against CORE-19 `networkx==3.7`). It comes from CORE-19 against main, not from this task, and the builder reported it. For my runs I resolved it with CORE-19's pinned line.
  Reproduce: `git worktree add --detach <s> 3227d91; cd <s>; git merge origin/task/CAD-10; git merge origin/task/CORE-19; python -m pytest -q tests/test_drift.py` (resolve requirements.extra.txt to `networkx==3.7`).
- **Full suite on the branch (MSI):** 365 passed (72×5+5 progress dots, no F/E; this config prints no count line), rc 0, the existing scipy IntegrationWarning only. Matches the builder's 365. Reproduce: `python -m pytest -q` at 3227d91.
- **Provenance (H):** no number is produced. The report labels nothing it shouldn't.

## Not checked, and why
- I did not run the full suite on the CAD-10 merges. The acceptance asks only for test_drift there, and CAD-10's own audit owns its suite.
- I did not audit the content of the anchor envelope (keep-outs, picks, pose margins). That belongs to CAD-10. Here I checked only that the file is not a reading of twin parameters.
- I did not check whether drift *should* compare the envelope's post keep-outs against the twin's cable posts. That is a future reader (CORE-13 or later), out of scope. The builder notes it.

## Out of scope (no effect on verdict)
- CORE-19 must resolve the `requirements.extra.txt` add/add conflict with main before it merges. The builder flagged it to SUP.
