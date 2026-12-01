# Audit CORE-02 #2 — PASS
Branch `task/CORE-02`, commit cfc5170 on base 7865035, audited 2026-12-01 by AUD-W2 on WINDER.

No finding. The three findings of audit #1 are fixed, the numbers reproduce, no existing row moved, the tests catch a broken row. One note on the STR-02 figures (stale by one reissue, pinned to a commit and labelled not audited) is listed under its own heading with numbers; I did not make it a finding and say why there.

## What it has to do (A.1, my words)
Rules and software, no physical part. The twin's limits were looser than Gabriel's defaults. The task puts 100 N at the lever grip and 1.0 % limb strain into `LimitsSpec` as named values with source and provenance, beside the old limits (150 N; 1.2 / 1.5 %), which must not move; a design is then shown against both, and the strain value can be replaced in one place when fatigue evidence is accepted. No existing row may change in value, limit or status. It must also evaluate the crank opening where it is largest, at the rear stop (rear pin B x −183.52), against the 135 deg lever limit, say from the source what 135 deg protects, and, by the supervisor's decision of 05:45, warn from 135 to 140 and fail above 140, with 140 as a new named value next to 135. The rest is reporting with true labels: hand force at three grip radii, STR-05 and STR-02 figures with their audit state.

## Assumptions: mine vs the builder's
From `Handoff_2026-11-29/HANDOFF.md`, `CAD_CHANGES_2026-11-29.md`, `data/cad_snapshots/2026-12-01_asbuilt.json`, `docs/strings/fatigue.md` on main, `docs/strings/map.md` on origin/task/STR-02, the presets, before reading the report.

| Item | Mine, from the source | Builder | Same? |
|---|---|---|---|
| Targets | 100 N at the grip, 1.0 % strain, NORTH_STAR §4 defaults (`assumed`) | same | yes |
| Fail limits | 150 N; 1.2 / 1.5 %; untouched | untouched | yes |
| Linkage | pivot B(−229.89, 6.0), rear pin z 6.0, so P→pin is horizontal, d = 46.37 at the stop; as-built R 86.4, L 125.4; frozen R 85, L 126.75; cad_baseline L 114.75, stop −184.12 | same, from the presets | yes |
| Angle at the rear stop | law of cosines by hand: 139.69 (as-built), 148.07 (frozen), 119.64 (cad_baseline); CAD_CHANGES §1 table 139.7 / 148.1 | 139.69 / 148.07 / 119.64 | yes |
| What 135 deg is | HANDOFF line 281 (112 usable, 135 max in CAD, lever has priority, handles adapt); CAD_CHANGES §6 lines 86–90 (39 mm³ in each of HandleLeft/Right at 139.7, onset 134.5, 42 deg halves it to 18.5 mm³, open for Gabriel); §1 line 23 (pivot bolt from about 141.5, 2.1 cm³ at 148, Gabriel capped the crank at 140); §10 line 173 (HandleStock corner clash closed, master part) | all four quoted, word for word, in the report, `docs/core/limits.md`, the module docstring; the row note carries all four in short form | yes |
| Status bands | SUP decision 05:45:49 on main: PASS ≤ 135, WARN > 135 and ≤ 140, FAIL > 140; 140 named, `assumed` | implemented so; `lever.max_cad_angle_deg` 135 untouched | yes |
| Grip radii | `lever_grip`: 216.7747 (ArmSpacer centroid, assumed), 203.2138–227.462 | same | yes |
| STR-05 | fatigue.md on main, STR-05 done: 0.77 % (0.40–1.23), pultruded 0.71 % (0.49–0.80), upper bound at the root | same | yes |
| STR-02 | not merged, state doing after audit #2. map.md on the branch today is the third issue, adb53bb, committed 06:43:35: about 3.7 N per J (fit 0.273 J/N, 914 valid geometries), own-side best 24.78 J at 121.5 N (E 35) / 138.8 N (E 40), today's build 100.9 N | second issue, 2454577: 4.0 N per J (0.249, 952), 24.80 J at 120.1 / 137.3 N, with the sentence "rework 2 has so far changed code only, the map file is still this one" | **differs: see the note below** |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| | none | | |

## Earlier findings (audit #1)
1. **Line endings: fixed.** All nine touched files are LF in index and worktree; `drift.py` 8 changed lines, `test_golden.py` 4, the same with and without `--ignore-cr-at-eol`. Merge with origin/main (762767b, which now holds CORE-09) is automatic. `git ls-files --eol px2_twin/core/drift.py tests/test_golden.py`; `git diff --stat 78650353065b HEAD`; `git merge-tree --write-tree HEAD origin/main`.
2. **Account of the 135 deg limit: fixed.** §1 and §10 are quoted beside line 281 and §6, checked against the source lines; the status was redecided by the supervisor on the whole text and recorded (ops/decisions/SUP.md 05:45:49, CORE.md 05:59:12). The row note names the open 39 mm³ interference in capitals; WARN does not hide it. `grep -n "140\|134.5\|141.5\|corner clash" "C:\Users\gabri\OneDrive\PX2\Handoff_2026-11-29\CAD_CHANGES_2026-11-29.md"`.
3. **STR-02 figures: fixed as asked** (the 2454577 figures, with the commit, "in rework after audit #2, not audited"), then overtaken by a new issue of the map; see the note.

## Checked and fine
- **Tests (acceptance "all tests green").** `python -m pytest -q` on cfc5170: 233 passed, exit 0 (about 30 min on a loaded Winder, finished 07:28). On the tree merged with origin/main 762767b (tree 3fae33c, scratch only): `tests/test_targets.py tests/test_golden.py tests/test_drift.py` 145 passed.
- **No existing check easier.** Sim dumps, the 28 pre-existing rows and every summary value except the three counts, five presets, base tree (`git archive 7865035`) against branch, my own script: the two JSON files are byte-identical (sha256 65735046… both). `PYTHONPATH=<tree> python C:\PX2work\run\AUD-W2.scratch\core02_rows.py out.json`, then `cmp`. `git diff --stat 78650353065b HEAD -- px2_twin/sims data ops/state` is empty: no sim, preset, snapshot or state file touched.
- **Reproduction (C), all `simulated`.** asbuilt_2026_11_30: hand force 108.6823 N WARN against 100, strain 1.0004 % WARN against 1.0, rear stop 139.69 deg WARN (0.31 to the cap, 1.81 to 141.5). frozen: 100.93 N / 1.0004 % / 148.07 deg FAIL. cad_baseline: 653.22 N WARN (existing row still FAIL at 150) / 1.1898 % / 119.64 deg PASS. Counts P/W/F: asbuilt 21/5/2 → 21/8/2, frozen 21/5/2 → 21/7/3, nut_z16 20/4/4 → 20/6/5, trigger_v3 25/3/0 → 25/5/1, cad_baseline 12/5/11 → 13/7/11. Three radii by runs: 108.68 N at 227.462, 114.04 at 216.7747, 121.65 at 203.2138. All equal to the report.
- **Kinematics, independent.** cos α = (R² + d² − L²)/(2Rd) with d = 46.37: −0.76254 → 139.69; frozen −0.84872 → 148.07; cad_baseline (d 45.77) → 119.64. Stop 0.13 mm further back gives 140.01: the report's 2.48 deg/mm holds.
- **Rule as written (B).** Limit of the new row is `lever.max_cad_angle_deg` 135, margin 135 − angle; 140 and 141.5 are separate named values with source and `assumed`; the frozen lever is FAIL; margin to 141.5 printed; exactly 135 is PASS and exactly 140 is WARN, as the decision words it ("up to and including").
- **Gaming (F).** No threshold, tolerance or check definition changed. One existing test line changed: the exact frozen FAIL set in `test_golden.py` gains `lever_rear_stop_angle` (stricter; decisions log CORE.md 05:11:39 and 05:59:12). The as-built sits 0.31 deg under the 140 bound, but the bound is Gabriel's recorded cap and the linkage was solved to it on 2026-11-29 (§1 line 24), not the other way round; the report says so with the 0.13 mm figure.
- **Tests fail when the feature is broken.** Six mutations in a scratch copy, each caught by `tests/test_targets.py`: cap never fails; 135–140 band gives PASS; target rows always PASS; row evaluated 2.72 mm ahead of the stop; strain target 1.2; fail limit 200. Unmutated copy: 18 passed. Log `C:\PX2work\run\AUD-W2.scratch\core02_mut.log`.
- **Provenance (H).** Targets, cap and bolt onset `assumed`; row values `simulated`; the 39 mm³ described as a CAD analysis of 2026-11-29, not re-measured. "Validated" and "measured" appear nowhere in the diff.
- **STR-05 and CAD-02 figures** equal fatigue.md on main (identical to the clone's copy) and the `lever_grip` key. Requests TRIG-1796101181 and VIS-1796101193 are on the board.
- Commit identity px2-winder noreply on all five commits. Nothing deleted, no file over 50 MB, no credentials.

## Note: STR-02 figures are one issue behind (not a finding)
The report quotes map.md at 2454577 and adds that the file had not changed. The third issue (adb53bb) was committed at 06:43:35; the builder's clone last fetched STR-02 at 05:55:15 and next at 06:50:02; the report was committed at 06:49:29. So the sentence "the map file is still this one" was not rechecked at submission and is now wrong.

| | Report (2454577) | map.md today (adb53bb) |
|---|---|---|
| Hand force per extra joule | about 4.0 N (0.249 J/N, 952 geometries) | about 3.7 N (0.273 J/N, 914) |
| Largest-energy own-side build | 24.80 J, 120.1 N at E 35, 137.3 N at E 40 | 24.78 J, 121.5 N at E 35, 138.8 N at E 40 |
| Today's build | 100.9 N | 100.9 N |

`git show origin/task/STR-02:docs/strings/map.md | grep -n "3\.7 N\|121\.5 / 138\.8"`; `git -C C:\PX2work\wt\CORE reflog show origin/task/STR-02 --date=iso | head -3`.

Why it does not change the verdict: the acceptance line asks for the figures with their commit and the words "not audited", and that is what the report gives; no code or row depends on them; the statement they support (every route to more energy goes past 100 N; the target is not changed here) is the same on both issues, slightly stronger on the new one; and STR-02 is still in rework, so a third quote would be stale again before it merged. Sending the task back for this would be the second rework of three for a number that belongs to another lane's unfinished file. For SUP: the morning report and STR-03 should take these figures from map.md once STR-02 has passed audit, not from `ops/reports/CORE-02.md`.

## Not checked, and why
- Convergence (D) was not rerun. The angle is closed-form; the hand force and strain come from STR's sims, whose files are unchanged by this branch and whose step-halving audit #1 ran (108.6823 / 108.6820 / 108.6826 N). I checked instead that the sim outputs are byte-identical to the base.
- The viewer in a browser, and `POST /api/run`. No screenshot. The suite's API tests pass; `web/panels/beam_y.js` is the only panel reading `design.limits` and it reads a scalar that did not change. How the three new rows and the four nested limit objects look on screen is VIS's request.
- Whether the 39 mm³ lever/handle cut and the pivot-bolt clearance are in today's CAD. Not a CAD task, I am on Winder, no SolidWorks. CAD-04 has it. The WARN band rests on the change log text and the supervisor's decision.
- Whether 140 should replace 135, and what "closed, no action" on the HandleStock master means for HandleLeft/Right. Gabriel's; already in the morning report per SUP.
- `python -m tools.drift` output on base against branch. Audit #1 found it identical; since then only line endings changed in `drift.py` and `tests/test_drift.py` passes on both the branch and the merged tree.
- The full suite on the tree merged with main: only the three test files named above.
- The hand-force model itself (carriage_statics, STR's).

## Out of scope (does not change the verdict)
- **140 deg is not a physical event and the as-built sits on it within machining tolerance.** +0.1 mm on the midarm length L gives 139.97 deg (0.28 deg per 0.1 mm, my arithmetic on the same triangle); 0.13 mm on the rear stop gives 140.0. With hole positions at ±0.04–0.05 mm on the Genmitsu a built lever will land either side of the cap, and the row will read FAIL or WARN on the same part. The physical obstacle is the pivot bolt at "about 141.5" (0.73 mm of rear-pin travel away, a document value). When CAD-04 has measured the bolt clearance and the handle cut, the FAIL bound deserves a tolerance band, or the linkage a real margin. For SUP / CAD-04.
- The row prints its value rounded to 0.01 deg and decides on the unrounded angle: 140.004 would show "140.0, margin to the cap −0.0" with FAIL. Display only.
- The comment added in `tests/test_golden.py` still explains the frozen FAIL by "past the 135 deg"; the row now fails it because it is past 140. True either way at 148.07.
- The sims slice the whole `limits` section into their input; a change of a target's value or note text therefore changes every such sim's input and reruns it, although no sim reads the targets. A cost for the "instant preview" knob work, not a correctness matter.
- From audit #1, still true: `asbuilt_2026_11_30` carries grip 227.46, the most favourable radius (108.68 N); the assumed grip gives 114.04 N. `limb_strain_target` is WARN by 0.0004 %. The STR-05 figure lives in the default target's `note`.
- Winder was slow throughout (47 python processes; full suite about 30 min); logged with the helper as an info event.
