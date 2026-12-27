# HANDLE-MILL-REST: 15 clampings instead of 28, three drawing faults repaired, the most loaded corners stronger

## Result (session 1, 2026-12-27)
Status: @STATUS@.
Design: `docs/handles/fold/mill/rest/DESIGN.md` (features and their reasons, changes as CAD dimensions, set-ups, old against new), picture `setups.png`. The CAD is untouched.
- **Faults found in the drawn parts:** in both halves the bow piece's M6 hole cuts into the riser's M4 hole (0.8 mm of overlap); the set screw of the short link's upper pin can't be reached (assembly review, confirmed: 0.4 mm of free way); the long link with its set-screw holes, never solved before, reaches u 0.94 in the knock, over the 0.85 target.
- **Repaired by shape:** M6 holes 13 deep; both screws of every link parallel, 45 degrees off its line: u @LU@ (long), @SU@ (short), reachable, one clamping instead of two.
- **Tongue's hollow corner** @TONGUE@
- **Clampings 28 -> 15, tilted ones 10 -> 3.** Top edge and riser holes of all three body parts in one clamping; rear M6 at the bench with a drill guide (standing up they don't fit under his spindle); cheeks milled with the metal.
- Every face of the drawn parts is reached with cutters of 2 to 4 mm, at most 15.5 deep (simulated).
The auditor should check first: `m6.py`, `cross.py` (pins pressed as a cosine, thread's notch not in it), and the direction of the new holes against the notches.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| M6 hole into the riser's M4 hole, halves, drawn | -0.8 mm (drills), -1.5 (threads) | > 0 | fault | simulated, CAD triangles | `m6.py` |
| same, 13 deep | 1.75 / 1.4 mm | > 0 | | hand calc. | `m6.py` |
| Long link in the knock, 1700 N: without holes / as drawn / new | 149 / 432 / @L45@ MPa | 460 | 0.33 / **0.94** / @LU@ | simulated, @LM@ | `fe.json` |
| Short link in the knock, 3111 N: without / as drawn / new | 231 / @SD@ / @SN@ MPa | 460 | 0.50 / @SDU@ / @SU@ | simulated, @SM@ | `fe.json` |
| Tongue in the knock: drawn / new | 354 / @T@ MPa | 460 | 0.77 / @TU@ | simulated, one density | `fe.json`, HANDLE-EASY-MILL `fe.json` |
| Key's hook, same solves | 261 / @K@ MPa | 460 | 0.57 / @KU@ | simulated, one density | same |
| Free way for the key to the short link's upper screw | 0.4 -> 70 mm | about 15 | | simulated, side view | `access.py` |
| Push along the bow piece's face, cocking / jammed / knock | 45 / 111 / 1639 N | about 3 kN of friction | 1.9 in the knock | hand calc., friction 0.15 and 7 kN per M6 assumed | `loads.py` cases, DESIGN.md section 2 |
| Surface not reached, worst part | 9.4 of 6525 mm2 | grid noise | | simulated, 0.08 mm grid | `reach.json` |
| Hands at the machine, old / new | about 12 / 7 h | | | assumed, 25 min a clamping | DESIGN.md section 4 |

In cocking (25 000 times, limit 338 MPa) the long links carry 653 N: 0.38 of the knock's stress, so the knock governs.

## Decisions
- 12-27 Decided: all three body parts bolted for the top edge; alternative each on its own; why: one plane for the riser, three clampings become one.
- 12-27 Decided: rear M6 with a drill guide at the bench; alternative standing in the vice; why: 81 mm tall plus drill does not go under 93 mm.
- 12-27 Decided: M6 holes 13 deep; alternative shorter riser holes; why: the screw goes in only 10.
- 12-27 Decided: link screws 45 degrees off, long link's leaving on the rear edge; alternatives as drawn (u 0.94), the other direction (308 MPa, but it leaves 3 degrees beside the folded notch the key presses in); why: strength, key reach, one clamping.
- 12-27 Decided: no ledge for the bow piece, the M6 holes' room is the lock's adjustment; why: 0.2 mm of height left for it, and the lock needs 0.035 mm.
- 12-27 Decided: short link's lower pin not closed in by the bones; why: no glue means more slack where it counts 7.6 times, and the pin never comes out again.
- 12-27 Decided: the short link's resting side gets 0.2 of stock and is fitted last; agreed with HANDLE-EASY-MILL.
- 12-27 Decided: middle wood's windows go, lever from one side, cheeks 0.1 short of the rear face; why: DESIGN.md section 1.

## Fable review
Its own review (this session) and the coordinator's (`handle_review/rest`):
- Set-screw holes never solved: right, solved. Nothing locates the parts: answered by section 2 of DESIGN.md. Pin fits: added.
- Picture against text, M6 depth margin, height of the stack, cheek under the vice's jaws, 45 degree setting: right, all changed.
- Tap the riser holes bolted: taken. Sliding force 1.4 / 3.4 kN: that is pin A0 alone; the sum is 0.05 / 1.6 kN, HANDLE-EASY-MILL agrees.
- Ledge, blind crank-pin hole, washers under the springs, closed lower pin: not taken, reasons in DESIGN.md.
- Nut pocket as a round-ended slot: not taken, the hexagon stops the nut turning; largest nuts get a file stroke.
- "Equilibrium deviation 43 %" in the tongue solve: a hold in y only that also reports x and z (HANDLE-EASY-MILL's review proved it, the residual is exactly that hold, FIX3).

@NEXT@
