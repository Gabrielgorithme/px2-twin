# Audit TRIG-14 #4 — PASS

Branch `task/TRIG-14`, commit 56bd0dee6ee702b094faa4f1e0971fd14464a18b (base 0cc30c512b72). 2026-12-02, auditor AUD-M on MSI.
This is round 4. Audit #3 (AUD-M, fab21ec8) returned rework with three findings. SUP then sent the task back with the instruction "regenerate every run-derived table and figure on the merged simulator …". Per the protocol I checked only that those findings are fixed and that the rework diff (fab21ec8..56bd0dee: 8 TRIG-14 commits plus merges of main bringing TRIG-20) adds no regression.
Scratch: `C:\PX2work\run\AUD-M.scratch\TRIG14r4\` (`runs.jsonl` and `main.log` hold the 162-run rerun; also `cmp.py`, `tables.json`/`tables.md`, `sear_tail.json`, `step.py`/`step.log` and `pytest.txt`).
Every latch number is `simulated` (2D latch twin, rigid, Coulomb, quasi-static). Springs, E, Sy and μ are `assumed`. Nothing is measured.

## What it has to do (A.1, my words)

This is unchanged from audits #1–#3. The nut turns on the M3 screw in the CAD bore at B(−185.9867, 16.0). The task runs the as-built CAD parts and three v3 routes at both pivots (z 16 / z 17) and reports the latch rules on the worse pivot. It compares the routes so the supervisor can pick, and it checks the sear tail section through the blind hole at 517 and 600 N. In this round, every number has to come from the simulator that is on the branch: TRIG-12's governing pull and force envelope, plus TRIG-20's true-feature R1/R3/R4.

## Assumptions: mine vs the builder's

There is no new geometry or load assumption since audit #3. One input under the numbers changed: TRIG-20 was merged during the rework. I checked that the branch's simulator is main's. `git diff --stat origin/main HEAD -- px2_twin data tests` lists only the task's own `test_trig14.py` and `trigger_v3.py` (the `nut_base` option audited in #1/#2). Nothing under `data/`, `px2_twin/core` or `tests/` differs from main.

## Earlier findings, checked

| # | Audit #3 finding | Status | Evidence |
|---|---|---|---|
| 1 | Route R8 numbers and counts stale after TRIG-12 | **Fixed.** Every row is regenerated and reproduces exactly. The route table, the R8 counts (32/48 on every route) and the pick rationale are restated (doc §0, §4, §6). The withdrawn sentence about (b)/(c) and R8 is marked as withdrawn. | I reran the full `main` set (162 runs) on 56bd0dee. All 162 rows are identical to `nut_pivot_tables.json` in every numeric field (max abs diff 0 on break, R1, R3, R4, hold, pull, arm, N_ns, N_st, interference, push). The tables regenerated from my runs are identical to the committed ones in `rows`, `flips`, `worse_of_pivots` and `item2`. Spot values: v3b16 517 N μ 0.15 36.20 N; v3b16 600 N μ 0.30 72.52; v3c17 600 N μ 0.15 39.23. Command: `python docs/trigger_v3/nut_pivot_study.py <scratch>/runs.jsonl 2 main`, then `python <scratch>/cmp.py <scratch>/runs.jsonl` and `python docs/trigger_v3/nut_pivot_tables.py <scratch>/runs.jsonl <scratch>/tables.json`. |
| 2 | Sear tail R9(d) fails on 6061 | **Fixed (reported as FAIL)**: doc §3.1 and the report say FAIL at 163.8 MPa (600 N, μ 0.30) and 141.1 MPa (517 N, μ 0.30) against 138 MPa. "Passes on either material" is withdrawn. Options for TRIG-09 are given with numbers, as the 03:00 line asks. | `python docs/trigger_v3/sear_tail_section.py <scratch>/runs.jsonl <scratch>/sear_tail.json` gives a JSON identical to the committed `nut_pivot_sear_tail.json`, including `alternatives_for_TRIG09`. Hole options: 163.8, 0.15 mm wider tail 136.6 PASS. |
| 3 | N_ns/N_st, Hertz and patch numbers legacy | **Fixed.** The §3 force table (e.g. asbuilt16 517 N μ 0.15 1189/683) and the §5 patch numbers (b ≤ 0.050) use the envelope. The Hertz values recompute from the stated formula: p0 = √(65.1·38660/(π·0.3125)) = 1601 MPa. The "legacy … what the twin reports" and "TRIG-12 (parked)" sentences are corrected. | same rerun |
| oos | Guard test; CRLF scripts | Done. `test_committed_tables_match_the_simulator_on_this_branch` recomputes v3b16 nominal 517 N μ 0.15 and compares pull (±0.02 N), N_ns/N_st (±0.2), break and R4 (±0.001). All TRIG-14 files under `docs/trigger_v3` and `test_trig14.py` are `i/lf`. The exceptions are PNGs and the single-line `nut_pivot_asbuilt_spec.json` (`i/none`). | `git ls-files --eol docs/trigger_v3/nut_pivot* docs/trigger_v3/sear_tail* px2_twin/sims/latch_contact/test_trig14.py` |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | None that meets the rework bar. | | |

## Checked and fine

- **Reproduction.** I reran all 162 step-1 `main` runs (v3a16/b16/c17 × nominal + 7 instances × 3 μ × 2 loads, plus as-built 16/17 and legacy17). There were 0 errors and 0 differences from the committed tables. The tables and the sear tail regenerate identically.
- **Builder's self-reported convergence exception (acceptance 7).** The v3b16 μ 0.30 break moves between step levels. I reproduced it:
  - mc777_102: 4.32861 / 4.32861 / 4.33179 / 4.33179° at /1, /2, /4, /8.
  - mc777_193: 4.36548 / 4.36548 / 4.36157 / 4.36157°.
  - R4 moves ≤ 0.0006 mm, pull ≤ 0.02 N, N_ns/N_st ≤ 0.4 N.
  - The values settle at /4 = /8 and move in both directions, as the doc says. The largest spread is 0.0039° on a break of 4.3° (R7 already fails there at 4.24–4.52 against 4.0). No status depends on it. The cause is in TRIG-12's merged statics, and request SUP-1796188280 is filed.
  - It exceeds TRIG-01's 0.001° tolerance, and the report says so plainly. It does not change a Prototype-2 number at any precision that matters, so it is not a rework item (`step.log`).
- **`statics_cad_seat` arm on designs that are not NutV2 about z 16** (request SUP-1796183840). I checked that it does not change the route conclusions. The governing pull without that model, at 517 N μ 0.15:
  - route (a) is governed by `statics_flat`, 32.5–33.4 N;
  - route (c) is governed by `statics`, 30.6–32.0 N.
  - Both still fail R8 (30 N), so "R8 fails on every route" holds.
  - On (b), the pick, `statics` governs (contact arm 8.971) and `statics_cad_seat` (CAD arm 9.0831) is 0.7–1.1 N lower, so the reported value covers the CAD seat.
- **Pick (b).** It now rests on the closing push (b ≥ 33.7° at every step level against c ≤ 17.1°) and on the CAD cost: (c) leaves 0.06 mm of MidPlate2 wall and moves six holes. Both hold on the regenerated runs. R8 no longer separates the routes, and the doc says so.
- **F, gaming.** No test, threshold, check or preset changed. The only test change in the rework is the added guard test. The branch matches main outside the task's files. Commit identities are only px2-winder@/px2-msi@ noreply.
- **Tests.** `python -m pytest -q px2_twin/sims/latch_contact tests/test_drift.py tests/test_line_endings.py` on 56bd0dee: all passed (229 dots), exit 0 (`pytest.txt`).

## Not checked, and why

- **The `tband`, `step`, `pushfine`, `lattice`, `play` and `chord` sets were not rerun in full.** I reran only the 8 step runs above. These sets are unchanged in kind since audit #1. The builder states that TRIG-20 moved only R1/R3/R4 on the v3 specs, and the main set confirms that. A full rerun is about 300 runs more on a PC that already hit MemoryError tonight.
- **I did not mutate the table to show the guard test fails.** Its tolerances (0.02 N on pull) are far tighter than the TRIG-12 shift it guards against (7.8 N), so I read it rather than ran a mutant.
- **The full pytest suite** was not run, per protocol (`merge-audited`).
- **Everything listed as not checked in audits #1–#3** is still unchecked: R9a/b/c on route (b), the CAD closer bushing, the third dimension of the as-built vertex contact, SolidWorks.
- **The pre-TRIG-12 "before" rows** of `nut_pivot_compact.md` are read back from git at fab21ec8 by `nut_pivot_old_rows.py`, not rerun. They are the same rows audit #3 compared against.

## Out of scope (does not change the verdict)

1. **R8 fails at μ 0.15 at 517 N nominal on every v3 route** (34.3–36.2 N against 30). The oiled trigger therefore no longer meets the pull rule on the merged pull model. This belongs to TRIG-04 and TRIG-12, and it is the most important number in this report for the trigger. The handoff must not present v3 as passing R8.
2. **The sear tail fails R9(d) on 6061-T6** at μ 0.30 (163.8 MPa, SF 1.68). The 0.201 mm wall at the blind-hole mouth is under the audit standard's 2 mm look-closely line by an order of magnitude. Both are listed for TRIG-09. The 0.15 mm outward-offset option grows the whole sear section, including the contact faces, so TRIG-09 has to recheck R3/R4 if it takes that route.
3. **Acceptance 7 is reported FAIL by the builder** on two quantities with no status effect: the v3b16 break (0.0039°) and the as-built hold angle against chord (36.58 / 38.18°, hand check 37.4°). SUP should decide whether TRIG-01's 0.001° tolerance still applies after TRIG-12 (request SUP-1796188280).
4. The closing push (`relax()`) is still not step-converged (SUP-1796158780). Two v3c17 statuses are "not established".
