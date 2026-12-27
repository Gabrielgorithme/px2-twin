# HANDLE-EASY-MILL: both parts stay one solid piece, no tilts, no hidden surfaces; the operation plan still has open choices

## Result (session 1, 2026-12-27)
Status: continue.
- **Key:** 3 set-ups, as today, but every surface can now be reached (48 mm2 of today's can't: the hook's underside). No ball passes, no 2 mm or special cutter. Highest u 0.57 (0.58 today), tongue 0.77 (0.79).
- **Bow piece:** 3 set-ups and no tilt (4 or 5 with one or two tilts today; 387 mm2 hidden without a tilt, now 0). The slot comes from the rear in the same clamping as the screw holes, seat = its sloping floor. Highest u 0.47 (0.49 today).
- Fold: 47 positions, only pins in their own holes overlap; least gap of the bow piece to the bones 0.30 mm (0.20 today), to the long links 0.20 (same), key to the wood 0.21 (same). Simulated.
- **Not done:** the folded lock on the final key (it doesn't mesh, one flat element), one more round on the key: two set-ups look possible with Gabriel's own T-cutter; then every feature once more against the goal below.
- All stresses simulated, one density. No CAD touched.
- To check first: `DESIGN.md` section 6, `easy.py`, `check.json`.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source |
|---|---|---|---|---|---|
| Bow piece, worst (knock back, folded) | 217 MPa | 460, u 0.85 | 0.47 (0.49 today) | simulated, one density | `fe.json` bow_folded_back |
| Key's hook, knock down | 261 MPa | same | 0.57 (0.58) | simulated, one density, contact | tongue_down |
| Tongue, same solve | 354 MPa | same | 0.77 (0.79) | same | tongue_down |
| Folded lock at full force, key / bones / link | 212 / 226 / 221 MPa | same | 0.46 / 0.49 / 0.48 (0.52 / 0.44 / 0.41) | simulated, one density, x 1.17 by hand; key one corner before the last | lock_folded |
| Surface out of reach, key / bow piece without tilt | 0.2 / 0 mm2 | 0 | | simulated (today 48 / 387) | `check.json` |

## Decisions
- 2026-12-27 The coordinator changed the brief twice while I worked (Gabriel's words): solid parts and machinist's shortcuts instead of many easy pieces; then plan every operation and let the plan correct the shape, for his real mill. Later: a slow deep cut beats another set-up; save hands-on time first.
- 2026-12-27 Decided: one solid piece each; alternatives dowels as bars, key in two halves, ears as plates; why: line contact u 1.56 and 1.13, a joint where the hook bends most, 0.9 mm at the grip's end for 0.1 mm of slip (hand calc., `options.json`).
- 2026-12-27 Decided: the hook's wedge runs from side to side; why: today's step under it can't be milled from any side.
- 2026-12-27 Decided: slot square to the plate, seat as its sloping floor, cut from the rear; alternatives slot tilted 15.25 degrees (solved, a set-up more), slot from below (15 deep, a set-up more); why: no tilt and no set-up of its own.
- 2026-12-27 Decided: ears keep their height; lower ears without any screw bore gave u 0.84, worse than today.
- 2026-12-27 Decided: seat block 5.8 wide with R1.0 against the ears; why: with the sharp corner u was 0.69.
- 2026-12-27 Decided: plate flat, 10 thick, 40.6 wide; M6 heads sit 2 mm farther out. Seen from behind the outer heads now stand on the plate.
- 2026-12-27 Mistake, reported: while stopping an old solve of mine I killed another task's process (PID 6164, KNOB-EDGE's `knob_edge_slice`) because I took its number from a queue file. It was restarted at once; the coordinator says nothing was lost.

## Next steps
**Goal as Gabriel put it last (12-27):** "very clever part that do their jobs excellently and are as easy to machine as they could be ... still be challenging as long as it's justified". So: the design of the parts, not a shop plan. For each feature its job, whether one feature can do two jobs or go, and one line where a hard cut is worth it. No blanks, order, feeds or hours; a rough count of set-ups, tilts and awkward cuts is enough.
1. Ask (through the coordinator) the free length of Gabriel's rounded 6 mm T-cutter's shaft. From about 24 mm: groove floor 1.8 to 2.0 between the first bar's ends and R1.5 in its corners, hook's top cut by the T-cutter, key in two set-ups. Check the tongue's 0.5 gap against the new corners.
2. Bow piece: it can be held either way in `DESIGN.md` section 6 (carrier block, or front, side, rear); both take three set-ups, so the shape doesn't depend on it. Ask of each feature again: does the seat block have to stand below the ears, can the middle screw's bore get easier.
3. `easy.py`: `rod_foot_r` and `eye_foot_r` 2.0 to 2.2; then `lock_folded` should mesh (flat element at [-312.54, 3.69, -35.23], the corner behind the first bar). Solve `lock_folded` and `tongue_down`, both also with `--fine`.
4. After any change of a shape: `check.py views new`, about 20 min, in the background. All six bow piece cases are solved on the present shape (keys in `fe.json`).
5. Shorten `DESIGN.md` section 6 to what shaped the parts; read `REACH.md` again when it is final.
6. Commands: `python docs/handles/fold/easy_mill/{easy,solve,check,picture}.py`; the solids go to `scratch/easy_mill/`, copy the two `.step` to `docs/handles/fold/easy_mill/` after a change.
