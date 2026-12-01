# Audit TRIG-12 #1 — REWORK
Branch `task/TRIG-12`, commit 0786c79 (base 48d8fba), 2026-12-01, auditor AUD-W2 on WINDER.
Commit identity: all 3 commits px2-winder@users.noreply.github.com (author and committer).
Scratch: `C:\PX2work\run\AUD-W2.scratch` (`repro/` = `git archive HEAD`, `aud/` = my scripts and logs). Set `PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, `SC=C:\PX2work\run\AUD-W2.scratch`.

## What it has to do (A.1, my words)
The string (517 / 600 N, pulling forward) puts a torque on the nut about its bore; the nut leans on the sear, the sear on the trigger, and the finger holds the trigger. The pull is the finger force needed to start the release motion, with Coulomb friction at the nut-sear and sear-trigger contacts acting against the real sliding of that motion, plus the two return springs. Two twin evaluators disagreed. The task must say which one is physically right (one independent check by virtual work), get the string torque from the CAD nut geometry, report R8 at both loads and three frictions over a stated finger band on the real blade, with springs x0/x1/x2, and never make R8 easier to pass on an assumption the CAD does not show.

## Assumptions: mine vs the builder's
| Item | Mine (from primary sources) | Builder | Agree? |
|---|---|---|---|
| String torque arm | NutV2 groove: R 2.75 (y ±3.4) and R 2.25 (y ±1.5) arcs, all four concentric about B(-184.1053, 25.0831) (snapshot `latch_polygons.parts.NutV2-1`). A frictionless contact in a concave arc has its normal through the arc centre, so a horizontal string force acts at z 25.0831 wherever the string sits in the groove: arm 9.0831 about the bore z 16.0 (x offset 1.8814; a vertical load v changes the torque by only 1.88·v) | 9.0831 (CAD), used as the bound for R8, N_ns, N_st, Hertz | yes |
| Simulated v3 seat | Contact arm 6.329 with the string wedged on the hard-coded floor z 24.5 is a geometry artefact (baseline polygon about the z 16 bore, TRIG-14) | same, stated | yes |
| Friction sense | Against the slip of the solved release motion. The nut is driven closed (dn -0.0797 deg/deg); legacy has the nut-sear sense reversed | same | yes, reproduced (decomposition 18.37 vs legacy 18.36 N, etc.) |
| String friction | String follows the groove through its vertical compliance (about 4.5 N/mm); groove friction is about 0 | same | yes |
| Finger position | Front edge = concave R 26 arc about B(-190.9867, -23.4156). A finger pulling along -x on a concave edge settles where the tangent is vertical: B(-216.9867, -23.4156), r 29.44 from the pivot, arm 29.42 mm | band r 30.99–45.16 (table points 5–8), "centred on R8's 38" | **no**: F1 |
| R8 limits (D5, `docs/trigger_v2/00_constraints.md`) | 15–30 N at μ 0.15; ≥ 10 N at μ 0.05; ≤ 45 N at μ 0.30, at 517 and 600 N | "15–30 N for μ 0.05–0.30, never over 45" | **no**: F4 |
| Springs | Not in CAD (CAD-09). Preset constant torques, assumed | same; x0/x1/x2 tabulated | yes |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The finger band leaves out the place where the finger sits (A, E, F).** The band is the lower half of the blade, chosen to be "centred on R8's 38", which is a number taken from the rule text, not from the part. It begins 1.6 mm below the rearmost point of the concave R 26 front edge. A finger pulling rearward settles at that rearmost point (vertical tangent, arm 29.42 mm), and a pad about 15 mm wide covers roughly r 21–37 around it. So "worst position in the band" understates the pull, and one reported PASS depends on where the band was drawn. | Factor on F_38: band worst 1.231; seat 1.292; table point r 26.0 (arm 25.87) 1.469; r 21.0 (arm 19.78) 1.921. As-built 600 N μ 0.15 (reported **PASS 28.4**): **29.78** at the seat (0.7 % margin), **33.9 FAIL** at r 26, **44.3** at r 21. v3 517 N μ 0.15: 44.2 → 46.4 / 52.7. v3 600 N μ 0.05: 28.7 → 30.10. All CAD-arm model, simulated. The finger position is assumed. | `%PY% %SC%\aud\geom.py data\cad_snapshots\2026-12-01_asbuilt.json docs\trigger_v3\pull_model_cases.json` (from the clone root) |
| F2 | **After this audit, nothing stops R8 from reverting to a string torque the CAD does not show (safety item).** The code says the larger pull governs "until TRIG-12 has passed audit": `sim.py:1649` `governing` docstring, the scorecard note "the larger pull until audited" at `sim.py:2746`, and schema.py:23 calls `statics` "(settled)". But the builder's own section 4 shows that the `statics` (contact) arm on v3, 6.329 mm, is a 1 mm seat error, 30 % below the CAD's 9.083. If the rule lapses on a PASS of this audit, v3 R8 at 517 N μ 0.15 reads 26.15 N (PASS) instead of 35.89 N (FAIL). The task says a lower string torque is accepted only when shown from the CAD geometry. Only pull_model.md §1 adds "and while the simulated v3 nut seat is not the CAD's"; the code and the scorecard do not. | statics 15.53 / 26.15 / 44.56 against CAD arm 20.61 / 35.89 / 62.35 N (v3, 517 N, r 38, simulated) | `%PY% docs\trigger_v3\pull_model_study.py trigger_v3_candidate 517` (in `%SC%\repro`), first table |
| F3 | **R9 is not restated (acceptance line 9, which asks to "restate N_ns, N_st, R8, R9 and the Hertz figures").** The report gives one scale factor (1.0686 linear, 1.034 Hertz) and says "R9 a–d not recomputed". It does not list the current R9a–d values, their limits, or which ones the factor moves. The factor is exact only for quantities linear in N_ns/N_st; N_st also carries the sear-spring term (274/256 = 1.070 at μ 0.05). | Examples a reader needs: R9b tip bearing (TRIG-03.1) 227 → 243 MPa at 517 N and 264 → 282 at 600 N against 250; R9a spine 4013 → about 4150 against 3000; R9c nut bond 13.8 → 14.7 against 10 | `grep -n R9 docs/trigger_v2/05_review.md ops/audits/TRIG-03.1.md`; factor from pull_model.md §4 |
| F4 | **R8 is quoted wrongly (B).** D5 sets ≥ 10 N at μ 0.05 and 15–30 N at μ 0.15 only. The report judges 15–30 at every μ and fails as-built μ 0.05 "below 15". The verdict column is unchanged (3.3 N is also below 10), but TRIG-04 will design to the wrong window. The lower bound must also be judged at the band position that gives the **smaller** pull (the blade tip, arm 44.98 along x), which is not given. | v3 517 N μ 0.05 smallest in band: 20.61 × 38 / 44.98 = 17.4 N (passes ≥ 10) | `sed -n 15p docs/trigger_v2/00_constraints.md` |

What the rework needs:
- F1: state the band from the part, centred on the edge's rearmost point and at least a finger-pad wide (or the whole front edge, with the reason for any cut), then rejudge every R8 cell.
- F2: tie the "largest model" rule to TRIG-14 in the code and the scorecard text: contact arm equal to the CAD arm within a stated tolerance, and the floor not touched. Preferably also add a test that `governing` returns a model with string torque ≥ the CAD arm while the contact arm is below it.
- F3: give an R9 table, current value × factor against the limit.
- F4: fix the R8 text and add the lower-bound position.

## Checked and fine
- **Reproduction (C).** `pull_model_cases.py` rerun in a scratch copy (4 workers): JSON **identical** to the committed one (18 runs, every model, band, springs). `pull_model_study.py trigger_v3_candidate 517`: `pull_model_tables.json` **identical**; the printed tables match pull_model.md §2–3. `pull_model_levers.py`: matches §7.
- **Convergence (D).** v3 and as-built, 517 N, μ 0.15 / 0.30, with the travel step and the trigger step halved twice together (0.05/0.125° → 0.0125/0.03125°). v3 break and all four peaks are identical to 0.001 N; CAD-arm N_ns 728.117 / 695.116 is stable. As-built: break 7.9819 → 7.9817°; contact peak 18.679 → 18.683; CAD-arm peak 19.968 unchanged. (`%PY% %SC%\aud\conv.py %SC%\repro`, log `aud\conv.log`)
- **Term-by-term explanation.** At μ 0, legacy = statics_flat = 13.09 N. With the nut-sear sense reversed, the statics give the legacy pull to 0.1 %. Legacy implies negative friction work, so it is wrong, not merely different.
- **Work balance (third derivation).** The string work is read from the string travel (`sx`), not from a torque. The residual of the contact model is ≤ 0.01 %. The flat 8.5 arm shows +15.7 to +17.8 %, so the test can fail. `test_trig12.py`: 8 passed. The energy test uses the default string mode, so reverting the default to `flat` fails it.
- **CAD arm (A).** Derived independently from the snapshot (geom.py): all four groove arcs are concentric; arm 9.0831; my line-of-action argument gives the same value without the "string at the deepest point" assumption.
- **Hold/break on the contact arm.** The break moves +0.05 to +0.07° against TRIG-01. A later break widens the R4/R6 50 % windows and the R3 travel, which is the stricter direction. It does not ease any check.
- **Gaming (F).** No existing test, threshold or limit is changed (diff: only `sim.py`, `schema.py`, a new test file and the docs). The `latch_trigger_pull` row limits are untouched, and the row now reads 35.9 N (max model). Hertz and N_ns/N_st in the scorecard read the governing model (`sim.py:2576–2585`).
- **Springs (x0/x1/x2) at both loads, and 600 N from true runs.** Present and reproduced.
- **Provenance (H).** Labels are consistent; nothing is called validated.

## Out of scope (do not change the verdict)
- `statics_cad_seat` is the sim's v3 kinematics with the CAD string arm. It bounds the string torque, not the pull: with the CAD NutV2 outline (TRIG-14) the nut-sear contact also moves, so the nut stage ratio changes. The "largest of four" is not a proven upper bound on the true pull. TRIG-14 must rerun R8.
- As-built at μ 0.30: break 10.5017° at both 517 and 600 N, identical to the bit. It looks like a geometric limit rather than a force break. TRIG-01 domain.
- The scorecard row `latch_trigger_pull` judges 5–45 N, not D5 (the builder declared this; not edited).

## Not checked, and why
- Full test suite: **run, exit 0** (`python -m pytest -q` in my clone at 0786c79, log `%SC%udullsuite.log`); listed here only because the builder did not rerun it after the last commit.
- The nut's latched angle in the sim against the CAD saved pose (the CAD arm changes by 0.033 mm/deg): the sim uses the baseline nut polygon, so the angles are not comparable until TRIG-14.
- The 24-case TRIG-01 convergence study, and R3/R4/R7 with the moved break: not rerun. My 12-run halving check covers the pull and the break only.
- The 3D/y direction of the string at the nut (tilt, the y ±1.5 slot) beyond the concentricity of the arcs.
- SolidWorks: not opened (TRIG lane, read from the snapshot only).
