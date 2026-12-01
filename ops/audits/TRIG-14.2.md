# Audit TRIG-14 #2 — PASS

Branch `task/TRIG-14`, commit 475a8a5e469f6b5a86158879b6e8670a50b3b310 (base d12be6452225; rework since audit #1 = 40cf2e9f..475a8a5e), 2026-12-01, auditor AUD-W on WINDER.
Scratch: `C:\PX2work\run\AUD-W.scratch\TRIG14r2\` (`r600.py` / `r600.log`, `pytest_latch.txt`, a copy of the builder's `runs.jsonl`).
Every latch number is `simulated` (2D latch twin). Geometry is CAD or derived from CAD. Springs, E, Sy and friction are `assumed`. Nothing is measured or validated.

## What it has to do (A.1, my words)

The nut is the claw that holds the string at full draw. It turns on the M3 screw in its Ø3 bore. The bore, the screw and five plate holes are coaxial at B(−185.9867, 16.0) (merged CAD-02 `nut_pivot`, `latch_polygons.parts.NutV2-1.pivot_B`). The string sits in the groove (floor z 22.5004 latched, CAD-09 `groove_floor`) and loads the nut about that bore at 517 N (600 N overload). The sear (pivot (−195.0898, 14.3135)) holds the nut lobe and passes the moment to the trigger tail (pivot (−215.8867, 6.0)). The finger releases it. All four parts are 6061-T6 in the CAD. The twin used to turn a different nut (the STEP-study polygon) about z 17.0. The task replaces polygon and pivot together and runs the as-built CAD parts and v3 at both pivots. It compares three CAD routes and locates the latched nut-sear contact against corners.

## Assumptions: mine vs the builder's

I re-derived the pivots, the materials and the groove height from the merged snapshots `2026-12-01_asbuilt.json` (CAD-02) and `2026-12-01_asbuilt_2.json` (CAD-09). They agree with the builder and with audit #1's table, which I do not repeat. Since audit #1:

- No `px2_twin/sims/latch_contact` code has changed except the new test (`git diff --ignore-cr-at-eol --stat 40cf2e9f HEAD -- px2_twin/`). The merge of main brought `shot_dynamics`, `drift.py` and CAD-10/11 data only. So audit #1's reproduction of 34 runs still stands.
- CAD-12 has been reworked and passed audit #2 (090e40c). Its rework changed `pivot_pins` bearing rows and added the CAD-03 provenance fields. TRIG-14 uses neither the bearing lengths nor the pre-CAD-03 support pose: §7 takes the support from CAD-03's +0.2306 z. No difference left unexplained.

## Earlier findings (audit #1), checked

| # | Audit #1 | Status | Evidence / reproduce |
|---|---|---|---|
| 1 | Closing-push angle not step-converged; a status was stated as fact; no request filed | **Fixed in the reporting, as asked.** 22 runs added at /8 and /16 (v3c17 μ 0.30 all 8 cases, asbuilt17 nominal × 3 μ). A status is counted only if it is the same at every step level computed. v3c17 nominal μ 0.30 is "not established" (16.734 / 16.675 / 16.659 / 16.655 / 16.765°). The 12 route-(c) fails sit at 14.93–16.04° at every level. The withdrawn sentence is gone from the summary, §4, §6 and §8. SUP-1796158780 was filed and is now a TRIG-19 board line. | `python docs/trigger_v3/nut_pivot_push_steps.py <runs.jsonl>` regenerates the committed md. I ran 11 runs at **600 N** on refined steps, which the builder had not run (`r600.py`). All 11 equal the builder's 517 N values to every printed digit: v3c17 nominal μ 0.30 16.675 / 16.659 / 16.655 / 16.765 at /2–/16; mc777_163 μ 0.30 15.281 (/4), 14.947 (/16); mc777_163 μ 0.05 /4 14.076; mc777_95 /16 17.057; asbuilt17 μ 0.05 /2 8.754, μ 0.30 /16 16.530; v3b16 mc777_163 /2 36.119. So counting each 517 N value for both loads holds at the refined steps too. |
| 2 | CORE recipe for route (b) raised ValueError | **Fixed.** `nut_pivot_v3b16_spec.json` and `nut_pivot_nutv2_outline_B.json` are committed. Both rebuild byte-identical from `make_v3b16_spec.build()`. The spec's `profiles_rel_B`, `pivots_B` and `parameters` equal `nut_pivot_cases.v3_spec("b16")`, the spec the study ran. The recipe in CORE-1796158719, using the committed outline, now runs. A test guards regeneration. | Scratch commands in this audit: `python -c` with `make_v3b16_spec.build()`, compared with the committed files and with `C.v3_spec("b16")[0]`, then `G.generate({**candidate params, nut_base:'cad_nutv2', nut_base_outline_B: <file>, nut_pivot_B:[-185.9867,16.0]})`. All True, no error. |
| 3 | `trigger_v3.py` CRLF | **Fixed.** `git ls-files --eol` → `i/lf w/lf`. `git diff --stat d12be6452225 HEAD -- px2_twin/sims/latch_contact/trigger_v3.py` → 25+ / 3−. | same commands |

## Findings

None.

## Checked and fine

- **F, gaming.** `git diff --ignore-cr-at-eol --name-status d12be6452225 HEAD` outside `docs/trigger_v3` and `ops/reports`: only `test_trig14.py` (new) and `trigger_v3.py` (the `nut_base` option, default unchanged). No test, check, threshold, tolerance, preset or file under `data/` is touched.
- **Push table logic** (`nut_pivot_push_steps.py`). The runs file has no duplicate rows (478 rows, 0 duplicate keys), so no level is silently overwritten. In the runs log the push depends on μ at some refined steps: v3c17 mc777_163 /4 gives 14.076 at μ 0.05/0.15 and 15.281 at μ 0.30. asbuilt17 /2 gives 8.754 / 13.851 / 16.550. The script groups by (design, case, μ), so this is handled correctly. The doc's sentence that the push "does not depend on the string force" is true. The script's docstring implies the push is also μ-independent; that is not used anywhere in the counting.
- **Doc consistency.** The §8.1 counts (v3c17 34 / 12 / 2; asbuilt17 4 / 2), the spreads (1.19°, 2.40°, 5.14°) and the "(c) ≤ 17.13°" ceiling all match `nut_pivot_push_steps.md` (mc777_95 17.133 at /1).
- **Route ranking** is unaffected by the push uncertainty: (b) ≥ 33.72° at every level, 17° above the limit.
- **Requests filed and closed into board lines:** CORE-1796158719 → CORE-35, SUP-1796158780 → TRIG-19 / TRIG-10, CORE-1796158820 (review runs).
- **Tests:** `python -m pytest -q px2_twin/sims/latch_contact` on 475a8a5: 76 passed, 0 failed, exit 0 (`pytest_latch.txt`; it took about 20 min under Winder load). This includes `test_trig14.py` and the new regeneration test.

## Not checked, and why

- **Full `pytest -q` suite on 475a8a5.** Not run by me. On Winder under load it takes more than an hour (audit #1 log, `event info` entries), and the task notes allow one pytest at a time. The builder's log `wt/TRIG/audit_out/trig14/full_suite_rw1.txt` ends `exit 0`, but the log does not name the commit. Since audit #1's own green full run (515 passed on 40cf2e9), the branch has changed by one test and by EOL only in `px2_twin/sims/latch_contact`, plus the audited main merge. I ran the latch_contact package instead (76 passed, above).
- **The rest of the 478 runs.** I did not rerun them beyond audit #1's 34 (all exact) and my 11 at 600 N. No simulator code changed since.
- **/8 and /16 on v3a16 and v3b16.** Not run: they sit ≥ 9° above their limit at /1–/4.
- **Everything else in audit #1's "Not checked"** (R9a/b/c on route b, the CAD closer bushing, the 3rd dimension of the as-built vertex contact, SolidWorks) is unchanged and still not checked, for the same reasons.

## Out of scope (does not change the verdict)

- **As built, the latch does not hold** (+36.6°, self-opening), and the nut bears on a sear vertex. This is still the strongest result of the task and belongs first in any handoff.
- **Route (b), the supervisor's pick, fails R8 at 600 N, μ 0.15** (31.05–32.38 N > 30). This is a "passes only if" on the trigger: it is Gabriel's decision or TRIG-04's budget, not a waiver.
- **SUP board line 22:45 for TRIG-10.** A released design whose push is within 2° of its limit is "not established". By that rule the 12 route-(c) fails (margin 0.66–1.77°) would also read "not established" rather than FAIL. Route (c) is not the released route, so this changes neither the pick nor this task. Whoever reuses route (c)'s push numbers should apply that rule.
- **The builder's full-suite logs do not record the commit hash.** Worth adding to the habit (e.g. `git rev-parse HEAD` as the log's first line).
