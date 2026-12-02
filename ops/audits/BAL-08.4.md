# Audit BAL-08 #4 — PASS

Branch `task/BAL-08`, commit `9d9614492930cb5732c91ac17915921afeb86c7e` (base `a8d060188d08`; rework diff `122f959..HEAD`, after the merge of main), 2026-12-02, auditor AUD-M on MSI.
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from `C:\PX2work\wt\AUD-M` with `PYTHONPATH=.`. My scripts and logs are in `C:\PX2work\run\AUD-M.scratch\bal08r4\`.

This is a Round 4 re-audit after Gabriel's one authorised unpark (SUP-1796167662). Its scope is audit #3's F6, O7 and a regression check on the rework diff. F6 is fixed in the direction the unpark gave, and it reproduces byte for byte. The rework adds two corner cases the old 600 N design case hid. Both are reported honestly in the doc, report and BAL-05 hand-off:
- B154 reaches 0.95 × constant-load Euler (1.80 × for the falling load);
- the B400 steel tang reaches 1.14 × at Kt 2.

Neither is a defect in the deliverable. Gabriel picks the mass, and the doc recommends B250, which keeps margin at every point of the band.

## What it has to do (A.1, my words)

Audit #3's statement stands. The bolt has to fit the 3 mm NutV2 groove, keep the string on its tang latch to brace, carry the nock force in the tang and shaft, say what holds it down, and be makeable with Gabriel's tools. The three masses go on one labelled table. For this round in particular: the force on the bolt scales with string EA (`assumed`, 300 kN, band 150–600 kN) and ζ (`assumed`, 0.05, band 0–0.2). So every force, moment, hold-down and margin must be stated at the band, not only at nominal, and "the bolt never sees 600 N" must go.

## Assumptions: mine vs the builder's

Nothing upstream changed. `git diff --ignore-cr-at-eol 122f959 HEAD` touches no geometry, no preset, no launch code and no check:
- `design.py`, `sim.py` and `schema.py` show up as rewritten only because of a CRLF→LF change;
- `study.py` changes only a label;
- `bolts_v1.json` changes only its `shaft.source` text.

| Item | Mine | Builder | Agree? |
|---|---|---|---|
| String EA band for bolt forces | 150 / 300 / 600 kN (BAL-02 §1 item 4) | same, stated on every figure | yes |
| ζ band | 0.05 nominal, 0–0.2 | swept at 0.02 / 0.05 / 0.2 | yes |
| Design load | covers the in-band peak, not 600 N | 600 N is a reference column; the envelope is the band's largest force per mass: 713 / 766 / 819 N | yes |
| BAL-03 status | merged 63c71c9, audit BAL-03.3 pass | relabelled everywhere | yes |

## Earlier findings

| # | Fixed? | Evidence |
|---|---|---|
| BAL-08.3 F6 | **Yes** | **Sweep reproduces.** `PY docs/ballistics/bolt_bal03_ea_sweep.py docs/ballistics/bolt_string_offset_frozen_2026_11_29.csv`: identical to the committed `.txt` except the runtime line (`sweep_rerun.txt`).<br>**Matches audit #3 at 600 kN, ζ 0.05:**<br>• forces 434 / 580 / 754 N;<br>• Ø5 moments 247 / 330 / 430 N·mm;<br>• hold-downs 2.5 / 3.3 / 4.7 N.<br>**"Never sees 600 N" is withdrawn.** §5 l. 236 and 248 now say: under 600 N at 300 kN (571 N max over ζ); 754 N at 600 kN, ζ 0.05; 819 N at the band's worst point.<br>**EA is stated beside every figure** in §3, §5, report l. 50–57 and the BAL-05 section (l. 135–140).<br>**Margins are restated against the band's largest force.** I checked the arithmetic:<br>• Euler 681/713 = 0.955, 1019/766 = 1.33, 2258/819 = 2.76;<br>• falling load 1284/713 = 1.80;<br>• tang at Kt 2: 503/264 = 1.91, 880/284 = 3.10, 350/308 = 1.14;<br>• tang buckling 2.8/0.713 = 3.9.<br>**Ø5 is kept.** It is smallest on all 27 rows. The new test checks this. |
| BAL-08.3 O7 | Yes | The doc, study header and output, both `bolt_bal03_*` docstrings, `bolts_v1.json` and the report now say "merged, audit BAL-03.3 pass". BAL-03 sits on the §0 / report table as the second model, with speeds at EA 150 / 300 / 600 kN. |
| BAL-08.3 "not checked: ζ" | Addressed | ζ is swept. At ζ 0.2 the snap peak moves to 0.00 mm of travel (dashpot step). The doc says so and does not filter it. |
| Earlier F1–F5 | Unchanged since audit #3 | No geometry or code change outside labels. |

## Findings

None that meet the rework bar.

## Checked and fine

- **D. Convergence at ζ 0.2.** The builder showed convergence only at ζ 0.02 / 0.05, and the band's worst points for B154 and B250 are at ζ 0.2. My run, `PY ..\bal08r4\zeta02_conv.py` (log `zeta02_conv.log`), at dt 0.5 / 0.25 / 0.125 / 0.0625 µs:
  - EA 600 kN: B154 713.1 / 715.5 / 716.7 / 717.3 N; B250 765.8 → 767.7; B400 805.3 → 805.9.
  - EA 300 kN: B154 478.2 → 481.5.
  - The values converge from below by at most 0.6 %. That is within rounding of the doc's figures, and moves the B154 Euler ratio from 0.955 to 0.949.
- **Duration of the ζ 0.2 peak.** Time with F > 0.8 × peak, at EA 600 kN: B154 20.5 µs, B250 42 µs, B400 88 µs. The doc says this duration "was not extracted". It is given here for BAL-05.
- **C. Study reproduction.** `PY -m px2_twin.sims.bolt.study frozen_2026_11_29`: stdout is identical to `docs/ballistics/bolt_study_frozen_2026_11_29.txt`. My output-file argument was wrong and the run ended with a traceback after printing, so I compared stdout only.
- **Tests.** `PY -m pytest -p no:cacheprovider px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py`: **142 passed**, exit 0, 71 s (`tests.log`).
  - The new test `test_ea_sweep_file_and_the_diameter_pick` recomputes the 600 kN B400 row against BAL-03 and checks Ø5 < Ø6 < Ø7 on all 27 rows.
  - The line-ending test passes after the CRLF→LF commit.
- **F. Gaming.** No existing test, threshold, check or tolerance was edited (`git diff --ignore-cr-at-eol 122f959 HEAD -- px2_twin`): one test was added, the rest are labels. No nominal is tuned to a limit. 600 N is kept as a column, not relaxed.
- **H. Provenance.** Forces are "simulated on assumed inputs (EA, ζ, masses, E 35 GPa)". Euler and tang figures are hand formulas, marked `assumed`. Nothing is called "measured" or "validated".
- **Commit identity.** Both rework commits are `px2-winder@users.noreply.github.com`. No personal data.
- **Mergeability.** `git merge-tree --write-tree origin/main HEAD` is clean.

## Not checked, and why

- **Full suite.** Not run, per protocol. It runs in `merge-audited`. The report says `test_cad_inputs_cover_the_cad_files_sims_name` fails on this branch until CORE-37 adds `bolt` to `CAD_INPUTS`. CORE-37 is `audited`, not yet merged, and SUP has it gating this merge. The test was not edited here.
- **Draw-step convergence over the band.** Only dt was halved. Audit #3 showed draw-step convergence at 300 kN, and the family solve does not depend on EA.
- **Walls-cut guide phase over EA.** The doc says it was not swept. The snap governs there, and that envelope is given at 600 kN.
- **Part sanity (E), bolt geometry, BAL-03's contact model.** Unchanged since audits #1–#3, which covered them.
- **Whether the viscous dashpot step at ζ 0.2 is physical.** This is a material question (viscous or hysteretic damping in the cord). The doc flags it as unknown and reports both ends.
- **SolidWorks.** Not opened. This is not a CAD lane, and the bolt is not in the CAD.
- **Images.** None rendered. This round changed loads and text, not geometry.

## Out of scope (do not change the verdict)

- **O10. B154 at the band's corner (600 kN, ζ 0.2).** It is 0.95 × constant-load Euler. The relevant falling-load bound is 1.80 ×, and the peak above 0.8 × lasts about 20 µs. If Gabriel picks B154, BAL-05's bolt-flex check must close this. The carbon-tube fallback (993 N) is already named.
- **O11. B400 steel tang, 1.14 × at Kt 2 at the band's worst point.** A larger root radius or heat-treated steel would widen it. The doc says this and leaves it undecided, which is right until a mass is picked.
- **O12. Acceptance line 4, "full suite green".** It depends on CORE-37 merging first. That ordering is SUP's to enforce.
