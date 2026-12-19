# PERF-LEVER: the toy lever frame-time check made steady under load, its TEMPORARY exemption removed

`px2_twin/web/3d/test_toy_lever.py::test_play_lever` asserts again `phys["msPerFrame"] <= PHYS_MS_TARGET` (0.2 ms,
unchanged). No TEMPORARY PERF-LEVER label is left (the comment, the `phys_ms_check` report key and the "not asserted"
print are gone). The test is neither skipped nor marked flaky.

**For the coordinator:** the 12-18 bullet "TOY-LEVER frame-time exemption" in `run2/DESIGN_LOCK.md` (line 257) is out of
date once this merges (run2/ is read-only to me).

## 1. Distribution on main (old rule: best of 3 batches of 600 frames, straight after the reset)

Measured on 12-18 on this PC (i7-10750H, 6 cores / 12 threads, SwiftShader Edge). "Load" is the whole-PC CPU over 1 s
just before the run, and the busy processes at that moment.

The real test on main (`65f950d4`, exempted code):

| time | load | msPerFrame | its 3 batches (ms/frame) |
|---|---|---|---|
| 17:25 | 45 %; merge-suite pytest (`test_toy_pack`), a `fake_toy_bake` latch bake, `kin.py` at 100 % each; browser lock waited 115 s | **0.347** (over) | 0.347 / 0.450 / 0.670 |
| 17:38 | 29 %, rising; `study.py 300`, a server baking a toy pack, a `TwinService` pre-warm at 100 % each | **0.179** | 0.245 / 0.192 / 0.179 |

I stopped after two real runs: each one held the shared browser for 394-532 s. The same timing JS, in the same page,
after the same test sections (T-port, core vs pure, held, frames, drag: `scratch/perf_lever/harness3.py`,
`harness4.py`), gave 18 more old-rule values with the load recorded at each one:

| load | old-rule msPerFrame (n) |
|---|---|
| 99-100 % (FE `jcalc` x3 + `study.py`, or bakes + merge suite) | 0.163, 0.192 (2) |
| 64-91 % (FE studies, toy bake, merge suite, run2 orchestrator) | 0.076-0.110 (9) |
| 8-50 % | 0.059-0.075 (7) |

Plus 15 rounds on a fresh page (`harness.py`, 11-66 % CPU): 0.032-0.093 ms (median 0.045).

**Cause: interference, not a slowdown of `core.step`.** Three findings:
- The step is fast. On a quiet page it costs 0.03-0.07 ms per held frame (333 substeps, about 100-200 ns each), 3-6x
  under the target. The test's earlier sections (T-port, pure steps on other state objects, the frame loop, the drag)
  do not slow it: 0.04-0.06 ms after each of them (`harness2.py`, stages read one by one).
- Cost scales with the work: 2n substeps per frame cost 2.0-2.1x, and 1.25n cost 1.2-1.3x (`probe.py`).
- The old rule had two weaknesses, and the load magnified both. (a) Three 0.1 s batches seldom contain a quiet slice
  while other processes take the cores; contention with a sibling hyperthread slows the whole batch. (b) It timed
  straight after `reset('half_draw')`, when the reset's aftermath is still running: re-optimisation, and the page
  redrawing the new pose through its own SwiftShader GPU process. That process used about 2600 s of CPU in 12 min
  during one harness. The first batch shows it (0.45-0.84 ms in test logs). A rule that also timed straight after
  each reset (my first version, below) read 0.10-0.15 ms even at 8-18 % CPU, against 0.06-0.07 for the same code
  timed later.

No real slowdown was found, so there is no code fix and no before/after for `core.step`.

## 2. What changed in the test (diff summary)

- New module constants `PHYS_SETTLE_S, PHYS_ROUNDS, PHYS_BATCHES, PHYS_FRAMES, PHYS_TICK_MS = 2.0, 3, 40, 60, 0.1`,
  JS blocks `PHYS_PREP` / `PHYS_JS`, and `_phys_ms()` (the rule), with the reason in a comment.
- Rule, fixed before the final runs. `PHYS_PREP` pauses the page's clock, resets to the half-draw hold (still, w = 0)
  and steps one untimed 60-frame warm-up batch. After 2 s, three calls of `PHYS_JS` each time 40 batches of 60 held
  frames (7200 timed frames in all). Then `msPerFrame = (fastest batch + 0.1 ms timer tick) / 60`. The headless page
  timer is coarsened to 0.1 ms, so the tick is added to make the coarsening read high, never low (+0.0017 ms per frame).
- Same quantity as before: the core's own `step(n)` for one held 60 Hz frame, best batch. Same 0.2 ms target. The
  report keeps `frames.batch` (with per-round best, median batch, batch count) and `frames.phys_ms_target`.
- `assert phys["msPerFrame"] <= PHYS_MS_TARGET, phys` is back. The TEMPORARY comment, `phys_ms_check` and the
  "TEMPORARY not asserted" print are removed.

## 3. The new rule under load, and the injected slowdowns

`scratch/perf_lever/harness5.py` imports the test module and runs its own `PHYS_PREP`, `PHYS_JS` and `_phys_ms`. Before
the rounds it runs the test's sections in the test's order. Then 11 rounds, 18:32-18:36, while two `toy_bake`
processes, 2-3 servers baking or pre-warming, the run2 orchestrator and a Chrome ran (CPU 26-99 %):

| round | CPU | new rule (ms/frame) | 25 % slower step | 6x step |
|---|---|---|---|---|
| r0 | 99 % | 0.110 | 0.138 | 0.323 |
| r1 | 26 % | 0.053 | 0.060 | 0.297 |
| r2 | 33 % | 0.062 | 0.082 | 0.390 |
| r3 | 44 % | 0.068 | 0.080 | 0.410 |
| r4 | 56 % | 0.095 | 0.093 | 0.393 |
| r5 | 61 % | 0.072 | 0.092 | 0.378 |
| r6 | 81 % | 0.087 | 0.085 | 0.362 |
| r7 | 35 % | 0.058 | 0.077 | 0.390 |
| r8 | 68 % | 0.088 | 0.125 | 0.528 |
| r9 | 52 % | 0.078 | 0.080 | 0.355 |
| r10 | 70 % | 0.080 | 0.083 | 0.410 |

- **11 of 11 within 0.2 ms**; worst 0.110 ms at 99 % CPU (margin 45 %). Six earlier rounds of the same rule
  (`harness4.py`, 18:22-18:24, 32-100 % CPU): 0.055-0.122 ms.
- **25 % slower step** (every `t.core.step(n)` in a scratch copy of the blocks becomes `step(round(1.25 n))`): it reads
  higher than the plain step in 9 of 11 rounds, median ratio 1.17. So the rule resolves a 25 % change against this
  noise most of the time. It does **not** fail the 0.2 ms check, and honestly cannot: the step costs 0.05-0.11 ms under
  load, and 1.25x that is 0.07-0.14 ms, still within the target. Making a 25 % slowdown fail would mean a lower target,
  which acceptance forbids. See Decision 3.
- **A step over the target fails every time.** The 6x step (when quiet about 0.25-0.3 ms, i.e. about 1.25-1.5x the
  0.2 ms target) read 0.297-0.528 ms: 11 of 11 fail, at 26 % CPU as at 99 %.

## Decisions

1. **The best of many short batches, after a settle, instead of the best of three long batches.** Alternatives: the
   median of batches (it rises with load: median batch 0.065-0.167 ms here, close to 0.2 at full load); a "really
   alone" rerun (cannot be had: other agents hold the browser 300-500 s at a time, and their FE and bakes do not take
   the lock); a Web Worker or an isolated page (more code; the GPU-process and sibling-core contention would remain).
   Why this one: other processes can only add time to a batch, so the fastest of 120 batches of about 3-6 ms is the
   uncontended cost, the same quantity the old best-of-3 estimated. The spec names this option first.
2. **A 2 s settle after the reset, and no gaps between the timed calls.** My first version (committed in `dac01e39`,
   replaced in the next commit) reset before each of three rounds, 1 s apart. It read 0.10-0.15 ms in all 12 rounds,
   even at 8 % CPU, while the old rule and the 25 %-heavier variant read 0.06-0.07 in the same rounds. Timing straight
   after a reset measures the reset's aftermath, not the step. So: reset once, warm up, settle 2 s, then time.
3. **"An injected 25 % step slowdown still fails" read as "a step slowed beyond the target fails".** The acceptance
   line assumed the step sat near 0.16-0.19 ms, the loaded readings. The uncontended cost is 0.05-0.11 ms, so a 25 %
   slowdown stays within 0.2 ms, and the check passing it is correct. What I show instead: the rule sees the 25 %
   change (9 of 11 rounds, ratio 1.17), and a step slowed past the target (6x) fails 11 of 11. PHYS_MS_TARGET is
   unchanged. If Gabriel wants a 25 % regression to fail, that needs a separate regression baseline (for example the
   ratio to a reference step timed in the same call), not a different 0.2 ms; see ideas.

## Tests

- `tests/test_line_endings.py`: 4 passed.
- `px2_twin/web/3d/test_toy_lever.py` (complete file, final code, 18:38-18:45, PC busy: another agent's toy test had
  queued 838 s for the browser): 3 passed, exit 0. `test_play_lever` measured 0.128 ms per held frame (per-round best
  0.135 / 0.127 / 0.130, median batch 0.160), within 0.2 ms with 36 % margin.

Scratch evidence, not committed (git-ignored `scratch/perf_lever/`): `rounds.jsonl` (harness.py), `stages.jsonl`
(harness2.py), `h3.jsonl`, `h4.jsonl`, `h5.jsonl` (per round: every batch, the load and the top processes),
`main_runs.log` (the two real test runs on main).
