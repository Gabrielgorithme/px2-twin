# RISER-FLAT: front stays drilled, clamp keeps its ridge, rear holder stays as it is

## Result (session 1, 2026-12-27)
Status: done, closed by the coordinator on 2026-12-27. CAD untouched.
- **Front holder: no.** Not for strength: two drilled M4 are easier than four pockets 2.3 wide and 10 deep, and beside the front-most pocket only 0.7 to 0.8 mm of wall is left.
- **Clamp and flat top: no.** With one ridge instead of two, a dry fire turns the joint 16 % more (8.2 against 7.1 mrad) and the ridge left carries 5.3 kN instead of 3.1 (hand calculation). All it buys is one flip of the clamp, which stands at u 0.15 today. The thicker clamp that keeps its ridge was not needed.
- **Rear holder: stays as in the CAD, by decision, not by a result** (see Decisions). Today's part is solved again in the new model; **no case with the shoulder settled**, so there is no number for or against it. Whoever says yes also voids HOLDER-CAD, HOLDER-THREAD and HOLDER-PINHOLE. With the front holes staying, the riser goes to the drill press anyway: what is left to gain is two reamed holes, two glued pins and four threads in aluminium.
- **RISER-FRONT-HOLE: the fix is needed.** Each front screw carries 203, 399 or 777 N at full draw (soft, middle, hardest cushion; shot and dry fire not worked out). With the front-most one not clamping, its neighbour carries 768, 1510 or 2940 N: over the 2690 N of low-end tightening with the hardest cushion.
Auditor first: `docs/riser_flat/twist.py` (its three stiffnesses are assumed) and `front.py`.

## Numbers
Limit: 460 MPa (7075). Friction and preload assumed everywhere.

| Quantity | Today | New | Label | Source |
|---|---|---|---|---|
| Turn of one riser half, dry fire, 247 N·m, friction 0.15, 3.5 kN per M4 | 7.1 mrad | 8.2 mrad | hand calculation | `docs/riser_flat/twist.json` |
| Same, friction 0.10, 2.5 kN | 7.5 | 8.7 | hand calculation | same |
| Riser at the front limb seat moves, dry fire | 0.157 mm | 0.198 mm | hand calculation | same |
| Load on each ridge, dry fire (range over the assumed stiffnesses and friction) | 3.1 kN (2.7 to 3.4) | 5.3 kN (4.2 to 6.1) | hand calculation | same |
| Worst M4 sideways, dry fire | 2.9 kN | 2.9 kN | hand calculation | same |
| Turn in a shot, both friction cases | 0.29 / 0.70 mrad | 0.33 / 1.20 mrad | hand calculation | same |
| Rear holder, dry fire, 2.69 kN: worst spot | 250 MPa, u 0.54 (finer mesh 267, u 0.58: HOLDER-PINHOLE) | not solved | simulated, one coarse density | `docs/riser_flat/rear.json` |
| Riser at the pin hole, same case | 212 MPa, u 0.46 | not solved | simulated, one coarse density | same |
| Holder's rear lip moves, same case (riser's own stretch included) | 0.147 mm | not solved | simulated, one coarse density | same |
| Bar left at the shoulder's notch | 91 mm² | 38 as proposed, about 53 with my shape | CAD sizes | `rear.py`, `KIND` |
| Front thread, 4 mm engaged, 4.1 kN plus a share of the push | u 0.43 | - | hand calculation | `docs/riser_flat/front.json` |

Read-back: RiserLeft, RiserRight and RearLimbHolder files have the hashes HOLDER-PINHOLE recorded. The folding handle ends 23.5 mm from the middle, the holders start at 55: nuts would clear it (CAD sizes, 12-27 body).

**Front hole, with and without the flat edge on the limb post** (coordinator's question; the 7.3 and 3.5 mm are RETAINER-FLAT's CAD sizes, not checked here): drilled M4 both times. With the flat, 6.0 deep like its neighbour, 1.3 mm of metal under it. Without it, 4.5 of thread, the 3.3 core on to 6.0, which leaves 0.85 mm skins beside the core. The flat takes the pocket wall to 3.5 mm, so nuts become possible; drilled holes stay simpler.

**Edge holes on the drill press.** The 10 mm pin hole needs the care: drill undersize, then ream riser and holder together in one go with the holder screwed on, seat level (it is 15° off the riser's length). The M4 depths come next: front-most hole as above, a stop on the quill, a bottoming tap. Squareness matters little for the M4s (4.3 holes in the holder). A guide is worth it (my judgment): one block milled with a slot that straddles the 13 mm edge, 3.3 holes for the four M4, used on both risers. The holder itself guides the reamer.

## Decisions
- 2026-12-27 Decided: front stays on drilled M4; alternatives M4 or M3 square nuts; why: four deep narrow pockets against two short holes he can drill.
- 2026-12-27 Decided: clamp and top ridge stay; alternatives flat top, thicker clamp; why: the flat top is less stiff and loads the last ridge 1.7 times more, for one flip saved. Rests on a hand calculation: the spec asks for the contact solve before a yes, not before a no.
- 2026-12-27 Decided: improved shoulder to judge: wall at s -28, floor 1 mm below the joint line, R2 at the root, block 4.8 thick; why: about 53 mm² left instead of 38.
- 2026-12-27 Decided: hand over without a verdict on the rear; why: a no without a solve would be a guess.
- 2026-12-27 Decided (coordinator): the rear holder stays as in the CAD; alternative: another session to solve the shoulder; why: the front holes send the riser to the drill press anyway, so little is left to gain, and the shoulder would undo the pinned holder Gabriel settled on 26 December and three finished CAD tasks. **The shoulder was never solved: nothing here says it is weaker.**

## Next steps
None for this task. If someone ever reopens the rear shoulder, start here:
1. Solve the shoulder, dry fire at 2.69 kN: `python -m docs.riser_flat.rear tooth:dry:2.69:q` (M4s stay in the thread; about 35 000 nodes, 400 s expected, so Winder's long lane) against `pin:dry:2.69:q`, which is in `rear.json` (cache `RF_8315e3fba3cc15b6`).
2. For nuts, `slots` in this half model cuts the bar right through, which is wrong: build the full width with the slot open to one side only. `holes` (plain 4.3 holes) would bound it from above but its mesh failed three times.
3. What helped the preload settle: one increment, softer sticking, the block just touching. The first load increment (25 %) of `slots` still diverged; `tooth` never got its turn.
4. If the shoulder is no better than the pin in stress and movement: no. If it is, add the shot with 25 000 cycles, 4.1 kN, a second density where u is 0.6 or more, then the STEP solids.
5. The picture, old against new: `python -m docs.riser_flat.picture tooth` draws the cut to `scratch/rf/pic.png`; it needs its everyday words.
6. `joint.py` only if someone wants the clamp's no confirmed: add the shanks touching their holes.
