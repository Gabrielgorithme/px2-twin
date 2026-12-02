# Audit BAL-05 #4 — PASS

Branch `task/BAL-05`, commit `a4eb67e2a3a9821e3c64b0c4012277f24ac8ea72` (base `f116aa63d3ab`). This is a re-audit after the SUP 04:05 un-park ("narrow fix only, F1").
- BAL-05's own rework commits: `da4b18e`, `c35b4d6`, `a3e5443`, `f4463e7`, `a4eb67e`.
- `git diff 5ff85a54 HEAD` touches 9 files: `rail.py`, `rail_study.py`, `test_rail.py`, `bolt_rail.md`, the study output, the report, and the archives.
- The rest of `git diff 4b5d4acb HEAD` comes from the `origin/main` merge `5ff85a54`.

2026-12-02, auditor AUD-M on MSI.

**Paths used below**
- `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.
- `repro4\` = `C:\PX2work\run\AUD-M.scratch\repro4`, a `git archive` of a4eb67e.
- My scripts and logs are in `C:\PX2work\run\AUD-M.scratch\aud05r4\`.

**Scope (protocol, round 2+):** I checked that audit #3's F1 is fixed and that the rework introduced no regression. Sections the rework did not touch were not re-audited.

## What it has to do (A.1, my words)

Unchanged from audits #1–#3.

The bolt lies in the BoltGuide trough. At release the string pushes the tang about 145 mm. With the walls as drawn, the wall tops lift the string up to 1.4 mm above its plane.

For both cases, walls as drawn and walls cut below the string, the study must give:
- the friction cost;
- the moment sign;
- whether the bolt stays on the trough without the BoltSpring;
- the spring-to-string window;
- flex and stability for the candidate bolts;
- the walls-cut proposal, with numbers.

Audit #3 found that BAL-03's power string is slack (Tp = 0) for about 7–9 mm after the snap. The taut-string law gives no z for the cord there. The model must state what it assumes, show both bounds, and not present one bound as the result.

## Assumptions: mine vs the builder's

| Item | Mine | Builder (rework 3) | Agree? |
|---|---|---|---|
| Slack criterion | Tp ≈ 0 in BAL-03 | tension per half ≤ `slack_T_N` = 1 N (`assumed`). BAL-03 gives exactly 0 | yes. Results do not depend on the threshold (see below) |
| Force on the tang while slack | f = 0 (no stiffness) | f = 0; the residual F (0.2–1 N) still acts at z_n | yes |
| Cord z while slack | (a) frozen at the last contact, (b) at rest z | `hold` = (a), `rest` = (b), both run everywhere; `none` reproduces submission 3 | yes |
| Second-pass tension | from the same BAL-03 run as F | same (`C.coupling(*tension_of(r1), case)`) | yes, and it removes submission 3's B400 μ 0.3 anomaly |
| Everything else | as audits #1–#3 | unchanged | yes |

## Findings

None that block.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none | — | — |

## Earlier findings

| Audit | # | Status | Evidence |
|---|---|---|---|
| BAL-05.3 | F1 (slack string frozen implicitly) | **Fixed**, details below the table | see below |
| BAL-05.3 | "add a test" | **Done**, details below the table | see below |
| BAL-05.3 | rewrite the claims | **Done**, details below the table | see below |
| BAL-05.1, .2 | F1–F4, F1 | Still closed | §4–§6 of the output are identical to audit 3's except the run-time line |

**F1: the slack phase is now explicit.**
- `pitch_run(slack="hold"|"rest"|"none", slack_T_N)`: in a slack window f = 0. `hold` freezes η, even when F = 0. `rest` resets η to the rest z every step. `PitchResult.slack_runs` and `retension_dz_mm` are recorded.
- **Bound rest reproduces my audit-3 `slack0` variant.** Walls drawn, μ_nock 0.2:
  - rear lift B154 / B250 / B400: 0.148 / 0.271 / 0.401 mm (mine: 0.15 / 0.27 / 0.40);
  - tang 47 / 70 / 92 MPa;
  - walls cut, front lift: 0.144 / 0.130 / 0.174 (mine: 0.142 / 0.129 / 0.173).
- **The §3a `sub3` rows equal audit 3's `compliant` rows digit for digit.** B154 2.473 / 4.780 / +0.378, 165 MPa; B250 3.453 / 6.933; B400 3.176 / 6.107.
- **`hold` equals `sub3`** except where F was exactly 0. That was the B400 anomaly; §3 B400 μ 0.3 hold is now 8.37 mm.

**Test: done.**
- `test_slack_window_is_explicit_and_both_bounds_are_stated` covers a T = 0 window with residual F 0.25 N and with F = 0, while the rest z rises 1 mm inside the window.
- It asserts rest: dz 0, fz < 0.5 N; hold: dz +1, fz about 10 N.
- **Mutation check.** Two mutations, run in `C:\PX2work\run\AUD-M.scratch\mut4`:
  - `is_slack` set to always False: the new test **fails**.
  - The `rest` reset of η removed: the new test **fails**.
- The other 10 tests still pass. The 1 error in `mut4` is only because that copy has no `data/` folder.

**Claims rewritten: done.**
- The walls-drawn answer is now stated as the hold → rest range in:
  - doc §0.1–§0.4, §0.7, §0.9, §3–§6;
  - report Findings 1–6, 8, 10;
  - the acceptance table.
- The audit-3 claims are withdrawn explicitly (report Finding 6).
- SUP-1796184521 amends SUP-1796177030, and its text matches the doc.
- The walls-cut proposal quotes the range: nose 0.13–0.31 mm, margin 0.06–0.24 mm to the 0.37 mm slope-following depth.

## Checked and fine

- **C. Reproduction.** In `repro4\`, `PYTHONPATH=. PY -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 ../aud05r4/study4.txt` took 1291 s. Its output equals the committed `docs/ballistics/bolt_rail_frozen_2026_11_29.txt` except the run-time line (668).
- **Slack threshold sensitivity**, which the builder did not show. `slack_T_N` 0.01 / 1 / 10 N × hold / rest × drawn / cut × 3 bolts, μ 0.2, no spring (36 runs):
  - every lift moves by ≤ 0.005 mm;
  - θ exit by ≤ 0.006°;
  - tang by ≤ 4 MPa (B154 rest 46 / 47 / 51).
  - So the 1 N choice is not a tuned definition.
  - Command: `cd repro4 && PYTHONPATH=".;../aud05r4" PY -u ../aud05r4/slackT.py` → `aud05r4\slackT.txt`.
- **D. Convergence (study §3b), both bounds, walls drawn.**
  - dt 1 / 0.5 / 0.25 µs: lifts within 0.002 mm, θ within 0.005°.
  - Contact k ×½ / ×2: hold within 0.04 mm and 0.1°; rest within 0.002 mm.
  - Walls cut: unchanged to 1e-4 mm.
  - Results hold in value, and they move in both directions.
- **Are hold and rest the right brackets?**
  - The cord cannot sit below its latch z at re-tension: sag over 1.4 ms is about 10 µm. So hold is the low extreme.
  - A cord above its rest z would pull the tang down, nose-down, which presses the tail onto the floor.
  - So the throw lies between the two bounds. Stating the walls-drawn case as "undetermined, between these two" is honest.
- **§3e.** Slack windows: B154 1.08–8.27 mm, B250 1.34–9.29, B400 1.63–10.17. Rest-z rise +0.90 / +0.81 / +0.71 mm. Re-tension 76–140 µs. These agree with my audit-3 trace (divergence at 8.56 mm for B154 μ 0.2, rise +0.94 mm).
- **Walls-cut proposal.** It stays down under both bounds: rear ≤ 0.017 mm, nose ≤ 0.31 mm, tang ≤ 92 MPa static. B250 is still the pick.
- **F. Gaming.** In BAL-05's rework diff, no test, threshold or check definition was edited. One test was added and none removed. `slack_T_N` is a new, stated parameter that has no effect on the results.
- **H. Provenance.** Everything is `simulated` on `assumed` inputs. ρ_lin 4.8 g/m and `slack_T_N` are labelled `assumed`. Nothing is called measured or validated.
- **Tests.** In the clone, `PY -m pytest -q -p no:cacheprovider px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py`: 154 passed, 0 failed.
- **Commit identity.** `git log 4b5d4acb..HEAD --format='%ae %ce'` shows only `px2-winder@users.noreply.github.com` and `px2-msi@users.noreply.github.com`. There is no personal address in the diff.

## Not checked, and why

- **Which slack bound is physical.** Neither the builder nor I model the slack cord with mass. The doc says so, and asks for a video or a string model.
- **Intermediate cord positions.** I did not find how far the cord must follow its rest z for the walls-drawn bolt to stay down. The bounds were what was asked for.
- **The rest bound across the EA band, and the walls-drawn case at EA ≠ 300 kN.** Not run, by the builder or by me. The walls-cut hold case was run across the band in audit #2.
- **The §2 landing-friction totals under hold.** Labelled not converged by the builder. I did not chase them, because they belong to the bound that is no longer stated as the result.
- **Untouched sections** (§1, §4, §4b, §5, §6, the ramp, the spring window). Not re-audited, per the round-2+ rule. Their output is byte-identical.
- **Full suite.** Not run, per the auditor protocol. The builder reports the known CORE-37 failure (`test_cad_inputs_cover_the_cad_files_sims_name`).
- **SolidWorks, renders.** Not opened: this is a BAL lane task on exports, and a 2D pitch model checked numerically.

## Out of scope (does not change the verdict)

- **O1, wording.** In the report's "For the next lane", the CAD / Gabriel line says "If the walls stay, the bolt needs a hold-down over the stroke" with no condition. The doc (§0.4) and Finding 4 correctly say "only if the hold bound is real". The BAL lane should add the condition next time it touches the report. The doc is the source of record, so no wrong part follows from it.
- **O2.** `slack_runs` and `retension_dz_mm` record a zero-length window at travel 0.00. This is BAL-03's Tp = 0 sample at the latch, which the builder noted in report Finding 12. It has no effect on the results.
- **O3, for SUP (carried).** Merge BAL-05 only with or after BAL-08's resolution and CORE-37's `bolt` entry in `CAD_INPUTS`.
- **O4.** For Gabriel, the walls-drawn behaviour is honestly open: tail 0.09–0.40 mm (rest) or thrown 2.2–8.9 mm (hold). That uncertainty is itself a reason for the walls-cut proposal, as the doc says.
