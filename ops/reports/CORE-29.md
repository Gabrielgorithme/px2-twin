# CORE-29 Add a test that fails on CRLF line endings in tracked Python, Markdown and JSON files written by the lanes
Branch `task/CORE-29`, 3 commits on top of main e751a6f (test, report, report final), 2026-12-01.

## Result
New `tests/test_line_endings.py` (4 tests). It scans every file git knows about (`git ls-files --cached --others --exclude-standard`: tracked, plus untracked non-ignored so a new file is caught before its commit) matching `px2_twin/**/*.py`, `tests/**/*.py`, `docs/**/*.md|json`, `data/presets/**/*.md|json`: 153 tracked files on main today. A file fails on any CR byte (CRLF, mixed, or lone CR). The 28 in-scope files that are CRLF on main sit in a named `LEGACY` dict, each tagged with its owning lane; a listed file that becomes LF passes with no CORE change. CORE's own paths hold **0** CRLF files, so nothing was converted and no file other than the new test and this report changed (`git diff --name-status origin/main..HEAD`).

| Test | What it proves |
|---|---|
| `test_no_cr_outside_legacy_list` | the gate: any in-scope CR file not in `LEGACY` fails, listing every offender |
| `test_scope_is_not_empty` | git ls-files works and the scope reaches > 100 files incl. engine.py, test_golden.py, cycle_contract.md, frozen preset (guards against a vacuous pass) |
| `test_legacy_entries_are_in_scope_and_owned_by_their_lane` | no legacy entry is in CORE's paths or mis-tagged; the owner prefixes are copied from `ops/BOARD.json` `lanes` |
| `test_scan_flags_crlf_mixed_and_lone_cr_and_ignores_out_of_scope` | the scan function flags CRLF, mixed and lone CR at depth under each root, and ignores `data/cad_exports`, `.csv`, `tools/` |

Live negative check: an untracked `docs/core/_crlf_probe.md` containing `x = 1\r\n` made `test_no_cr_outside_legacy_list` fail naming that file; with it removed (moved to scratch) the file passes.

### Legacy list (CRLF on main e751a6f), by lane
SUP counted 27 at 15:50; there are 28 now. The difference is within STR (SUP said 20, now 21).

- **STR (21):** `docs/strings/_archive/fatigue_v3_2026-12-01.md`, `docs/strings/_archive/map.issue2.md`, `docs/strings/_archive/map_summary.issue2.json`, `docs/strings/_archive/map_tables.issue2.md`, `docs/strings/baseline_metrics.json`, `docs/strings/cad_string_path_metrics.json`, `docs/strings/fatigue.md`, `docs/strings/map.md`, `docs/strings/map_summary.json`, `docs/strings/map_tables.md`, `docs/strings/positions_metrics.json`, `docs/strings/root_model.md`, `docs/strings/root_model_results.json`, `docs/strings/sections_metrics.json`, `px2_twin/sims/draw_force/root.py`, `px2_twin/sims/string_opt/map_report.py`, `mesh_track.py`, `root_study.py`, `sweep.py`, `sweep_stages.py`, `test_sweep.py` (mixed: 73 of 120 lines CRLF)
- **TRIG (3):** `docs/trigger_v3/asbuilt_geometry_tables.json`, `px2_twin/sims/latch_contact/asbuilt_geometry.py`, `px2_twin/sims/latch_contact/test_asbuilt_geometry.py`
- **BAL (2):** `docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json`, `px2_twin/sims/shot_energy/test_masses.py`
- **CAD (1):** `docs/cad/CAD_CHANGES_2026-12-01.md`
- **VIS (1):** `docs/show/checks/render_checks.json`

None of these is a SolidWorks export, so the "external tool" exclusion is not used. They are listed only under the SUP 15:55 ruling (outside CORE's paths).

## Acceptance
1. **New test only; no existing test, threshold or check edited; `.gitattributes` unchanged.** PASS. `git diff --name-status origin/main..HEAD` gives `A tests/test_line_endings.py` and `A ops/reports/CORE-29.md` only. `tests/test_core_line_endings.py` (CORE-20) is left as it is, overlapping on presets and docs/core.
2. **Scope and CRLF files on main listed, then converted or excluded with a reason.** PASS. Scope as above. The 28 files are listed by lane above. 0 are in CORE's paths, so 0 were converted. The `git diff --ignore-cr-at-eol` proof is vacuous because nothing was converted. Command: `python -m pytest -q tests/test_line_endings.py`.
3. **Full suite green.** PASS, 487 passed (details below).
4. **SUP ruling: legacy list with owners; strict elsewhere; a converted file passes.** PASS. `LEGACY` maps path to lane. The gate only skips files in `LEGACY`. The check is "CR present", so an owner's LF conversion passes with no CORE edit.

Full suite: **PASS**, 487 passed, 0 failed, 0 skipped, exit 0 (`python -m pytest -q -p no:cacheprovider` on branch commit 26e5c7b; the project addopts `-q` doubles to `-qq`, which drops the count line, so the count comes from the 487 progress dots). Warnings: a Starlette deprecation and scipy IntegrationWarning in STR's `test_sections_ripped.py`, both already on main. The first attempt was killed at its 20 min tool limit, about 16 % done: Winder was CPU-bound, with another lane's process using about 1480 s of CPU. This was logged with `event info`. The rerun completed.

## Assumptions
None numeric. The owner prefixes in the test are copied from `ops/BOARD.json` (2026-12-01). If a lane's paths change, `test_legacy_entries_are_in_scope_and_owned_by_their_lane` may need the copy updated.

## Alternatives considered
- Converting the 28 files here: rejected by the SUP ruling (outside CORE's paths, and it would conflict with open branches).
- Reading `ops/BOARD.json` live for ownership: rejected. It would couple the test suite to ops state, which changes on every state transition. A static copy is used instead.
- Scanning only `git ls-files` (tracked): widened to include untracked non-ignored files. Lanes run the suite before committing, and the CRLF usually comes from a newly written file.

## What I did not do or check
- Out of scope and not gated: CR also appears in `data/cad_exports/**` (SolidWorks/export pipeline, about 135 files), `data/cad_snapshots` (4), `data/meshes/px2_2026-11-15` (2), `docs/**/*.csv|txt|html|py` (docs/ballistics 6, docs/strings 5, docs/trigger_v2/viz 1, docs/trigger_v3 1), `px2_twin/**/*.json` (4) and `ops/` (13). None of these is in CORE's paths. Widening the scope would be a separate task.
- `tools/*.py` (5) and `px2_twin/web` JS/HTML/CSS are LF today but not gated.
- Moving a legacy CRLF file to `_archive/` under a new name makes it a new path, so the test fails. The owner must convert it to LF while moving it, or first. This is by design ("strict on every other file").

## For the next lane
- Write text with `Path.write_text(s, encoding="utf-8", newline="\n")` or `open(..., "w", newline="\n")`. `.gitattributes` is `* -text`, so git commits whatever bytes are written.
- Owners of the legacy files: converting yours to LF needs no CORE change. Converting with `python -c "p=...; p.write_bytes(p.read_bytes().replace(b'\r\n', b'\n'))"` keeps `git diff --ignore-cr-at-eol` empty. A CORE follow-up can then shrink `LEGACY`.
- The test runs in under 2 s.
