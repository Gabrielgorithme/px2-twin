# Audit TRIG-14 #3 — REWORK

Branch `task/TRIG-14`, commit fab21ec86fcd6723c02de9842e2ddae7197334a3 (base 36552fa293d2). 2026-12-02, auditor AUD-M on MSI.
Round 3. Audit #2 (AUD-W, 475a8a5) passed. SUP sent the task back because `tests/test_line_endings.py` failed on main after the merge. Since audit #2 the branch has: d490b95 (report), 5bf7c10 (merge of origin/main, **which brings TRIG-12's `latch_contact/sim.py`**), 2a01a6c (the LF rework), and fab21ec (merge of main, health commits only).
Scratch: `C:\PX2work\run\AUD-M.scratch\TRIG14r3\` (`rerun.py` / `rerun.log`, `asbuilt_runs.py` / `asbuilt.jsonl` / `asbuilt.log`, `sear_tail_merged.json`, `pytest.txt`).
Every latch number here is `simulated` (2D latch twin). Springs, E, Sy and μ are `assumed`. Nothing is measured.

## What it has to do (A.1, my words)

Unchanged from audits #1 and #2, which I do not repeat. The nut turns on the M3 screw in the CAD bore at B(−185.9867, 16.0). The task runs the as-built CAD parts and three v3 routes at both pivots and reports the latch rules. It compares the routes so the supervisor can pick one, and it checks the sear tail section with the blind hole at 517 and 600 N. This round I only had to check that SUP's line-ending failure is fixed and that the rework introduced no regression. The rework includes a merge of main that changed the simulator under the task's numbers.

## Assumptions: mine vs the builder's

The geometry and the pivots are unchanged since audit #2. One difference is new. The report (`ops/reports/TRIG-14.md`, "What I did not do") says "the pull is the twin's reported (legacy) pull; TRIG-12 (parked) …". TRIG-12 is not parked. It was merged into main (88e5753, `state TRIG-12: done`), and 5bf7c10 brought it into this branch. On this branch the twin now reports:
- `peak_trigger_pull_N` = the largest pull over every model (`governing`) while `seat_is_cad` is false. It is false on every TRIG-14 design: the v3b16 arm is 8.971 against 9.0831 ± 0.05.
- `latched_N_ns_N` / `latched_N_st_N` = the force envelope over the four friction senses and the models (`force_envelope`).

`nut_pivot_cases.row_of` reads exactly these fields (`peak_trigger_pull_N`, `latched_N_st_N`). So the committed tables, the R8 counts, the route table and the sear-tail section were computed on a simulator that this branch no longer contains. The doc says "N_ns, N_st are the latched forces of the legacy force evaluator (what the twin reports)" (§3). That is no longer true on HEAD.

## Earlier findings, checked

| # | Earlier | Status | Evidence |
|---|---|---|---|
| SUP 2026-12-02 | `test_line_endings.py::test_no_cr_outside_legacy_list` fails on 7 TRIG-14 files | **Fixed.** | `git diff --ignore-cr-at-eol --stat 5bf7c10 2a01a6c -- docs px2_twin` lists only the four writers, each changed by one line to `encoding="utf-8", newline="\n"`. Python 3.12.10, so `write_text(newline=)` is valid. `git ls-files --eol`: all in-scope TRIG-14 `.md`/`.json`/`px2_twin` files are `i/lf`. `tests/test_line_endings.py` is not edited (`git diff --name-status 36552fa HEAD -- tests/` is empty). The test passes (below). |
| #1 audit #1 F1–F3 | push convergence reporting, v3b16 spec, trigger_v3.py LF | Still fixed. No task file other than the four writers and the report changed since audit #2. | as above |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The route comparison's R8 numbers and counts do not reproduce on the branch head.** The merge 5bf7c10 brought TRIG-12's governing pull into `sim.py`, and `row_of` reads it. The committed `nut_pivot_tables.json/.md`, the doc §4/§6 route table and the report's route table still hold the legacy pull. The pick rests on "(b) costs R8 only at 600 N μ 0.15 by 1.0–2.4 N; (c) passes R8". On HEAD, (b) fails R8 at **nominal 517 N, μ 0.15**, and (c) fails R8 too. This changes the trade the supervisor was asked to pick from. | Nominal, HEAD vs committed table (limit 30 N at μ 0.15, 45 N at μ 0.30). **v3b16** 517 N μ 0.15: **36.20** vs 28.42 (table PASS, now FAIL). v3b16 600 N μ 0.15: 41.41 vs 32.38. v3b16 600 N μ 0.30: **72.52** vs 44.06 (table PASS, now FAIL). **v3c17** 600 N μ 0.15: **39.23** vs 28.28 (table PASS, now FAIL; the report says (c) has 0 R8 fails). v3a16 517 N μ 0.05: 20.38 vs 18.15. legacy17 517 N μ 0.15: 19.97 vs 17.63. Break, R3, R4, hold and push are identical to every digit: the hold test still uses the flat arm (`_hold_string_mode`), so only pull and forces moved. | `python C:\PX2work\run\AUD-M.scratch\TRIG14r3\rerun.py` from the clone root (calls `nut_pivot_cases.run_job` on 9 nominal jobs and prints HEAD against `nut_pivot_tables.json`); log `rerun.log`. Full regeneration: `python docs/trigger_v3/nut_pivot_study.py <out> 4 main` then `nut_pivot_tables.py`. |
| 2 | **Sear tail R9(d): reported PASS on both materials, FAILS on the CAD material (6061-T6) on HEAD.** `sear_tail_section.py` takes `N_st` from the runs. On HEAD that is the force envelope, up to 1.67× the legacy N_st the doc used. The sear holds the string. NORTH_STAR §4 says rules there are only ever tightened, and the doc's sentence "R9(d) passes on either material" is now wrong. | asbuilt16 600 N μ 0.30: N_st **1024.3** N (doc 614.7). σ at the hole mouth **153.9** MPa (doc 92.3). Largest on the tail **163.8** MPa (doc 98.3). Without the hole 139.9 MPa at the mouth. Allowable SF 2: 6061-T6 **138**, 7075-T6 251.5. Also over 138: asbuilt16 517 N μ 0.30 sweep 141.1; asbuilt17 600 N μ 0.30 mouth 137.8 / sweep 146.7. asbuilt16 600 N μ 0.15: 117.4 (doc 88.8). | `python C:\PX2work\run\AUD-M.scratch\TRIG14r3\asbuilt_runs.py <scratch>\asbuilt.jsonl asbuilt16,asbuilt17` then `python docs/trigger_v3/sear_tail_section.py <scratch>\asbuilt.jsonl <scratch>\sear_tail_merged.json` (both from the clone root). |
| 3 | **Every N_ns / N_st figure in the doc and tables is the legacy evaluator's**, and on HEAD the twin reports the envelope. This includes §3's as-built force table, the §5 Hertz/contact-patch numbers derived from N_ns, the v3 tables and the "N_ns +1.25 %" arm remark. The Hertz figures are reported only (no rule judged on them). But they are numbers going into the v3.1 handoff, and they are low. | asbuilt16 517 N μ 0.15: N_ns 1189.0 / N_st 683.2 on HEAD vs 1055 / 517 committed. v3b16 517 N μ 0.15: 818.7 / 298.7 vs 790.0 / 226.6. v3b16 600 N μ 0.30: 1002.5 / 383.4 vs 967.3 / 224.3. | same `rerun.log` / `asbuilt.log` |

What the rework must do. Regenerate every run-derived table and figure on the merged simulator: `main`, `tband`, `step`, `pushfine`, `lattice`, `play`, `chord`, the sear tail, and the Hertz numbers. Then restate the R8 counts, the route table, the pick rationale and the R9(d) verdict, and fix the "TRIG-12 (parked)" and "legacy … what the twin reports" sentences. If the sear-tail fail stands, list it for TRIG-09 with the alternatives, as the 03:00 line asks. If the builder thinks R8 or the stress rules should read the legacy model for this comparison, that is a decision for SUP/TRIG-12, not this branch. Nothing here asks for a rule to change.

## Checked and fine

- **Line-ending fix.** Content-identical apart from EOLs. The writers are fixed at the source. The test is not edited.
- **F, gaming.** Outside `docs/trigger_v3` and `ops/reports`, the task's own diff against base is `test_trig14.py` (new) and `trigger_v3.py` (`nut_base` option, as in audit #2). Every other change under `px2_twin/`, `tests/` and `data/` comes from main merges (TRIG-12, CORE-29, CAD-12, validation). No threshold, check or test belonging to this task was edited.
- **Tests.** `python -m pytest -q px2_twin/sims/latch_contact tests/test_drift.py tests/test_line_endings.py` on fab21ec gave 222 passed, exit 0 (`pytest.txt`, first line is the commit hash). `test_trig14.py` pins nothing that TRIG-12 moved, so it stays green although the tables are stale.
- **Break, R3, R4, hold angle and closing push** reproduce exactly on HEAD for all 9 re-run designs/cases. TRIG-12's hold test stays on the flat arm because `seat_is_cad` is false (v3b16 contact arm 8.971 vs 9.0831 ± 0.05). So the R4/R7/push columns and the as-built "does not hold, +36.58°" headline stand.

## Not checked, and why

- **The full 478-run regeneration on HEAD.** I re-ran 9 nominal cases plus the 12 as-built cases. That is enough to show the tables are stale, and the builder has to regenerate everything anyway. The worst-20 instances, the step/lattice levels and the play/chord sets were not re-run.
- **Whether R8 should be judged at r 38 or on TRIG-12's finger band** (TRIG-12 judges 70.1 N at the band top). I used the twin's reported `peak_trigger_pull_N` against D5 as TRIG-14's own `r8_ok` does.
- **Full pytest suite.** Not run, per the auditor protocol (it runs in `merge-audited`).
- **`docs/trigger_v3/*.py` still CRLF.** `nut_pivot_cases.py`, `nut_pivot_bore_walls.py`, `nut_pivot_tables.py` and `sear_tail_section.py` are CRLF and `nut_pivot_study.py` is mixed. `docs/**/*.py` is outside CORE-29's scope, so the test passes. I did not judge this a defect.
- **Everything in audits #1 and #2 "Not checked"** (R9a/b/c on route b, the CAD closer bushing, the third dimension of the as-built vertex contact, SolidWorks): unchanged and still not checked.

## Out of scope (does not change the verdict)

- A merge of main that changes a simulator under a submitted study should trigger a rerun before resubmit. A cheap guard: a test that recomputes one nominal row of `nut_pivot_tables.json` (e.g. v3b16, 517 N, μ 0.15: pull, N_ns, N_st) and compares it with the committed value. That would have caught this.
- The 4 CRLF and 1 mixed `.py` files under `docs/trigger_v3/` are outside CORE-29's scope. Converting them would avoid the next scope widening.
