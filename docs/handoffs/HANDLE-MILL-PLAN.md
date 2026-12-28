# HANDLE-MILL-PLAN: one set of final handle parts, 26 set-ups instead of about 45

## Result (session 1, 2026-12-28)
@STATUS
- **For the CAD:** `docs/handles/fold/mill/plan/CHANGES.md` (one set of numbers, feature by feature). **For Gabriel:** `docs/handles/fold/mill/PLAN.md`.
- **Grip halves, best of both plans:** bones_2's side plates' room (more air, one R1.0 floor, thicker web), bones_1's flat walnut seats, screw depths and hollows, opening ends at x 4.8. Two set-ups each, every face reached.
- **New, both locks had almost no reserve:** as planned the key could go only 0.12 mm past its drawn place, and with that cured 0.4 (crank pin, found by the Fable review). Now 1.0 mm down and folded (computed from outlines, solids agree at 0.95).
- **New, the threads count:** M3 thread right down to the pin's bore puts the long link at 400 MPa, u 0.87, over the target. @LINKS
- @FE
- @FOLD
- Correction to HANDLE-MILL-REST's audit line and HANDLE-EASY-CAD's spec: the long link's highest spot is the set-screw hole at the **bow end** (pin B0), not the handle end.
- The auditor should check first: `plan/reserve.py`, `plan/fe.json`, CHANGES.md sections 1 and 5.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Key's travel left, handle down / folded | 0.12 -> 1.00 / 0.12 -> 1.02 mm | 1 mm | | hand calc. on outlines; solids at 0.5 and 0.95 meet only the 4 degree wedge faces | `reserve.json`, `fold.json` |
| Crank pin's room for that, in the key / in the left half | 0.40 -> 1.26 / 0.88 -> 1.58 mm | 1 mm | | same | `reserve.json` |
| Metal pin B's bore to the first slot / between slots | 4.70 -> 3.79 / 4.26 -> 4.16 mm | | | same | `reserve.json` |
| Side plates' room covered from both sides, each half | 82, 50 -> 0 mm3 | 0 | | simulated, 0.2 grid | `cut.json` reach |
| Halves, surface no cutter of his reaches | 0.5 mm2 in all | grid noise | | simulated | `cut.json` reach |
| Cut replay, right / left half | 2 clampings, no gouge, no collision; uncut 0.8 / 4.3 mm2 | 0.2 mm left counts as cut | | simulated | `cut.json` job |
| Longest cutter out of the nut (halves) | 19.6 mm with a 19 mm nut (assumed) | 25 to 30 | | simulated | same |
| Long link, 1950 N: smooth hole / thread to the bore / final | 360 / 400 / @LL MPa | 460; u 0.85 | 0.78 / 0.87 / @LLU | simulated | `fe.json` |
| Short link, 3670 N: smooth (REST) / thread to the bore / final | 289 / @ST / @SF MPa | same | 0.63 / @STU / @SFU | simulated | `fe.json` |
@ROWS
All knock values rest on the assumed 400 N at the toe.

## Faults of the drawn parts, how each is solved
| Fault | Solved by |
|---|---|
| M5x20 bottom out | head seats 1.0 higher, tap holes 7.8: 5.6 in the thread, 2.2 spare |
| 0.44 to 0.84 web in the lock area | **improved, not gone: 0.82 everywhere** (hand calc.): run-out moved to (-29.6, -9.1), slot's edge round left out there. The plates' corner sweeps past 1.6 mm from the longer slot, so web + air can't be more. Nothing presses on it: the key bears on the low flank |
| Set-screw holes in no solve | solved with the thread's notch (400 MPa); thread now ends 1.0 before the bore, that solve is queued |
| Nothing locates body and bow piece | top edges and rear faces cut in one plane, riser's ridge sideways; the bow piece is set by the lock itself in its M6 holes' 0.3 of room, then scribed |
| Pin fits not stated | one rule: holds H7, turns 8.02 to 8.03 |
| Middle wood glued to both | right half only, 8.2 thick |
| Bow piece's face 0.24 degrees off | 23.227 degrees |
| Pin A0's screw unreachable | hole turned 30 degrees, reachable handle down |
| Folded stop and key together | only the short link's flat is fitted (0.2 stock) until the key has 1 mm left |
| Hinge pins slide out | screw end in a notch of the pin, long pins 8 x 30 so the notch has its wall, two screws in the slanting holes |

## Decisions
- 12-28 Decided: grip halves from both plans as above; alternatives bones_1 whole (R0.75 floor, thin web), bones_2 whole (deep beds, hidden corners); why: fewest levels, thickest web, same two set-ups.
- 12-28 Decided: opening ends at x 4.8, not 5.8 or 3.5; why: 5.8 left 1.9 mm3 covered on the new pocket, 3.5 takes metal for nothing.
- 12-28 Decided: the key's 1 mm by longer slots (u 7.8, 19.0) and the tongue's neck 0.5 forward; alternatives a shorter key (less hook on the tongue), a thinner neck, a rounder key corner (web +0.2, but its folded flank a fifth shorter). Its back stays flush with the bow's face: 7.5 to 8 thick in its top 4 mm.
- 12-28 Decided: crank slot in the key 0.4 longer, crank window from 1.5 past home; why: the lever's pin met both before 1 mm.
- 12-28 Decided: 1.5 mm of air in the middle wood before the key's eye; why: the wood stopped the key after 0.3.
- 12-28 Decided: no thread in the last 1.0 mm before the pin's bore, set screws with a dog point (DIN 915, stock); the spec's plain 3.2 start can't be cut (the bore's side of the hole is only reached through its thread); more metal beside the hole changes the look.
- 12-28 Decided: his 3 mm ball, 1 mm ball and R0.5 corner cutters do the halves; one long 4 mm R1 to buy for the bow piece's slot (about 8 EUR).
- 12-28 Decided: riser joint, ridges and grooves unchanged; why: RISER-FLAT.
- 12-28 Not done, said so: minutes, feeds, layers, nesting (Gabriel: "just minimizing setups is enough").
- 12-28 Mistake, corrected: my first neck stood 8.7 mm3 inside the bow piece; seen in the picture, trimmed flush, solves restarted.

## Fable review
Fable 5.2, read only, on commit 89836f39; every sum redone here.
1. Crank pin stops the key at 0.4: right, slot in the key longer. Its links.py lever formula is also wrong past home (6.2 instead of 7.3 degrees at 1 mm): corrected in `reserve.turn`.
2. Crank window too short: right, 0.88 with the exact angle, now 1.58.
3. Web back to 0.69: right (0.65 here); now 0.82, my "1.1" withdrawn.
4. Neck's back in CHANGES: right, written down.
5. "20 % calmer" before the solve: right, see the numbers above.
6. u 3.13 in `fe.json`: my model's fault, a 0.2 mm knife-thin lip in the other hole (2.5 then 3.0 across). The reading at the hole in question is 400 MPa; the variants after it have no lip.
Worth doing: rounder key corner not taken (above); more than 1.0 not taken, the spec's 1 mm is met and every 0.1 costs web; bottoming tap, lever as gauge, "pull with pliers" taken.

## Next steps
@NEXT
