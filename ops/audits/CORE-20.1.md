# Audit CORE-20 #1 — REWORK
Branch `task/CORE-20`, commit 3cad5c59cca8 (base 8e79898408f0), 2026-12-01, auditor AUD-W on WINDER.

One finding, a repeat of CORE-02.1 finding 1: two committed files are CRLF in an LF repository. The substance reproduces exactly: values, sources, provenance, the before/after table on all 7 presets, drift counts, convergence and the full suite. Fix the line endings and this passes.

## What it has to do (A.1, my words)
Put Gabriel's three answers of 2026-12-01 into the twin's named limit values, each with its source file and `assumed` provenance:
- limb strain design target at full draw: 0.77 %, replacing 1.0 %.
- hand-force design target: 120 N at the ArmSpacer centroid (R 216.77), replacing 100 N.
- the lever's 135 deg maximum: 140 deg.

Every fail limit (150 N, strain warn 1.2 % / fail 1.5 %) and every check definition stays as it is. Report which rows change status per shipped preset. Frozen presets untouched, no test edited, suite green.

## Assumptions: mine vs the builder's
| Item | Primary source (mine) | Builder | Match |
|---|---|---|---|
| 0.77 % | gabriel-answers-2026-12-01.md "Strain limit (item 3)" | `limits.limb_strain_target.value` 0.77, source = that file | yes |
| 120 N at grip | same file, "Hand force cap" + "Grip point (item 5)": ArmSpacer, centroid R 216.77 | `hand_force_target` 120; grip from base preset 216.77 | yes. Snapshot `2026-12-01_asbuilt.json` line 7916: `radius_from_lever_pivot_mm` 216.7747, range 203.2138–227.462 |
| 140 replaces 135 | same file, "Crank (item 5)"; HANDOFF line 281 "112° usable, 135° max in CAD" | `lever.max_cad_angle_deg` 135→140; cap 140 kept, source moved to the answer file | yes. The 135 is `max_cad_angle_deg`, not `usable_angle_deg` 112. The acceptance says "usable lever limit" loosely; the source names 135 |
| "the one named place CORE-02 created" | schema.py `DesignTarget` docstring and base `limits.md`: "the default in schema.py, or `limits.<name>.value` … in a new dated preset" | new preset `asbuilt_2026_12_01_gabriel_limits` | allowed by CORE-02. Schema defaults are pinned by `tests/test_targets.py:36-53,109`, so that route needs a test edit. Decision logged: main `ops/decisions/CORE.md:30` |
| Strain row | `draw_force.peak_strain_pct` (peak over the draw), `targets.py` `_target_row` | unchanged | yes |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **Two committed files are CRLF in an LF repository.** `.gitattributes` is `* -text`, so the bytes are committed as written. This is the defect CORE-02.1 finding 1 sent back to this lane; SUP's 05:50 line on CORE-02 required LF.<br>(a) `docs/core/limits.md` is LF at base and CRLF at HEAD. The diff shows all 129 lines rewritten (+129/−80) where the real change is +51/−2. The section the auditor and later readers need to review is buried, and any concurrent LF edit of `limits.md` from another branch conflicts on the whole file.<br>(b) `data/presets/asbuilt_2026_12_01_gabriel_limits.json` is CRLF (158 CR); the other 6 presets are LF. The cause is in the generator: `make_gabriel_limits_preset.py` `main()` uses `Path.write_text` without `newline="\n"`, so on Windows it emits CRLF. `test_preset_file_is_what_the_generator_writes` compares parsed JSON, so it cannot catch this.<br>Measured cost today: a trial merge onto origin/main (a523132) is clean, and no other open task branch touches either file. The cost is review and future merges, not today's merge. | CR count base→HEAD: limits.md 0→129, preset 0→158 (all other presets 0). `--stat`: 209 changed lines plain, 53 with `--ignore-cr-at-eol` | `git show 8e79898408f0:docs/core/limits.md \| file -` vs `git show HEAD:docs/core/limits.md \| file -`; `git diff --stat 8e79898408f0 HEAD -- docs/core/limits.md` vs the same with `--ignore-cr-at-eol`; `for f in data/presets/*.json; do echo $f $(tr -cd '\r' < $f \| wc -c); done`. **Fix:** `sed -i 's/\r$//'` on both files; in `make_gabriel_limits_preset.py` write with `newline="\n"` (e.g. `out.open("w", encoding="utf-8", newline="\n")`) and regenerate. Then `git diff --stat` should equal the `--ignore-cr-at-eol` stat. |

## Checked and fine
- **Values, sources, provenance.** The three values match Gabriel's file. Each `source` cites `ops/requests/done/gabriel-answers-2026-12-01.md` with its section, and `provenance` is `assumed`.
- **Only the named fields move.** I diffed the loaded base and new presets myself, recursing into lists as well as dicts (the builder's test only flattens dicts). Changed: `name`, `description`, `lever.max_cad_angle_deg`, and the `value`/`source`/`note` fields of the three targets. Nothing else. Fail limits stay at 150 N and 1.2 / 1.5 %; `grip_radius_mm` 216.77 and `usable_angle_deg` 112 are unchanged. Script: `C:\PX2work\run\AUD-W.scratch\pdiff.py`.
- **No test edited, no frozen file touched.** `git diff --stat 8e79898408f0 HEAD -- data tests` lists only the two new files. No sim file changed.
- **Status logic unchanged.** `targets.py` keeps FAIL > cap, WARN > max_cad, else PASS. Only a second note wording was added, and it is used only when `max_cad_angle_deg >= cap`. At 135 < 140 that branch is dead for every other preset, so their notes are untouched. `drift.py` changes one note string in FIELD_MAP.
- **Before/after table reproduced exactly on all 7 presets.** `PYTHONPATH=. python docs/core/limits_before_after.py C:\PX2work\run\AUD-W.scratch\before_after.json`: 31 rows each, the same 4 rows differ, no value moves.
  - hand-force target turns PASS for 6 presets (114.04 / 108.68 / 100.93 N vs 120); cad_baseline stays WARN at 653.22 N.
  - rear-stop angle turns PASS at 139.69 vs 140 for the asbuilt presets. The R 85 presets stay FAIL at 148.07; cad_baseline stays PASS at 119.64.
  - strain target stays WARN everywhere (1.0004 %, cad_baseline 1.1898 %, vs 0.77).
  - full-draw angle stays WARN; only its limit column changes 135→140.
  - All matches the report and `limits.md`.
- **Convergence (D), hand-force PASS.** `carriage_samples` 300 / 600 / 1200 gives 114.0419 / 114.0425 / 114.0428 N, all PASS. The rear-stop angle is closed-form: 139.69 at every step. Script: `C:\PX2work\run\AUD-W.scratch\conv.py`.
- **Drift.** `python -m tools.drift --preset` gives identical class counts for the base and the new preset: DRIFT 9, EXPLAINED 4, INFO 5, MATCH 101, MATCH-DOC 9, PENDING 5. `lever.max_cad_angle_deg` is INFO, twin 140 vs CAD 139.689.
- **Full suite** on WINDER, HEAD 3cad5c5: 370 passed, 0 failed, 0 errors, exit 0. Output: `C:\PX2work\run\AUD-W.scratch\pytest_full.txt`.
- **Gaming (F).** The 0.31 deg rear-stop margin is by construction: CAD_CHANGES sec. 1 solved R 86.4 / L 125.4 for α 140 before this task. The 5.96 N hand-force margin is the value Gabriel quoted himself ("~114 N today") when he set 120. Neither was tuned here.
- **Provenance (H).** The values are `assumed`, the rows `simulated`; "validated" is not used.
- **Disclosure.** The usable-angle 112 left alone is disclosed, with request STR-1796117553 on origin/main. The handle clash under the new PASS is named in the row note and owned by CAD-04, whose board entry carries Gabriel's relief permission.

## Not checked, and why
- **Frozen-preset results bit for bit.** I did not rerun the builder's sha256 comparison. My argument rests on the diff instead: no sim changed, the new note branch is dead at 135, and the before/after run gives the same values for both columns.
- **Today's CAD at 139.69 deg** (handle clash, pivot-bolt clearance). That is a CAD read on the MSI and belongs to CAD-04.
- **Convergence of the strain value.** It is 1.0004 % vs 0.77, a 30 % overrun, so no plausible step change flips the status. It is STR's sim, and this task did not change it.
- **The carriage_statics hand-force model itself** (friction, quasi-static). STR's, unchanged here.
- **The physical basis of 0.77 %** (STR-05 literature median, free span). It is Gabriel's decision, out of scope.

## Out of scope (no effect on verdict)
- **Gabriel's limits are opt-in.** The schema defaults still carry the superseded 100 N / 1.0 % / 135, sourced to the North Star sec. 4 defaults. Any future as-built preset that does not copy `GABRIEL_2026_12_01` silently reverts to them; the report's "For the next lane" says so. Moving the defaults needs a decisions-log entry allowing the edit of `tests/test_targets.py`. That is for SUP; I recommend it once the frozen presets carry explicit targets.
- **The PASS depends on the assumed point of action.** At the ArmSpacer's inner edge (R 203.21) the hand force is 121.65 N, WARN vs 120; at the outer edge (R 227.46) it is 108.68 N. Gabriel fixed the grip at the centroid, so the PASS stands, but its margin rests on that assumption.
- **Latent note wording.** If `max_cad_angle_deg` were ever set above the cap, the new note in `targets.py` would print "PASS up to <max_cad>" while the status rule gives FAIL above the cap. No shipped preset does this.
- **Slow PC.** The full suite took about the same time as the builder logged (~15 min). There is no new slowness to report.
