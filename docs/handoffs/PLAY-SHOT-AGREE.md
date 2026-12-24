# PLAY-SHOT-AGREE: the timeline was off, not Play; its shot and latch samples now show the sims' own numbers

## Result (session 1, 2026-12-24)
Status: ready, with one other test red (below). All values simulated on assumed inputs (p2_sized, 250 gr, EA 222.5 kN).
- **Cause:** the timeline's evenly spaced samples fell between two stored states of the sims and were read on a straight
  line between them (50 us apart in the shot, 200 us in the ring-down, up to 0.15 mm of travel where the latch closes).
  Where a force or angle turns quickly, the line cuts the corner. Play was within 0.21 N and 0.005 m/s of the solver.
- **Fix:** in the shot, the ring-down and `latch/close` each such sample moves to the nearest stored state
  (`cycle_adapters._on_stored_states`), by at most half a step. No sim, load, limit or tolerance changed.
- **Also closed, asked by the coordinator:** nut 0.166 deg (sample 103) and trigger 0.062 deg (117) in `latch/close`. Same
  cause; neither side used the old nut stop. `latch_contact` is untouched.
- **Exception table:** nothing added. E2 and E9 had this cause and no difference uses them any more, so they are out
  (the test fails on unused rows; the coordinator agreed).
- `test_play_accuracy` passes: 259 samples, 16888 values.
- **Still red: `test_toy_shot.py::test_every_break_shoots_or_says_why`, not from this branch by the evidence below.** With
  the lever at 9.0 deg (Play's limit for shooting) the string's farthest forward swing overlaps the carriage by 0.50 mm;
  the test wants 1.0 mm clear. Not confirmed by a run on main: the test budget was used up.
- **Not run on the fix:** `test_toy_loads.py::test_play_arrows_and_the_bolt_sliding_in` (red on main from sample 261, named
  by the coordinator; the hook refused more tests). Its two forces are the ring-down rows below.

## Numbers
Old = before the fix. New samples sit at a slightly different instant, so each is beside the solver at its own instant.
The solver at the old instants is its every step (0.5 us, ring-down 5 us); at the new ones, its stored record.

| Value | Old instant | Timeline | Play | Solver | New instant | Timeline | Play | Solver |
|---|---|---|---|---|---|---|---|---|
| `Ts_N`, launch (N) | 4.4094 ms | 162.62 | 161.52 | 161.73 | 4.4000 ms | 162.90 | 162.90 | 162.90 |
| `v_nock_mps`, after_shot (m/s) | 8.4708 ms | 32.285 | 32.445 | 32.447 | 8.4500 ms | 34.431 | 34.431 | 34.431 |
| `Tp_N`, ring_down (N) | 18.3079 ms | 130.85 | 128.42 | 128.34 | 18.3265 ms | 135.95 | 136.05 | 135.95 |
| `Ts_N`, ring_down (N) | 18.3079 ms | 299.87 | 295.65 | 295.46 | 18.3265 ms | 311.58 | 311.80 | 311.58 |

| Latch closing | Old: line against Play's table | New: at the frame |
|---|---|---|
| Nut, sample 103 | 0.166 deg | 0.0001 deg |
| Trigger, sample 117 | 0.062 deg | 0.0004 deg |
| Sear / trigger, old E2 sizes | 0.094 / 2.39 deg | under 0.001 deg |

Over the whole shot (158 samples, to 162 ms) Play and timeline now differ by at most 0.29 N (`Tp`), 0.64 N (`Ts`), 0.009 m/s.

**What turned it red** (rebuilt from the packs cached on 12-23 and 12-24). The flaw is older than SHOT-SEAM:

| | Before DRYFIRE-SIGN | After it | After SHOT-SEAM |
|---|---|---|---|
| `Ts` at 4.41 ms, timeline minus Play | 1.10 N | 1.10 N | 1.10 N |
| Largest `Ts`, 0.1 % of it is the bound | 1104 N | 1060 N | 1061 N |
| `v_nock` at 8.47 ms | -0.07 m/s | -0.16 m/s | -0.16 m/s |
| Ring-down sample lands at | 16.7 ms | 20.3 ms, past the 20 ms compared | 18.3 ms, where the string snaps taut |

**The red clearance test** reads only Play's shot packs, the CAD meshes and `CLEAR_DEG`. The branch changes none of them: all
52 packs of its base commit and of this branch are equal (series and bow table). The 250 gr string swings forward 9.09 mm
before DRYFIRE-SIGN, 15.23 mm after it, 18.46 mm (at 67.6 ms) after SHOT-SEAM.

| Tests | Result |
|---|---|
| `web/3d/test_toy_accuracy.py` | 4 passed |
| `tests/test_twin_ring.py` (two new cases) | 11 passed |
| `twin/test_timeline_gaps.py`, `web/3d/test_twin_honest.py` | 11 and 12 passed |
| `tests/test_twin_motion_check.py`, `tests/test_line_endings.py` | 14 and 4 passed |
| `web/3d/test_toy_shot.py` | 4 passed, 1 failed (above) |

About 21 min of tests by their own times, 31 by the hook's count (limit 25).

## Decisions
- 2026-12-24 Decided: move the samples to stored states; alternatives: store the shot every 10 us (larger answers, still a
  line between records), exception rows; why: exact, and the number of samples hardly changes (369 to 367).
- 2026-12-24 Decided: only the shot and `latch/close`; why: no other segment shows a difference from this cause.
- 2026-12-24 Decided: the red clearance test is left as it is; alternative: lower `CLEAR_DEG`; why: the test shoots at 8.5 deg,
  so there is little room, and it changes when Play lets a shot go. It is a separate question.

## Next steps
None in this task. To do elsewhere: run `test_play_arrows_and_the_bolt_sliding_in` on this branch, and queue a task for the
string's room over the carriage at `CLEAR_DEG`.
