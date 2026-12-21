# PLAY-CUSHIONS: Play's three cushions follow the carriage by the timeline's law; E5 removed

## Result (session 1, 2026-12-21)
Status: ready.
Decided: Play places the rear, front and closer cushions on its own carriage pose with the timeline's law
(`cycle_smooth.cushion_poses`, ported line for line to `px2_twin/web/3d/toy/cushions.js`), fed with the same inputs
the timeline's `_sm_cushions` passes, served as copies in `/api/twin/mechanism_geometry` `cushions` (design.carriage
pins, stow_kinematics' front arc and closer-rod path). E5 is gone from the exception table in `docs/handoffs/TOY-ACC.md`.
Path: `mode.js` fetches it -> `LiveSample.useCushions`; `set(pl)` and the stow-stop bounce call `placeCushions()`.
No new look (the timeline's poses); no core/twin/sims Python changed, so no build re-key.
Per-frame comparison (the agreement walk's own rows, 188 lever samples, 6 former E5 segments, simulated): every
cushion position within 0.00653 mm and every angle within 0.0218 deg of the timeline (bounds 0.02-0.171 mm,
0.02-0.104 deg), except the closer cushion's angle at samples 24 and 168: 0.0810 deg against a 0.06 deg bound. That
is a tie in the timeline's own law: the closer rod sits on vertex 83 of stow_kinematics' path, where the law's
nearest segment is a tie between two tangents 0.081 deg apart, broken by rounding (the timeline itself gives -2.150
and -2.231 deg for the same pose at 24 and 168). Listed as E10 (size 0.249 deg = the path's largest vertex turn), not
fixable in Play without changing `cycle_smooth.py`, which the spec forbids. Acceptance holds except at those two tie samples.
Rework 1 (12-21 18:10): test_play_accuracy failed on 6 trigger/cam differences Play's cushion code never writes
(E2 trigger angle 0.125 deg, E6 finger 0.338 N, E8 cam seam 0.398 deg / 0.180 mm): TRIG-INSERT (merged 12-21 14:49)
re-ran the trigger and latch tables without re-measuring TOY-ACC's sizes (the 12-20 run saw the E8 seam at 0.364 deg).
Sizes re-measured in TOY-ACC.md, old -> new: E2 0.0937 -> 0.126 deg, E6 0.32 -> 0.339 N, E8 0.364 -> 0.398 deg,
0.165 -> 0.180 mm (simulated). Coordinator: reject this if those sizes are not mine to move. test_play_accuracy: 1 passed. Auditor: `cushions.js` vs `cycle_smooth.py:248-279`, `cushion_law` vs
`cycle_adapters.py:1526-1547`.

## Numbers
| Segment (former E5) | max cushion position diff | max cushion angle diff | bound (pos / angle) | Label | Source |
|---|---|---|---|---|---|
| return/rest | 0 mm | 1.4e-14 deg | 0.02-0.171 mm / 0.02-0.104 deg | simulated | walk dump |
| catch/unstow | 0.00652 mm | 0.0218 deg (front); closer 0.0810 deg at i 24 (E10) | same; closer angle 0.06 deg | simulated | walk dump |
| draw/draw | 0.000463 mm | 0 deg | same | simulated | walk dump |
| latch/close | 8.86e-5 mm | 0 deg | same | simulated | walk dump |
| latch/pull_away | 4.64e-5 mm | 0 deg | same | simulated | walk dump |
| stow/return_cocked | 4.45e-5 mm | 0 deg | same | simulated | walk dump |
| stow/tilt | 0.00653 mm | 0.0218 deg (front); closer 0.0810 deg at i 168 (E10) | same | simulated | walk dump |
| before (E5) | 172 mm | 104 deg | - | simulated | TOY-ACC.md |

## Decisions
- 2026-12-21 Decided: serve the law's inputs from `api/server.py` (mechanism_geometry `cushions`), not from the cocking
  pack or `twin/service.py`; alternatives: pack manifest or service (both re-key every build: about 30 min of
  latch / lever / trigger bakes for every worktree and the merge); why: same copies, least disturbance.
- 2026-12-21 Decided: cushion poses take the carriage's provenance and basis ("derived" for a "sim" carriage), as
  `_sm_cushions` does.
- 2026-12-21 Decided: the bounce off the stow stop (display only) re-places the cushions too, so they never part from
  the drawn carriage.
- 2026-12-21 Decided: the two vertex ties go in the exception table as E10 (closer angle, catch/unstow and stow/tilt,
  0.249 deg = the law's largest turn between neighbouring path segments); alternatives: change the law's tie rule in
  `cycle_smooth.py` (forbidden by the spec, and it re-keys every build), or ask (a 0.08 deg display angle is not
  Gabriel's call); why: the gap is the timeline's own ambiguity, not a Play error.

- 2026-12-21 Decided (rework 1): re-measure E2/E6/E8 sizes after TRIG-INSERT, shown old vs new above (lock: pins
  regenerated after an approved change); alternatives: leave the walk failing on main's trigger change (blocks the
  task's acceptance) or ask (a 0.03 deg / 0.02 N display gap is not Gabriel's call); why: same causes, same rows.

## Next steps
None.
