# PX2 run audit: what the run taught, what changed, what the next run must show

Audit of the PX2 multi-agent run (5 to 21 December 2026, 251 tasks, 4 worker slots on one 16 GB PC, solves on the second PC (Winder)). Priorities, in order: wall-clock speed, Gabriel's attention, token cost. Every process went through the hobby filter: **keep** (catches real errors cheaply or keeps the work honest), **lighten** (useful, cost out of proportion), **cut** (ceremony, duplicates, gates that never caught anything); **add** marks a new check or tool.

Numbers are this run's unless marked "estimate". Costs are list-price equivalents (the run is on plan billing). Where two analyses measured the same thing, the headline is `baseline.py`'s number and the other one is named with what it measures. Area files `a01` … `a12` are the audit's working notes; commits are in the public repo unless marked.

## 1. Summary

1. Half of every task's wall time was waiting, not work: phases add up to 800 h, task walls to 1,598 h (baseline).
2. Builders spent 38 % of their wall time running or waiting on tests; the model itself worked about 15 % of it (a03, a10).
3. A merge took 37 min median, 173 min p90 (baseline). The tests were about 10 min of it; the rest was waiting for the one merge lane (a02).
4. Main was red 156.6 h in 17 periods, about half the logged run (baseline), almost always from slow browser tests that the merge did not run.
5. Audits cost $154, 6.7 % of worker spend, and their REWORKs were mostly real engineering defects: kept in full for numbers, CAD and safety; trialled off for UI, tools and docs.
6. 10.8 % of 4,590 SolidWorks scripts failed; a median CAD task made 60 SolidWorks calls (a07). The upgraded MCP types 82 % of those failures (replay).
7. The coordinator side cost about $115/day after 12-17, against $61/day before (a05, estimate from transcripts).
8. The dashboard's "merged around" ETA was off by 254 min median; the new display back-tests at 22 min (a11).
9. 39 numeric rules traced; 14 are real limits, 18 guidelines. 7075-T6 now has one value: yield 460 MPa, fatigue 338 MPa.
10. All eleven packages are landed and pushed. Pilot result: four tasks merged in 1 h 57 min, none parked, merges 0.6 to 14 min, 10 % of builder time on tests, 6 process faults found (4 fixed the same day); see section 12.

## 2. Baseline (this run)

Window 12-05 to 12-21 10:33; "current" = 12-16 onward. Median / p90. Source: the audit's baseline script (`baseline.py`), from the run event log (from 12-08 only), `metrics.jsonl`, `state.json`, the session outputs and git.

| Metric | All | Current | Other measure (source) |
|---|---|---|---|
| Tasks merged | 180 | 63 | |
| Task wall, first activity to merge (h) | 5.2 / 27.2 | 7.8 / 29.0 | |
| Build, all builder sessions per task (min) | 115 / 491 | 155 / 493 | |
| Merge, `Merging` to merged (min) | 37 / 173 | 40 / 266 | 41 / 195 from audit end, queue included (a02) |
| Gaps outside sessions and merge, per task (min) | 64 / 752 | 110 / 752 | |
| Busy worker slots, % of configured | 71 % | 68 % | mean 1.73 sessions alive (a09) |
| All 4 workers busy | 6 % of time | 11 % | |
| Worker cost total / per task median (USD) | 2,294 / 8.9 | 961 / 11.9 | $2,970 incl. sessions with no metrics row and 12-02..04 (a10) |
| Builder session wall (h) | 585.6 | | 510 h of transcripts, base of the 38 % test share (a03) |
| Tasks with more than one builder session | 62 % | 68 % | 67 % by transcripts (a03) |
| First pass (one builder session, no rework, no merge failure) | 27 % (49 of 180) | | |
| Tasks with an audit REWORK | 12 % | 5 % | |
| Tasks with a merge failure | 26 % | 22 % | |
| Questions: escalations / needs_human results / card pictures | 10 / 59 / 27 | 10 / 31 / 27 | |
| Main red: periods / hours | 17 / 156.6 | – / 83.0 | 165 h if any red file counts (a02) |
| Background full suite cycle (min) | 386 / 974; 10 of 27 green | | |
| SolidWorks lane busy / SW task waiting while lane busy (h) | 127.4 / 53.5 of 394.6 | 64.4 / 34.7 of 130.6 | SolidWorks calls themselves: about 21.5 h (a07) |
| SolidWorks COM restarts in the log | 8 | | 9 more by hand, from coordinator transcripts (a07) |
| Idle slot-minutes with no logged cause | 97 % (282 h) | | |

The last row is itself a finding: the log could not say why slots sat idle. P-A added the missing lines.

## 3. Findings per area

Format: finding, evidence (number, area file), bin, package.

### 3.1 Throughput and critical path (a01)
- **Merge queue on the critical path**: 21 h of the 152 h critical chain (13 tasks, 12-15 to 12-21). The merge pick took the oldest task first, blind to dependents. Add critical-first merge. P-A. Estimate 12-15 h.
- **Parks and holds on the chain**: SEAR-CAD spent about 21 h of 46.6 h outside a session; 81 holds left 46 worker-hours idle while a held task was ready. Lighten: a `priority` field, holds for conflicts only, critical parks first. P-A, P-K.
- **SolidWorks lane held through tests** (about 15 h with no session); a read-only check waited 9.2 h behind an edit task. Add: `testing` status frees the lane; read-only lane on Winder. P-A.
- **Task size**: a first build of 2 h or more took 9.6 h to merge and went back to rework 77 % of the time; under 1 h, 1.7-1.9 h. Target 0.5-2 agent-hours. P-J, P-K.
- **The end of the run was a dependency chain**, not SolidWorks (lane idle 0.0 worker-hours on 12-20/21). Only asking the chain's decisions earlier helps.

### 3.2 Merge and test pipeline (a02)
- **The long step is the lane, not the tests**: lane wait p90 150-200 min against a 10 min quick run; the same-base skip fired 0 times. Keep the re-run, skip it when main's change does not reach the tests' imports. P-B. Estimate 13 h of lane per 5 days.
- **Background chunk not preemptible**: today's two slow merges waited 22 and 32 min on it. Lighten. P-B.
- **No browser test at merge**: 15 of 21 red files were browser files, found 6-16 h later; 11 fix tasks, 30.5 h, $59. Add a capped smoke set, affected slow tests after merge, full suite nightly. P-B, P-E.
- **Suite hobby filter**: 113 of 147 files never failed; about 4,500 serial s move to nightly; `test_perf` (32.5 h red) runs idle or nightly, its 1.15 limit unchanged. Lighten. P-E.

### 3.3 Worker briefing (a03)
- **Tests take 38 % of builder wall**, unchanged by the 12-15 prose rule. Cut the prose, add a 20-min pytest budget hook. P-C. Estimate 40-70 h.
- **Re-dos start cold**: 12.9 min median to first edit. Add resume of the builder's own session. P-C. Estimate 25-30 h.
- **Mandatory reads ignored**: DESIGN_LOCK opened in 41 % of sessions; 56 % of auditors re-read the auto-loaded CLAUDE.md. Lighten: the spec names the lock lines. P-J.
- **Handoffs grow without limit** (max 336 kB). Lighten: 80 lines, 2 KB result block. P-J. Wrap-up ($0.24 in the run): keep.

### 3.4 Audit process (a04)
- **The full audit catches real defects**: about 33 of 38 REWORKs (all auditor outputs since 12-02) were engineering defects, for example a sear bore at 672 MPa over a 655 MPa yield; about $6 each. Keep.
- **Notes went nowhere**: 1,415 notes appended to `IDEAS.md`, cited by 0 of 251 specs; 16 of 45 sampled were real points. Lighten (severity, follow-up file). P-C, P-J. A triage of all notes found about 45 distinct points, 14 still open, now queued.
- **Risk tiers**: UI/tools/docs audits gave 4 REWORKs in 145 ($89), 0-1 escapes by replay. Cut for those as a logged trial; skip the re-audit after a PASS when only merges or tests changed (99 audits, 2 REWORKs). P-C. Estimate about $120 per run.
- **Structural misses** (stale geometry, weakened tests): add machine guards. P-C, P-H. Queue-level audits (15 of 19 findings confirmed on 12-17): keep.

### 3.5 Coordinator and Gabriel's attention (a05)
- **Delegation doubled coordinator-side spend**: its subagents went from $26 to $92/day after 12-17. Lighten: act yourself under about 5 tool calls. P-K. Estimate $40-50/day.
- **The ask path had 7 hops**: cards waited 52, 88 and 619 min before the phone asker, 4 min median with it; Gabriel taps an answer in 0.7 min median. Lighten: one `escalate` command, a permanent asker. P-C, P-K.
- **8 of 27 pushed questions** were not needed under the rules of the time. Keep one ask/decide line. P-K.
- **Hand work**: about 430 hand-typed state reads, about 40 watch re-arms a day; Gabriel typed 21 status polls. Add `coord.py`, a repo watch, a phone status line. P-K, P-F.

### 3.6 Methodology and standards (a06)
- **Precision beyond the inputs** (inputs ±10-50 %; a part converged at u 0.357; 4 precision questions in 2 days). Lighten: two meshes from u ≥ 0.6, 3 significant figures, 0.05 / 0.1 mm. P-J.
- **Lock of 73.5 KB, read by a third of sessions.** Lighten to a 6 KB rulebook plus a searchable log. P-J.
- **Stop lines written nowhere**: write once. **Frozen files**: keep, enforce by machine. P-J, P-C, P-H.
- **Stale geometry recurred**: TRIG-INSERT's sim outline was 0.8 mm off the CAD, found by Gabriel. Keep, re-aim: outlines from CAD export within 0.05 mm. P-H.

### 3.7 CAD and SolidWorks toolchain (a07)
- **Errors returned as text with no next step**: 495 of 4,590 scripts failed; `isError` never set. Add typed errors and hints. P-G. Estimate about 250 turns, 3 h, $20 per run.
- **`dialogs()` false positive** refused 47 scripts. Fix. P-G.
- **17 restarts (8 automatic, 9 by hand)**, one 3 h overnight wait. Add a watchdog under Gabriel's 12-14 restart rule. P-H.
- **Helpers rewritten**: component lookup 379 scripts, mass/volume 398, dimensions 355. Add a library. P-G. Estimate 15-25 % fewer calls.
- **Duplicate backups**: 85 of 146 zips byte-identical (about 5.3 GB). Lighten. P-H.

### 3.8 Twin and simulation (a08)
- **One cache key for everything**: the hand-over table is 63 % of a cold build, yet 40 of 50 re-keys did not touch it. Add stage caches. P-D.
- **Caches not shared**: 411 of 677 warm-ups rebuilt a key built elsewhere. One cache. P-D.
- **Pruner evicted live builds**; every browser test waited for five toy packs. Fix both. P-D, P-E.
- **Browser lock held 165.6 h in 11 days**, 40 % by two files. Lighten (Python data checks; pixel look guards kept). P-E.

### 3.9 Compute and resources (a09)
- **Browser tests render on the CPU**: one process took 72 % of all threads. Add a GPU-flags helper, piloted on three files. P-E. Gain not measured.
- **Leaks**: about 2.5 GB held by dead work. Automate the sweep. P-A.
- **Winder solves**: idle 85 %, yet short solves waited 33 h behind long ones; in-house PARDISO solves could not go there. Add a short lane and `pyjob`. P-I. Estimates 5-15 h and 2-6 h.
- **Four memory thresholds**: one false block (1.5-2 h), 2 MemoryErrors missed. Lighten to one class per task. P-A.

### 3.10 Orchestration best practice (a10)
- **Resume instead of cold handover** (26 % of builder passes). Apply. P-C.
- **Metrics were wrong**: 213 of 959 sessions logged under half their cache reads. Apply whole-session totals and a scorecard. P-C.
- **Hooks for never-bend rules**, terse test output. Apply. P-C, P-E.
- **Plain-code orchestrator**: keep; built-in replacements rejected (section 6).

### 3.11 Dashboard (a11)
- **ETA was not a model**: 254 min median error; the 35 % bar was a constant. Cut; show step, time so far and usual range, merge time only after a passed audit. P-F.
- **Stale "Held" line**: run2 never cleared `held`. Fix. P-A, P-F.
- **Too much on the page**: 17 uncircled sections go, phone page 33 % shorter; Needs Gabriel shows escalated questions only. P-F.

### 3.12 Out of the box (a12)
- **Machinery took about 40 % of spend** (upkeep tasks 14 % of worker hours; coordinator layer about 36 %, estimate). Most test-speed machinery serves a 6.5 h suite that is 69 % browser.
- **Adopted in part**: browser tests out of the gate (smoke set kept), an express lane as audit tiers, edit-time hooks, "freeze run2.py" (not met, section 5).
- **Not adopted**: two workers, review windows, planning families (section 10).

## 4. Keep / lighten / cut

| Process or check | Verdict | Data behind it |
|---|---|---|
| Full audit for numbers, CAD, safety | keep | ~33 real defects in 38 REWORKs; $154 total (a04) |
| Audit for UI/tools/docs only | cut (logged trial) | 4 REWORKs in 145 audits, 0-1 escapes by replay (a04) |
| Re-audit after a PASS when only merges/tests changed | cut | 99 audits, 2 REWORKs, both on engineering files (a04) |
| Audit notes to IDEAS.md | lighten (severity, follow-up file) | 0 of 251 specs cite it; 16 of 45 sampled notes real (a04) |
| Queue-level audits | keep | 15 of 19 findings confirmed 12-17 (a04) |
| Prose test rule | cut (hook replaces it) | test share 38 % before and after (a03) |
| Merge-time targeted re-run | lighten (import-closure skip) | same-base skip fired 0 times; 818 min in 5 days (a02) |
| Background full suite every cycle | lighten (nightly, preemptible) | 974 min median cycle lately (a02) |
| Browser tests in gates | lighten (smoke set at merge) | 69 % of suite time; 15 of 21 red files (a02, a12) |
| `test_perf`, `test_toy_perf` | lighten (idle/nightly, 1.15 kept) | 14 retries, 32.5 h red (a02) |
| Twin pre-warm | lighten (only with `twin_server`; skip if warm) | 489 warm pre-warms 5.4 h (a08) |
| Two-density convergence always | lighten (from u ≥ 0.6) | converged at u 0.357; FE-1212 $132 (a06) |
| Approximations register | cut as a register | 2 reads, stale since 12-10 (a06) |
| Lock "read in full" | lighten (rulebook + log) | opened in 34-42 % of sessions (a06) |
| Frozen files | keep, enforce by machine | 0 violations, prose only (a06) |
| CAD read-back first | keep, plus machine check | caught a 0.075 vs 0.27 mm leg (a06) |
| CAD backup before edits | keep, one per real CAD state | 1 real restore; 85 of 146 zips identical (a06, a07) |
| `asm_check` | lighten (once at the end) | 112 s median, 34 % fail (a07) |
| Hold-as-order | lighten (`priority` field) | 46 worker-hours idle (a01) |
| Four memory thresholds | lighten (one class per task) | 1 false block, 2 MemoryErrors missed (a09) |
| Dashboard ETA and % bar | cut | 254 min median error (a11) |
| Coordinator delegation of small work | lighten | subagents $26 to $92/day (a05) |
| 0.2 mm moving clearance | lighten to an in-plane guideline | agent origin, never sourced (ledger #19) |
| Cocking balance 1.5 | guideline | fails safe; the bench measures it (ledger #14) |
| Tooth thickness R5 | cut | FE rows judge it directly (ledger #7) |

## 5. Changes made

Each package was written in a private clone, then rebased in its own worktree, tested with targeted tests and landed by the lead through `run2/coord/land.py` after a privacy scan. Commits are short hashes on the PX2 main branch unless marked.

| Package | What changed | Expected gain (how estimated) | Verified | Commits |
|---|---|---|---|---|
| P-A scheduler | Critical-first merge and dispatch (`priority`, `est_h`); `testing` status frees SolidWorks; Winder read-only lane (respects the away toggle); `mem_class`; `tests_missing` lint, refused by `land.py`; slot sweep by folder; status, idle-cause and memory log lines; `held` cleared; `run2.py new-run` | 12-15 h on this run's chain (replay); up to 15 h lane time (a01) | Selftests T104-T108 plus targeted | 5334d877, 3593de2c |
| P-B merge and suite | Import-closure skip of the merge re-run; preemptible, below-normal background chunks; browser smoke set (~600 s); affected slow tests after merge; pre-warm only when needed; nightly full run at 01:07; pytest exit 4/5 = queue-error card; SolidWorks MCP environment for SW sessions | 13 h lane per 5 days, p90 minus 40 min (a02 replay) | B01-B10 and 23 existing selftest cases; full selftest not run at landing | c288eb4b; settings a6c57262 |
| P-C sessions | 20-min pytest budget hook (refuses a test near the 180-min ceiling); builder resumed after rework, with tests already passed listed; audit tiers and re-audit skip; note severity to `FOLLOW_UPS.md`; merge guards; protected/frozen edit hook; whole-session metrics and scorecard; 1 h cache TTL; `escalate --option --picture`; auditor's minor text fix (`audit_text_fix`); worker env (terse tests, SolidWorks session tag); local SolidWorks MCP blocked in Winder-lane sessions | 40-70 h tests (a03); 25-30 h cold starts (a03); about $120 audits (a04) | Selftest cases plus targeted | 0fc73602, e2425a5b, ff72de81 |
| P-D twin cache | Stage caches (hand-over table, draw_force), one shared cache, pruner by key, `twin_server` no longer waits for toy packs | Measured, section 5.2 | Stage compare bit-identical (0 differences); targeted tests and one browser test through `twin_server` | 63ecdd24 … 1227952b (7 commits) |
| P-E tests | `nightly`, `smoke_browser`, `load_sensitive` sets; terse output for agents; WebGL backend helper (d3d11 default, SwiftShader fallback) on three files; FE display checks in Python; browser lock priority for merges; TRIG-INSERT's alias test files removed | ~4,500 serial s off each cycle (a02) | Targeted; d3d11 comparison not run | 9efd42f9 … 7268f1d8 (7 commits) |
| P-F dashboard (outside git, old files archived) | Step · time so far · usual range; merge time only after a passed audit; Time block and 4 tiles gone; header trimmed; Needs Gabriel = escalated questions; Winder toggle; title from run name; counts only the current run | ETA error 254 → 22 min (back-test); phone page 33 % shorter (a11) | 45 tests; Edge only; phone screenshot sent to Gabriel | dashboard clone f35e0af, 274d22d |
| P-G SolidWorks MCP (GG-SolidWorks-MCP repo) | See section 8 | 82 % of failures typed (replay) | 79 mocked tests; 22 of 22 live read-only checks; real MCP client run | repo merge fa940f3; skill 1b66408 |
| P-H SolidWorks operations | `sw_watchdog.py` (kill by pid, start one copy, one start retry); `cad_backup.py` skips an unchanged fingerprint; workers stop zipping; `winder_sw.py` exits 4 on a failed script, read-only guard, native HTTP entry; `cad_stale` fails on unknown sources of governing rows, nut hash; `cad_outline.py` (CAD export, 0.05 mm) | ~5.3 GB duplicate zips avoided; 8 silent bridge failures now visible (a07) | 102 tests; watchdog used on 3 real crashes | 0e51fb6b … 172f1224 (9 commits) |
| P-I Winder compute | Two runner lanes; `pyjob` op; memory gate from the job's peak; Python 3.12 embeddable plus numpy/scipy/pypardiso in its own folder on Winder (hash-pinned, offline install); real cores and RAM read back (6 cores / 12 threads, 15.9 GB) | Measured, section 5.2 | PARDISO check job passes | 3af37b3e … c6ef10fd (11 commits) |
| P-J prompts and lock | 6 KB standing-rules file plus searchable log; rules table with sources (`run2/lock/0_rules_and_sources.md`); builder, auditor, wrap-up prompts rewritten; spec template; handoff format; slimmer CLAUDE.md and AGENTS.md; 12-06 lines retired | ~15k tokens per session (a06 estimate) | Selftest's fake claude parses the prompts | ec061be8 … 9bb9fe52 (6 commits) |
| P-K coordinator | `coord.py` views; question files and asker; watch and Stop hook in the repo; `land.py` syncs itself; README holds every how-to; COORDINATOR.md, skill, his rules file and the asker brief replaced (backups beside them); memory consolidated (24 notes archived, 4 kept) | $40-50/day (a05 estimate); ~60 tool calls/day | Coord tool tests; outside-repo files applied by hand | 19e36037 … 055f1625 (8 commits) |
| Lead | Queue fix for TRIG-INSERT's tests; audit docs (ledger, follow-ups, next queue); 7075 value; queue settings for the next run | | Line-endings test ran after landing (lead's slip) | 106fd97a, f2c8ae6d, be6fa656, a6c57262 |

### 5.1 run2.py growth

a12 found run2.py grew by 4,602 lines during the run, and the plan decided to freeze its growth. That did not happen. Net growth in this audit, from the commits' diffstat:

| Package | run2.py net lines | Other |
|---|---|---|
| P-C | +767 | selftest +193 |
| P-A | +553 | selftest +284 |
| P-B | +367 | new `run2/mergegate.py` +454; selftest +291 |
| P-D | +83 | selftest +33 |
| Total landed | +1,768 (4,465 → 6,233 lines) | +454 in mergegate.py |

The unused agy backend (about 430 lines, a10) was not removed. Freezing and shrinking run2.py is a follow-up, not a result of this audit.

### 5.2 Measured so far (not estimates)

| Item | Before | After | Source |
|---|---|---|---|
| p2_sized cold build | 369 s | 287 s with empty stage caches; 75 s with stages cached (the usual case after a sim edit) | P-D stage 2; compare bit-identical, 0 differences |
| Warm twin service load | 45.9 s | 24.3 s | P-D stage 2 |
| PARDISO solve (check job) | 16.5 s on this PC | 9.6 s on Winder, results equal to 1.3e-11 | P-I, c6ef10fd |
| SolidWorks restart after a hard crash | by hand, up to 3 h overnight | 42 s; one failed start (fixed in 172f1224, started by hand that time); 25 s | `sw_watchdog.log`, section 8 |
| Asking Gabriel through the asker | 7 hops | question file to phone to answer file in about 5 min (AUD-1) | lead's stage-2 record |

The 369 s cold build was measured on a quieter PC than a08's 827 s; the two are not comparable.

## 6. Best practice (area 10)

| Advice | Source | Applied / rejected | Why |
|---|---|---|---|
| Code workflow where the path is known | Building effective agents, https://www.anthropic.com/engineering/building-effective-agents | Kept | run2 already is one |
| One continuous session instead of fresh resets | Harness design for long-running apps, https://www.anthropic.com/engineering/harness-design-long-running-apps | Applied (resume on rework) | 26 % of passes were handovers, 12.9 min each to re-orient |
| Remove one harness part at a time and measure | same | Applied (audit tiers as a logged trial) | UI audits caught 4 in 145 |
| Near-perfect verifier, terse greppable test output, a fast sample | Building a C compiler, https://www.anthropic.com/engineering/building-c-compiler | Applied (terse output, budget hook); sample option not built | Tests are 38 % of builder wall |
| Timing under contention is noise | Infrastructure noise, https://www.anthropic.com/engineering/infrastructure-noise | Applied (perf tests idle/nightly) | 27 load-sensitive events |
| Small always-loaded layer, context loaded just in time | Components of agent memory, https://www.anthropic.com/engineering/components-of-agent-memory ; Effective context engineering, https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | Applied (6 KB rulebook, injected lock lines, 4 memory notes) | Lock read by a third of sessions |
| Actionable errors, truncation, concise/detailed option | Writing tools for agents, https://www.anthropic.com/engineering/writing-tools-for-agents | Applied (P-G) | 10.8 % failed scripts, 189 near-copy retries |
| Run code by path, filter data in the execution environment | Code execution with MCP, https://www.anthropic.com/engineering/code-execution-with-mcp | Applied (script by path, output cap) | Inline scripts of 100-180k characters per CAD session |
| Brief with objective, format, tools, boundaries | Multi-agent research system, https://www.anthropic.com/engineering/multi-agent-research-system | Kept, plus one brief skeleton | 20 of 165 coordinator subagents ran over 1 h |
| Multi-agent fits poorly on coupled sequential work | same | 4 slots kept, no extra parallelism | End of run was one chain |
| Never-bend rules in hooks; trim verbose output | Best practices, https://code.claude.com/docs/en/best-practices | Applied (protected paths, pytest budget) | Prose test rule had no effect |
| Cheaper model or lower effort for scoped work | Manage costs, https://code.claude.com/docs/en/costs ; Model configuration, https://code.claude.com/docs/en/model-config | Rejected; medium effort kept | Model is 15 % of builder wall; rework costs wall time |
| Stable prefix; set the 1 h TTL; watch the hit rate | Prompt caching, https://code.claude.com/docs/en/prompt-caching ; https://platform.claude.com/docs/en/build-with-claude/prompt-caching | Applied (TTL explicit); prefix redesign rejected | Hit rate already 94-99 % |
| Never switch model mid-session | Prompt caching is everything, https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/ | Applied (no switch on resume) | Whole cache rebuilt otherwise |
| Built-in worktrees and subagents | Subagents, https://code.claude.com/docs/en/sub-agents | Rejected for workers | Fresh checkouts lose warm twin caches |
| Workflow scripts | Dynamic workflows, https://code.claude.com/docs/en/workflows | Rejected | No mid-run input, no shell, ends with its session |
| Instrument the harness; evals from real cases | Demystifying evals, https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents | Applied lightly (scorecard); replay eval rejected | Cost does not fit a hobby project |
| Separate log, harness and sandbox; revisit assumptions per model | Managed Agents, https://www.anthropic.com/engineering/managed-agents | Noted, no change | run2 already keeps state on disk |
| Most multi-agent failures are system design | Cemri et al., https://arxiv.org/abs/2503.13657v3 | Applied as a lens | Structural fixes preferred over prompt text |

## 7. Rules ledger and the 7075 value

39 numeric rules were traced to their origin (`docs/audit_next_run/` rules ledger). Recounted from its table, one verdict per row (#3 is a real limit judged at the wrong load case, counted there):

| Verdict | n |
|---|---|
| real limit | 14 |
| real limit, wrong load case | 3 (#1 pull floor, #3 self-hold, #28 dry fire) |
| guideline | 18 |
| revise | 2 (#18 jar-off, #24 one 7075 allowable) |
| cut | 1 (#7 tooth thickness) |
| open, source needed | 1 (#16 TPU strain) |

The ledger's own summary line gives 16 guidelines and an origin split that counts mixed rows twice; the table above is the row-by-row count. By origin, the largest group is 15 rules that were an agent's choice with no stated basis; 11 are Gabriel's own decisions.

**Changed by the lead:** the 0.2 mm clearance is a guideline for moving outlines in the side view (designed running fits such as the sear between plates, 0.05-0.08 mm a side, are not flagged); cocking balance 1.5 is a guideline (it fails safe; the bench measures it); pull floor, self-hold and creep are judged at the real latched band 331-408 N, the conservative direction for both; 517 N is the "legacy target", not nominal; the 15 real limits keep their number with their source cited (`run2/lock/0_rules_and_sources.md`).

**Still Gabriel's:** the pull value and the dry-fire cord stiffness (section 11).

### 7.1 One value for 7075-T6 (be6fa656, `docs/audit_next_run/material_7075.md`)

Gabriel: "pick a realistic value and stick to it for the whole build"; "let's assume all our 7075-T6 is okay and go from there". A part that needs more can be cut from stock from a more reputable supplier. He judges each plate himself when he deburrs it, so no incoming-check procedure.

| | Value | Why |
|---|---|---|
| Yield | **460 MPa** | Standard minimum for 6-50 mm plate (datasheet citing EN 485, ASTM B209, GB/T 3880): what "the stock is okay" guarantees |
| Fatigue at 25,000 cycles | **338 MPa** | 369.8 × 460 / 503; fatigue follows yield (Benedetti et al. 2021) |
| Not 503 | | a typical handbook value, not a minimum |
| Not 430 | | the research pass proposed it with a check on every plate, because nothing published measures marketplace stock; the lead followed Gabriel's assumption instead |

At 460 / 338 four parts are over the 0.85 target: the cam (fatigue 0.95, plus its dry-fire case, waiting for the load decision), PlateSliderV3_M's r0.75 window corner (fatigue 0.95; task PLATE-R075-CHECK), the release-block contact (0.853, at the line) and the Tensioner (stale geometry; task TENSIONER-RESOLVE). All four were already at or over the target with the old values: **no part moves from pass to fail.** Plate fields wrongly judged as 6061 at 276 MPa get easier. One queue task, ALLOWABLE-7075, applies the value.

## 8. SolidWorks fluency

Gabriel (12-21): the agent-SolidWorks interface is "one of the long term process I'm most betting on, with a goal of constantly improving it until claude agents are completely fluent in SW".

**Baseline** (a07, 5,457 MCP calls in 161 worker sessions): 10.8 % of 4,590 scripts failed; 189 failures were followed by a near-copy retry; median 60 calls per CAD task (p90 162). Top causes: wrong API name 26 %, script bugs 23 %, dialog refusals 10 %. Toolbox helpers went from 7 % to 61 % of scripts the day after they were introduced (12-03 → 12-04); no end-of-run share was measured.

**What the upgrade adds** (GG-SolidWorks-MCP, merged fa940f3 and pushed):

| Addition | Effect |
|---|---|
| Result envelope with `isError` | The orchestrator and the Winder bridge can see a failure |
| Hint table | 82 % of the 495 logged failures get a specific class or helper (replay of the log) |
| Helper library | Component lookup, mass and volume, dimensions, bodies, sweeps with guaranteed restore, mates, interference, clearance, reload |
| Write guard and read-only mode | Edits refused where not allowed; Winder runs read-only |
| Script by path, output cap, `sw_tree` summary, 290 s default wait | Fewer and smaller turns |
| Call log plus `tools/fluency_report.py` | Failure classes, retries and calls per task, each run |
| Skill text | Merged into Gabriel's own skill file (2,449 → 2,511 words), pushed (1b66408) |

**Three crashes, cause not found.** During the live checks SolidWorks hard-crashed three times in about 11 interference sessions, with either interference API; the same calls passed 8 times. The dirty flag and read-only opening were ruled out (the MCP check's crash notes). **Decision:** the upgrade went live, because the crashing calls are SolidWorks' own API, reachable from the old server too; `interference()` is documented (save first, `clearance()` for go/no-go, interference last); the watchdog covers a crash; follow-up task SW-INTERFERENCE-CRASH.

**Watchdog, measured:** restart in 42 s; second crash: no SolidWorks process after 240 s, started by hand, then fixed (one start retry, 172f1224); third: 25 s.

**Improvement loop:** each run closes with a step that runs `fluency_report.py`, turns the top causes into hints, helpers or skill lines, and pushes them to the MCP repo. Workers say in their result block when they wrote a helper twice.

**Pilot numbers:** one CAD task (PLATE-R075-CHECK, read-only): 23 calls, 15 scripts, 3 failed (20 %, too few to compare), all 3 with a specific hint and retried; helpers in 40 % of scripts; every call tagged with the task id.

## 9. Worked example: TRIG-INSERT (12-21)

| What happened | Cost | Change that removes it |
|---|---|---|
| The queue entry named two test files that do not exist (they were functions in other files). Found at the pre-audit test step, 4 h 40 min after queueing. | About 30 min (13:44-14:11), plus a rework | P-A: `tests_missing` lint at queueing and dispatch; `land.py` refuses such a queue (5334d877) |
| The test step re-ran on the path error and reported "failed twice". | One wasted run | P-B: pytest exit 4/5 = a queue-error card to the coordinator, no rerun, no rework (c288eb4b) |
| The audit confirmed the engineering but returned REWORK for one misworded recorded fact (a rest-floor angle quoted instead of the peak against the stop). | New builder session, ~15 min of tests, a second audit | P-C/P-J: the auditor fixes text itself and passes: fact or handoff wording, comment, label, a doc number copying a computed one (e2425a5b, 9bb9fe52). It cannot fix a task's test list (run2/ is protected; the live queue is main's copy): that stays a queue-error card |
| The 180-min session ceiling killed a browser test that takes 14 min alone; the next session re-ran tests already passed. | One test run plus re-runs | P-C: the hook refuses a test that would run into the ceiling; the resume message lists tests already passed on this commit (e2425a5b) |
| The trigger's sim outline was 0.8 mm off the CAD, found by Gabriel. | The task itself | P-H: `cad_outline.py`, outlines from CAD export tested within 0.05 mm (5d622675) |

## 10. Left alone, and why

| Item | Why |
|---|---|
| No rewrite of run2.py onto Workflow, the Agent SDK or built-in worktrees | They lose state across restarts, warm caches, the SolidWorks lock and live queue reloads (a10, a12) |
| Four worker slots kept | 4 sessions were alive only 8 of 304 h (a09); two slots would cut throughput if test waits do not fall |
| Builders and auditors on the same model | A cheaper auditor saves about $50-75 a run; not worth a quality risk |
| No fixed review windows for Gabriel | He taps an answer in 0.7 min median; the delay was ours |
| Full suite not run before the landings | Its last pass took 643 min with 118 of 148 files left; the baseline was TRIG-INSERT's affected merge (92 files green) and the full suite runs once on the nightly path |
| d3d11 vs SwiftShader comparison | Not run; look-locked tests stay on SwiftShader |
| Nightly browser tests on Winder | Not tried: needs pytest, the twin packages and a checkout there; nightly runs on this PC when idle |
| Cause of the interference crash | Not found (section 8); follow-up queued |
| Machine name and user-profile paths already in the public repo (CLAUDE.md, AGENTS.md, log strings) | Pre-existing; the lead decided a small cleanup of current files later, no history rewrite |
| User-level Claude config | Not edited (the app rewrites it, and it is outside the PX2 folders); MCP settings go through the worker session environment instead |
| The app-synced copy of the SolidWorks skill | The lead cannot update it; Gabriel re-syncs it |
| Auditor fixing a test list | Not possible (protected path); earlier wording told to Gabriel corrected here |
| Unused agy backend in run2.py | Not removed in this audit |
| RAM purchase (16 → 32 GB) and an antivirus exclusion for the work folder | Money and a security setting: open options for Gabriel; RAM gain estimate 3-8 h (a09), exclusion unmeasured |
| Thresholds, pinned FE values, the 1.15 perf ratio, the twin's look | Unchanged |

## 11. Gabriel's rulings and open questions

**His rulings of 12-21, in his words** (questions asked as multiple choice give the option he picked):

| Subject | Ruling |
|---|---|
| Numeric rules | "Any rules like 15N floor, 0.2mm moving part rule and things like that, I'm expecting you to sort out instead of taking for granted" (rules ledger; now in the lock's rules table and COORDINATOR.md) |
| Memory | "if we go against anthropic recommandation why not change? Do we really know better?" (memory consolidated) |
| Old rules | "Anything from 12-06 is obsolete" |
| Push | "Yes, both repos": the run pushes its merges to PX2 and its SolidWorks tool changes to GG-SolidWorks-MCP; anything else still needs his OK |
| Winder Python | "Yes, install it": Python 3.12 and solver packages in their own folder on Winder |
| Decide or ask | "The questions you've been sending me are all within your authority. I pretty much come in for artistic direction or the big crossbow numbers" |
| Asker | "Use the PX2-Asker session to ask questions so you don't have to wait for my input" |
| Next run | "When we start the run again we won't count the 251 tasks in the dashboard" (Run 4, `run2.py new-run`) |
| Reboot | "Before we start the run again, I'll reboot my PC when everything is ready" |
| 7075 | Section 7.1 |
| SolidWorks interface | Section 8 |
| Dashboard, design target, precision, 12-08 line, perf tests, Winder read-only lane | Answered yes on 12-21 morning: step and usual range instead of ETA; Time block removed; header trimmed; u ≤ 0.85 target, cam keeps 1.3, u < 1 the test fail line; two meshes from u ≥ 0.6; 12-08 "no resize" retired; perf tests idle/nightly with 1.15 kept; Winder SolidWorks for read-only checks only |
| Stop hook line in local settings | "Yes, change the line" (AUD-1, first question through the asker) |

**Still waiting on him** (big crossbow numbers):

| Question | When |
|---|---|
| Over-travel trim: about 0.13 mm off the over-travel flank of both triggers (margin 0.74° nominal vs 1.06° worst case) | Run start: not asked: its task was not in the pilot queue |
| Trigger pull value at the real force: 15 N target with 10 N hard minimum, or 15 N hard | After TRIG-REAL-LOAD: answered 12-21: 10 N hard minimum, 15 N target ("Yes if 10N is reasonable, I have no idea what a normal trigger pull force is"; 10 N = 2.25 lb, the light end of published crossbow triggers). Simulated worst case 10.0 N: on the minimum, no margin |
| Dry-fire load case: cord stiffness EA 1,200 kN, or the top of the real band (272 kN) times a sourced allowance | After the dry-fire tasks: not asked: needs the two dry-fire studies first. TENSIONER-RESOLVE shows why it matters (root corner 0.76-1.02 of yield at the estimated true peak, sharp CAD edge) |

## 12. Pilot against the baseline

Four pilot tasks, one of each kind (one more than the brief's 2-3): TENSIONER-RESOLVE (numerical), PLAY-CUSHIONS (twin/UI, automatic audit tier), PLATE-R075-CHECK (SolidWorks read-only), TRIG-REAL-LOAD (numerical). They run as the first tasks of Run 4, after the selftest and Gabriel's reboot, with a coordinator started cold from the new files. Measured with the audit's baseline script and the new run scorecard.

| Metric | Baseline | Pilot |
|---|---|---|
| Selftest (full, 125 cases) | T49 and T50 already failed on the pre-audit main | 122 of 125 on 1227952b; T49, T50, T57 fixed in d7b9ce2b and re-run with 26 neighbouring cases: all pass. The full 125 were not re-run after that one-line fix |
| Merge, `Merging` to merged, median / p90 (min) | 37 / 173 | 5.4 / 14.2 (0.6, 0.7, 10.2, 14.2; three were docs-and-data merges on the light path) |
| Merge-time targeted re-runs skipped | 0 | 0 of 4: every merge adds an audit note under ops/ and every task lists the line-endings test, and either one blocked the rule. Fixed in 6150eb8d; replayed on the pilot's merges, 1 of 4 would skip. Twin-wide tests still run again (their code walks docs/): follow-up |
| Builder test share of wall | 38 % | 10 % (1,122 s of 11,093 s builder time) |
| Tasks with more than one builder session | 62 % | 50 % (2 of 4, one rework each; both reworks got a cold session in another worktree, 0 resumed: dispatch fault, open) |
| First-pass rate | 27 % | 50 % (2 of 4) |
| Audits skipped by tier | 0 | 0 of 5 audits; PLAY-CUSHIONS, expected on the automatic tier, got a full audit (98 s; cause not checked) |
| Main red | 156.6 h in 17 periods | 0 periods in 2 h, but "green" did not cover the slow tests: one had been failing since before the pilot (fixed by PLAY-CUSHIONS), and the post-merge slow run only started at 19:26 after a memory-heavy task ended |
| SolidWorks script failure rate | 10.8 % | 20 % (3 of 15 scripts, one task) |
| SolidWorks calls per CAD task | 60 median | 23 (one task) |
| Start-up reading per session | about 10k tokens | not measured the same way: the first request of each of the 11 sessions carried about 50k tokens, system prompt and tools included |
| Worker cost per task, median (USD) | 8.9 | 6.2 (3.9, 5.3, 7.0, 9.1; total 25.3) |
| Coordinator side per day (USD) | about 115 (estimate) | about 3.5 for the 2 h pilot at list price (about 42 a day at that pace; estimate, 7.5 M cached tokens read) |
| Questions reaching Gabriel | 10 escalations in 4 days (12-18..21) | 1 (trigger pull), answered in minutes; asked in the coordinator's session, since then through the asker only (`run2.py ask`) |
| Idle slot time with no logged cause | 97 % | not computed on 4 tasks; every idle line now names its cause ("nothing left to start") |

**What the pilot must show:**
- The smoke step stays under about 600 s on a UI or toy merge.
- A background chunk gives way to a merge.
- A post-merge red names the merge that caused it.
- "Twin pre-warm skipped" on data-only checks.
- The nightly full run runs once on an idle PC.
- A wrong test path gives a queue-error card, not a rework.
- The SolidWorks call log shows the task id as its session tag (proof the environment reaches the MCP server).
- The read-only lane runs on Winder, or the task falls back to this PC when Winder is down.
- The coordinator, started cold from the new COORDINATOR.md and skill, breaks no rule an archived memory note covered.

**What it showed (Run 4, 12-21 17:29 to 19:26, main 2af0a04c):**

| Expected | Seen |
|---|---|
| Smoke step under about 600 s | Yes: 405 s on PLAY-CUSHIONS (1 test) |
| A background chunk gives way | Yes, after 4 s; it then stayed paused for 2 h behind one memory-heavy task, with no log line saying so |
| A post-merge red names its merge | Not exercised: no red. The slow tests of PLAY-CUSHIONS (49 files) were queued on its commit |
| Pre-warm skipped on data-only checks | Not seen: the pre-warm ran after each merge (6 to 34 s) |
| Nightly run once on an idle PC | Due at 01:07, after this report |
| Queue-error card for a wrong test path | Not exercised |
| SolidWorks log carries the task id | Yes, 23 of 23 calls |
| Read-only lane on Winder | Partly: the audit was dispatched "SolidWorks on Winder, read-only" and made no SolidWorks call; the build used this PC |
| Cold coordinator breaks no archived rule | None found. It asked one question in its own session; Gabriel then ruled that all questions go through the asker |

**Faults the pilot found:**

| Fault | State |
|---|---|
| The run could not load its SolidWorks watchdog (dataclass module not registered before load) | Fixed, 973c3dc2, with a test that loads every coord module |
| No route for a question from a task that is not parked | Fixed, 92fdfed6 (`run2.py ask`) |
| The targeted-test skip at merge could never fire | Partly fixed, 6150eb8d (see the table) |
| `coord.py up` gave no warning for a dead Winder runner | Open |
| A rework goes to the first free worktree, not the one holding its session (2 of 2 cold) | Open |
| "Main green" does not say which tests it covers; slow tests pause silently behind a heavy task | Open |
| A spec's "stop and park above u 0.85" was not enforced: TENSIONER-RESOLVE ended ready at 0.76-1.02 | Open |
| The auditor skipped the full suite before landing; a slow test broken by Run 3's last merge stayed hidden about 3 h | Covered from now on by the post-merge slow run; first full cycle at 01:07 |

Dashboard changes asked by Gabriel during the pilot (clay-orange accent, red only for what needs him, a twin-server Start/Kill row in Status) are installed in `C:\PX2work\dashboard`, outside the repo.
