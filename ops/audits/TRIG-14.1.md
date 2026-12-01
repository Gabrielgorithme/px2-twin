# Audit TRIG-14 #1 — REWORK

Branch `task/TRIG-14`, commit 40cf2e9f4f18e40e821164f2b6b8b5e966f76689 (base db67cf9bf740), 2026-12-01, auditor AUD-W2 on WINDER.
Every latch number below is `simulated` (2D latch twin); geometry numbers are CAD or derived from CAD.

## What it has to do (A.1, my words)

The nut is a claw that holds the string at full draw. It turns on an M3 screw through a Ø3 bore. That bore, the screw and five plate holes are coaxial at B(−185.9867, 16.0) (CAD-02 `nut_pivot`, merged; CAD-12 `pivot_pins.nut`). The string load (517 N, 600 N overload) at the nut groove makes a torque about that bore. The sear reacts it on the nut lobe about 5.46 mm from the bore. The sear (pivot B(−195.0898, 14.3135), 10.5 wide) passes that moment to the trigger at its tail (pivot B(−215.8867, 6.0), stepped stack ±3.75 / ±5.25). The finger releases it. The twin used to turn a different nut (STEP-study polygon) about z 17.0.

The task: run the latch with the polygon and the pivot replaced together, at both pivots. Run it for the as-built CAD parts and for v3, compare three CAD routes, and locate the latched nut-sear contact against corners (the trigger-v1 pattern).

## Assumptions: mine vs the builder's

| Item | From primary sources | Builder | Agree |
|---|---|---|---|
| Nut pivot | B(−185.9867, 16.0), CAD-02 merged, CAD-12 | same | yes |
| Sear / trigger pivots | (−195.0898, 14.3135) / (−215.8867, 6.0) | same (as-built spec regenerates bit-identical) | yes |
| Nut-sear common width | nut ±3.4, slot only in head z ≥ 22.5, sear ±5.25 → 6.8 | 6.80 | yes |
| Sear-trigger contact | CAD-12 `sear_trigger_contact`: trigger Fillet1 R0.25 (c −206.6867, 7.9905) in sear concave R1.25 (c −205.8134, 7.5973), on y 0 and y 5.25 faces | same surfaces | yes |
| Trigger halves | TriggerRight differs from mirrored TriggerLeft only at the blade counterbores (z −12.1, −34.1); 0.0000 mm² difference within 3 mm of the catch (my check) | TriggerLeft run | yes |
| Hold direction as built | My hand check: lever r = (8.974, 2.096), force on trigger (0.912, −0.410): τ_y = +5.59 mm·N/N, same sign as a rearward finger pull at the blade → self-opening | +36.6°, arm 5.59 | yes |
| Material | CAD assigns 6061-T6 to NutV2, Sear, both trigger halves | reported against 6061 and 7075 | yes |
| Committed v3 pivot | `trigger_v3_candidate` preset and spec: nut pivot (−185.99, 16.0); generator places `nut_poly_rel` there | "forbidden mix", stated | yes |
| Springs, nut stops | none in CAD (CAD-12) | assumed from presets, labelled | yes |
| String arm | CAD groove 9.083 about z 16 | twin seat 8.949 / 8.971, difference stated (+0.4 N on pull) | stated |

No unexplained difference.

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **D: the closing-push angle is not converged in value. A status the doc states as fact flips with step.** The doc (§8) says "route (c) fails the dry closing push at nominal as well". With the step refined further it passes again, so that claim is not established. The push counts ("closing push 12 of 48", the worse-of-pivots tally, the §6 route table, the first-lines summary) are values at one unconverged step. Non-monotone in both directions (B4 pattern). The builder disclosed a ±2–5° uncertainty but still counts the status and uses it in the route pick. The report says this "needs its own TRIG task", but no request was filed (none in `ops/requests` or `ops/requests/done` mentions the push or `relax()` convergence). The ranking b ≫ c survives: b ≥ 33.7° at every level, c instances 14.1–16.0° at every level. So the fix is in the reporting and the request, not the pick. | v3c17 nominal μ 0.30, 517 N, limit 16.70°: step /1 16.734 PASS, /2 16.675 FAIL, /4 16.659 FAIL, **/8 16.655 FAIL, /16 16.765 PASS** (/8 and /16 are my runs). asbuilt17 nominal μ 0.05: 13.87 / **8.75** / 13.88. asbuilt17 μ 0.30: 14.03 / 16.55 / 16.53 / 16.53 / 16.53. v3c17 mc777_163: 14.22 / 15.26 / 14.08. v3b16 nominal: 35.79 at every level. | From the repo root, with `audit_out/review_runs/*.jsonl` present: `python -c "import sys;sys.path.insert(0,'docs/trigger_v3');import nut_pivot_cases as C;[print(k,C.run_job(('v3c17','nominal',None,0.30,517.0,k,None))['min_push_deg']) for k in (1.0,8.0,16.0)]"` |
| 2 | **The CORE request for the route (b) preset no longer works.** CORE-1796148262 (filed 19:04, before commit 2c1430a; now in `requests/done`) tells CORE to call `trigger_v3.generate(parameters of trigger_v3_candidate + nut_base 'cad_nutv2', nut_pivot_B …)`. Since 2c1430a the generator refuses `cad_nutv2` without `nut_base_outline_B`; the branch's own test `test_unknown_nut_base_is_refused` asserts that ValueError. The doc §6 has the right recipe; the request CORE acts on does not. It needs a corrected request (outline from `nut_pivot_cases.nutv2_outline_B()`, or the points themselves committed as a data file CORE can cite). | ValueError "nut_base 'cad_nutv2' needs nut_base_outline_B" | `python -c "import json;from px2_twin.sims.latch_contact import trigger_v3 as G;p=json.load(open('data/cad_snapshots/trigger_v3_candidate.json'))['parameters'];G.generate({**p,'nut_base':'cad_nutv2','nut_pivot_B':[-185.9867,16.0]})"` |
| 3 | **`trigger_v3.py` converted from LF to CRLF.** The repo stores bytes verbatim (`* -text`). The real change is 28 lines, but the diff shows 1136 changed. Review is harder, and any other branch editing the generator (TRIG-10 / CAD-05 are told to build on it) will conflict on every line. Restore LF and keep the 28 lines. | `--stat` 669+/557− vs 25+/3− ignoring EOL; `git ls-files --eol` → `i/crlf` (base `i/lf`) | `git diff --stat db67cf9bf740 HEAD -- px2_twin/sims/latch_contact/trigger_v3.py` then the same with `--ignore-cr-at-eol` |

The builder submitted without running the full suite on the final commit, which CLAUDE.md requires. I ran it: it passes (see "Checked and fine"), so that is not a finding.

## Checked and fine

- **Pytest on 40cf2e9.** Full suite `python -m pytest -q`: 515 passed, 0 failed, exit 0. It took over 1 h under Winder load; an `event info` was logged.

- **F, gaming.** `git diff --ignore-cr-at-eol db67cf9bf740 HEAD -- px2_twin`: only the `nut_base` option (default `"sim"`) and a new test file. No test, check, threshold, tolerance band, preset or frozen file is touched, and nothing under `data/`. The default path is bit-identical (test, and my rerun matches).
- **C, reproduction.** 34 runs rerun from the branch tools (`nut_pivot_cases.run_job`): v3a16 / v3b16 / v3c17 / asbuilt16 / asbuilt17 nominal × μ 0.05/0.15/0.30 × 517/600 N, plus v3b16 and v3c17 at mc777_102 and mc777_55, μ 0.15, 600 N. Every field equals the builder's `runs.jsonl` exactly, with a max abs difference of 0 in break, R3, R4, pull, hold, N_ns, N_st, push, string arm, interference and R1. Every check status is identical. Key numbers reproduced: as-built hold +36.58°, break 0, pull 0 N at both pivots. v3b16 600 N μ 0.15 pull 31.05 (mc777_102) / 31.18 (mc777_55) N, R4 0.301 / 0.295. v3c17 R4 0.297 / 0.292, pull 27.11 / 27.36. Nominal string arm 8.500 / 8.971 / 7.970.
- **As-built spec.** `nut_pivot_cases.asbuilt_spec(CAD_BORE_16)` regenerates `nut_pivot_asbuilt_spec.json` bit-for-bit (nut 153, sear 120, trigger 317 points; pivots equal).
- **As-built headline (A, G).** Checked by hand from CAD-12 `sear_trigger_contact`, not the twin: same surfaces, arm 5.59 mm, opening sense. The nut-sear contact on the sear Chamfer1 vertex matches CAD-12 `nut_sear_least_distance` (vertex B(−190.2231, 16.9307)). Figures open and agree with the text.
- **Worst 20.** The 7 instances × 3 μ cover the reviewer's 20 (case, μ) of `r14.jsonl` (20 rows, 7 cases). This is the same convention TRIG-01 used.
- **Deviations** apply the same way on all routes (sear and trigger pivot shifts, nut pivot shift moving the whole nut). The play runs move outline and bore together.
- **Sear tail with blind hole (lines 9/10/11-5).** Method read. I checked that every cut is one connected chord per y: mouth cut 1.234 mm at y 0 and 3.843 at y 3; the floor cut is split by the hole at y 0.5, as it should be. 92.3 MPa at the mouth (600 N, μ 0.30) against 138 MPa (6061, SF 2). The 0.201 mm mouth wall is listed for TRIG-09.
- **Route (c) CAD cost** (`nut_pivot_bore_walls.json`): nut wall 2.50 → 2.39, MidPlateV2 2.82 → 2.74, MidPlate2 1.00 → 0.06. These are consistent with CAD-12 `pivot_pins` (Cut-Extrude2 R 2.5 centred on the bore).
- **Line 8.** Common widths per pair are given before the runs. The Hertz numbers use the common width; the edge treatments are evaluated with and without.
- **H.** Labels are honest: `simulated`, `assumed` for springs, E, Sy and nut limits. "Validated" is not used.
- **Out-of-lane follow-ups filed:** CAD-1796148268 (MidPlate2 1.0 mm wall, 6061 assignment).

## Not checked, and why

- **The full 48-run sets per route and the play / chord / band / lattice sets.** I reran 34 of 456; all matched exactly, so I took the rest from the builder's log. Reason: CPU time on Winder (4-process limit).
- **R9a / R9b / R9c on route (b) with its +5.5 % string force.** Not in this task's acceptance. My estimate: R9a scales with √F, about +2.7 %. Not computed.
- **The CAD closer bushing.** The legacy closer is used, as stated; the CAD read is unresolved (CAD-12).
- **The 3rd dimension of the as-built nut-sear vertex contact** (chamfer along y). The sear Chamfer1 runs the full width per CAD-02; not checked further.
- **Push convergence on instances at /8 and /16.** Only nominal. Finding 1 does not depend on it.
- **SolidWorks.** Not opened (not a CAD task); CAD values taken from the snapshots.
- **CAD-03 / CAD-12 values.** Read from unmerged branches, as the builder said. Not re-verified against SolidWorks.

## Out of scope (does not change the verdict)

- **As built, the latch does not hold** (self-opening, +36.6°), and its nut-sear contact sits on a sear vertex. This is the strongest finding of the task and is well supported. Whoever writes the handoff should put it first.
- **Route (b), the recommended one, fails R8 at 600 N, μ 0.15** (31.05–32.38 N > 30). This is the B5 case: a "passes only if" on the trigger. When the supervisor picks a route, this is Gabriel's decision or TRIG-04's budget, not a waiver.
- **Reviewer runs are git-ignored.** `audit_out/review_runs/*.jsonl` is not in the repo, so neither this task nor TRIG-01 can be reproduced from a clean clone. I copied them from `wt/TRIG` (identical md5 to `wt/AUD-W`). Worth a CORE request to commit those three small files.
