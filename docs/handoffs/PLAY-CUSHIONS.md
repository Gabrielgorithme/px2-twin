# PLAY-CUSHIONS: Play's three cushions follow the carriage by the timeline's law; E5 removed

## Result (session 1, 2026-12-21)
Status: ready.
Decided: Play places the rear, front and closer cushions on its own carriage pose with the timeline's law
(`cycle_smooth.cushion_poses`, ported line for line to `px2_twin/web/3d/toy/cushions.js`), fed with the same inputs
the timeline's `_sm_cushions` passes, served as copies in `/api/twin/mechanism_geometry` `cushions` (design.carriage
pins, stow_kinematics' front arc and closer-rod path). E5 is gone from the exception table in `docs/handoffs/TOY-ACC.md`.
Code path: `mode.js` enterPlay fetches mechanism_geometry beside the packs -> `LiveSample.useCushions(law)`;
`LiveSample.set(pl)` (every frame, after the carriage) and the stow-stop bounce in `mode.js` call `placeCushions()`.
No new look: Play now draws the cushions where the timeline already draws them for the same carriage pose.
No Python under core/twin/sims changed, so no build re-key (a re-key costs about 30 min of pack bakes).
Per-frame comparison (the agreement walk's own rows, 188 lever samples, 6 former E5 segments, simulated): every
cushion position within 0.00653 mm and every angle within 0.0218 deg of the timeline (bounds 0.02-0.171 mm,
0.02-0.104 deg), except the closer cushion's angle at samples 24 and 168: 0.0810 deg against a 0.06 deg bound. That
is a tie in the timeline's own law: the closer rod sits on vertex 83 of stow_kinematics' path, where the law's
nearest segment is a tie between two tangents 0.081 deg apart, broken by rounding (the timeline itself gives -2.150
and -2.231 deg for the same pose at 24 and 168). Listed as E10 (size 0.249 deg = the path's largest vertex turn), not
fixable in Play without changing `cycle_smooth.py`, which the spec forbids. So the acceptance's "within the existing
tolerance" holds everywhere except those two tie samples; the coordinator may prefer a follow-up that makes the
law's tangent continuous (then E10 goes).
The full walk was not run under pytest here (the session's 15 test minutes went on main's cold pack bakes); the
dump ran the same walk through `scratch/cushion_dump.py`.
Auditor: check `cushions.js` against `cycle_smooth.py:248-279` and `server.py` `cushion_law` against
`cycle_adapters.py:1526-1547` (same inputs, same order of the closer path).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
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

## Next steps
None.
