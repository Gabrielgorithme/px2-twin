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
Per-frame table: see Numbers (from the agreement walk's own rows, `scratch/cushion_dump.py`).
Auditor: check `cushions.js` against `cycle_smooth.py:248-279` and `server.py` `cushion_law` against
`cycle_adapters.py:1526-1547` (same inputs, same order of the closer path).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| TABLE | | | | | |

## Decisions
- 2026-12-21 Decided: serve the law's inputs from `api/server.py` (mechanism_geometry `cushions`), not from the cocking
  pack or `twin/service.py`; alternatives: pack manifest or service (both re-key every build: about 30 min of
  latch / lever / trigger bakes for every worktree and the merge); why: same copies, least disturbance.
- 2026-12-21 Decided: cushion poses take the carriage's provenance and basis ("derived" for a "sim" carriage), as
  `_sm_cushions` does.
- 2026-12-21 Decided: the bounce off the stow stop (display only) re-places the cushions too, so they never part from
  the drawn carriage.

## Next steps
None.
