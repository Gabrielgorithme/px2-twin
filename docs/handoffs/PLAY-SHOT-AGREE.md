# PLAY-SHOT-AGREE: the timeline was off, not Play; its shot and latch samples now show the sims' own numbers

## Result (sessions 1 and 2, 2026-12-24)
Status: ready; one targeted test is red on main too (below). All values simulated on assumed inputs (p2_sized, 250 gr, EA 222.5 kN).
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
- **`test_toy_loads.py`: 9 passed** on 590c581b (run by the coordinator; it was red on main at sample 261).
- **Still red, on main too with the same number:** `test_toy_shot.py::test_every_break_shoots_or_says_why` (`string_mm`
  -0.498, wants 1.0; main's run by the coordinator, who is fixing it there). Nothing here touches it or `CLEAR_DEG`.
- **Nothing collides there:** at 9.0 deg the 250 gr string passes 14.7 mm above the carriage. The check compares only
  front-to-back positions, and no lever angle can meet it (table below).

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

**The red clearance test** reads only Play's shot packs, the CAD meshes and `CLEAR_DEG`; the branch changes none of them (all
52 packs equal to its base commit's). The 250 gr string swings forward 9.09 mm before DRYFIRE-SIGN, 15.23 after it, 18.46
(at 67.6 ms) after SHOT-SEAM. Session 2 measured it on the page with the test's own script, simulated on the drawn CAD meshes.
"Behind" is front to back; "above" is the test's dry-fire height formula, string surface to carriage where they overlap:

| Bolt | Behind the carriage's front, lever 7.01 deg | Same, 9.0 deg | Above the carriage, 9.0 deg |
|---|---|---|---|
| 154 gr | -0.97 mm | -1.66 mm | 13.9 mm |
| 190 gr | 0.56 mm | -0.14 mm | 15.0 mm |
| 250 gr | 0.20 mm | -0.50 mm | 14.7 mm |
| 400 gr | 6.25 mm | 5.55 mm | no overlap |

| Tests | Result |
|---|---|
| `web/3d/test_toy_accuracy.py` | 4 passed |
| `tests/test_twin_ring.py` (two new cases) | 11 passed |
| `twin/test_timeline_gaps.py`, `web/3d/test_twin_honest.py` | 11 and 12 passed |
| `tests/test_twin_motion_check.py`, `tests/test_line_endings.py` | 14 and 4 passed |
| `web/3d/test_toy_shot.py` | 4 passed, 1 failed (above; fails on main too) |
| `web/3d/test_toy_loads.py` (coordinator, on 590c581b) | 9 passed |

Session 1: about 21 min of tests by their own times, 31 by the hook's count (limit 25). Session 2: no pytest, two 1 min page measurements.

## Decisions
- 2026-12-24 Decided: move the samples to stored states; alternatives: store the shot every 10 us (larger answers, still a
  line between records), exception rows; why: exact, and the number of samples hardly changes (369 to 367).
- 2026-12-24 Decided: only the shot and `latch/close`; why: no other segment shows a difference from this cause.
- 2026-12-24 Decided: the red clearance test and `CLEAR_DEG` are left as they are; why: the coordinator fixes it on main, and
  a lower lever limit cannot make it pass.

## Next steps
None in this task. For the fix on main (proposed): judge a bolt's string by its height over the carriage, as the test does for a
dry fire since DRYFIRE-RING, same 1.0 mm; and correct `mode.js`'s comment on `CLEAR_DEG` ("stays 8 mm behind it").
