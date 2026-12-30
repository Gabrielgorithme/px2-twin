# SHOT-RING: riser and rear holder don't ring up in a shot; the Tensioner's hidden low edge does, u 0.88 to 1.01 at 2 % damping

## Result (session 1, 2026-12-30)
Status: ready, on a scope the coordinator cut while it ran (no more solves, close with what is there). All `simulated` on assumed weight and damping; no shot has been measured.
- **Two rows corrected to the push at the limbs' root** (1.10 times the limb end's): riser 0.47 -> **0.48**, rear holder 0.66 -> **0.73**, at the design shot.
- **They don't ring up in a shot.** Every swing counted, 2 % damping: riser 0.55 (0.41 with his R6), rear holder 0.75. On a riser that doesn't give at all the rear holder is 0.86, over the 0.85 target.
- **Over the target: Tensioner's low edge, no Effort row.** Counted 0.88 at the likely 2 % damping (0.62 at 5 %) at the shots' own cable load; 1.01 (0.71) at the design shot's 1520 N. Today's shape, one mesh.
- **Not settled: cam's string post.** With ringing counted, margin 1.18 (2 %) to 1.25 (5 %) against his 1.3; 1.35 without. The string's short spikes may be the model's own.
- Rear holder's pin hole, contact, ringing dry fire: **0.80** (scaled: 0.85), one mesh density only.
- **Acceptance not fully met:** the pin hole has one density where two are asked, and no solve at a shot's load. Dropped by the scope cut.
Auditor first: `count.py` `along_worst` and `one_pull`; the rear holder's straight line past its solve; the two pins.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Root's push, 190 gr, stiff cord, nine in ten | 800 N a limb (limb end 726) | - | ratio 1.10 | simulated, 30 shots | root.json |
| same, on the riser's spring, 2 % / 5 % | 680 / 670 N | - | - | simulated | root.json |
| Riser's window corner, R3, design shot | 162 MPa | 338 | 0.48 | simulated, two densities | effort_src.json |
| Rear holder, rear rim, design shot | 247 MPa (as u x 338) | 338 | 0.73 | simulated, scaled from 1608 N | effort_src.json |
| Tensioner, low edge, counted, 1327 N, 2 % / 5 % | 297 / 210 MPa | 338 | 0.88 / 0.62 | simulated, one density | arm.json |
| Pin hole, 5378 N a side | 367 MPa | 460 | 0.80 | simulated, one density | hole.json |
| Every fatigue row | table | 0.85 | - | simulated | README.md, results.json |

Files: `docs/ballistics/shot_ring/`.

**Test edits, old -> new** (loads changed, no limit touched): `test_effort.py` pins riser 0.47 -> 0.48, rear holder 0.66 -> 0.73; the design table takes both from this task's `effort_src.json` and asserts they are never under the older tables. `rows.json`: those two rows' stress per newton, 0.0917 -> 0.0941 and 0.1303 -> 0.1438; notes on six more. `geometry.json`: the riser fatigue row's basis is now POST-SWING's solve, same file hashes.

## Decisions
- 2026-12-30 Decided (coordinator): scope cut; finer pin-hole solve, shot pin-hole solve, softer/stiffer/lighter riser runs stopped unfinished.
- 2026-12-30 Decided: the row shows one pull a shot, the parts following at once, as every other row; ringing and counting are in the note.
- 2026-12-30 Decided: the riser's row stays on the R3 corner, the shape twin and yield row still have; alternative R6 (0.36); why: CAD-RESYNC-RISER moves them all together.
- 2026-12-30 Decided: the root's ratio is taken from the crowd where it is highest (1.10; the others 1.02, 1.09).
- 2026-12-30 Decided: pressed metal is counted as if pulled; why: safe side, as the rows do.

## Next steps
None here. Two solves were already running on Winder when their scripts were stopped; they end on their own, results unread.
