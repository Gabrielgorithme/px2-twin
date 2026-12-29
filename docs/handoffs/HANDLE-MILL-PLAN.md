# HANDLE-MILL-PLAN: one set of final handle parts, 26 set-ups instead of about 45

## Result (session 4, reworked, 2026-12-28)
Status: ready. One set of final shapes that fold, hold and can be cut. Knock (400 N at the toe, assumed) and every other load simulated on them; all under the 0.85 target; one spot, the stop edge, is not shown to be converged (below).
- **Knock, handle down, real contact, two meshes within 3 %:** hook 304 MPa u 0.66, key 318 u 0.69, halves 313 u 0.68.
- **Long link, the tightest part:** its two pin screws are now **M2.5, tapped straight through, 36 degrees off the arm: 368 and 362 MPa, u 0.80, two meshes within 2 %**. **Short link** (M3, through) 325 / 328, u 0.71, within 1 %.
- **Pin screws, the audit's fault, fixed:** all six are stock flat ends (DIN 913) whose whole thread reaches the notch, 0.4 to 0.6 deep at the worst tolerance in every hole (`plan/screws.json`, table in CHANGES.md 7). The smaller screw holds 362 N against a push of 234 (hand calc.).
- **Shape to compare the drawn halves with:** `C:/PX2work/scratch/handle_final/final_bone_<side>.ply`, not `up_bone_*.brep`.
- **Stop face, 200 N across the grip: the one open spot.** A sharp corner on a flat, its peak never settled (right 274, 318, 350 MPa). Now with a **0.5 round**: right half **317 MPa, u 0.69**, left **352, u 0.77**, finest mesh, one density each. The halves are near mirrors, so 11 % between them is mesh scatter; the round's gain is not proven. **Open: the second mesh of both** (Next steps); the grip halves are not drawn before.
- Folded lock u 0.45 at most (with the 1.17 by hand), arm 0.39, 150 N sideways 0.42 (one density).
- Whole fold with all final parts, 47 positions: nothing meets; both locks have 1.0 mm of key travel left (0.12 drawn); 26 set-ups instead of about 45; every face of both halves reached. (Run before the 0.5 round, 1.5 mm3 less.)
- For the CAD: `docs/handles/fold/mill/plan/CHANGES.md`. For Gabriel: `docs/handles/fold/mill/PLAN.md`.
- To check first: `plan/screws.py`, CHANGES.md 6 and 7, `plan/fe.json` (link long tinyma36 and fine, link short through and fine), then tongue_down*, grip_*_edge*.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Key's travel left, handle down / folded | 0.12 -> 1.00 / 0.12 -> 1.02 mm | 1 mm | | hand calc. on outlines; solids at 0.5 and 0.95 meet only the 4 degree wedge faces | `reserve.json`, `fold.json` |
| Crank pin's room for that, in the key / in the left half | 0.40 -> 1.26 / 0.88 -> 1.58 mm | 1 mm | | same | `reserve.json` |
| Metal pin B's bore to the first slot / between slots | 4.70 -> 3.79 / 4.26 -> 4.16 mm | | | same | `reserve.json` |
| Side plates' room covered from both sides, each half | 82, 50 -> 0 mm3 | 0 | | simulated, 0.2 grid | `cut.json` reach |
| Halves, surface no cutter of his reaches | 0.5 mm2 in all | grid noise | | simulated | `cut.json` reach |
| Cut replay, right / left half | 2 clampings, no gouge, no collision; uncut 0.7 / 4.3 mm2 | 0.2 mm left counts as cut | | simulated | `cut.json` job |
| Longest cutter out of the nut (halves) | 19.6 mm with a 19 mm nut (assumed) | 25 to 30 | | simulated | same |
| Long link, 1950 N, thread to the bore: M3 at 22 / 26 / 30 / 40 deg; **M2.5 at 36** / 40 | 461 / 446 / 433 / 443; **368, finer 362** / 384 MPa | 460; u 0.85 | 1.00 / 0.97 / 0.94 / 0.96; **0.80** / 0.83 | simulated, one density but the 36. The handle end's hole is smooth in the model, its stress is far lower | `fe.json` link long through*, tiny* |
| Same, M3 with the last 1.0 / 0.3 plain, 40 deg (dropped: no stock point fits / no tap leaves so little) | 379 / 375 MPa | same | 0.82 / 0.82 | simulated, two densities / one | dog10ma40, dog03ma40 |
| Short link, 3670 N, M3 thread to the bore | 325 / 328 MPa | same | 0.71 | simulated, two densities within 1 %; the peak is 10 mm off the threaded hole's axis | `fe.json` link short through |
| Pin screws: in the notch at worst tolerance, all six / push against hold, long, short | 0.4 to 0.6 mm / 234 of 362 N, 440 of 700 N | > 0 / 0.85 | 0.65 / 0.63 | geometry / hand calc., friction 0.12 and steel 1000 MPa assumed | `screws.json` |
| Solver's halves against the final shape, within 4 mm of the peaks: 150 N sideways / knock / stop edge / folded lock / arm folded | 0.04 to 0.10 / 0.07 to 0.32 / 0.2 (the round itself) / 0.4 / 0.6 mm; toe end 2 to 4 mm longer, so about 3 % too much lever | | | computed on both surfaces | `halves.py` |
| Halves, 150 N sideways: left down / right down / folded | 184 / 193 / 193 MPa (drawn 216 / 218 / 221); toe moves 2.45 / 2.32 / 3.21 mm (2.43 / 2.26 / 3.25) | same | 0.40 / 0.42 / 0.42 | simulated, one density | `fe.json` side_* |
| Knock, handle down: tongue / key / halves, second mesh (first) | 304 / 318 / 313 MPa (300 / 325 / 312) | same | 0.66 / 0.69 / 0.68 | simulated, contact, two densities within 3 % | `fe.json` tongue_down, _fine |
| Folded lock (562 N): key / halves / long link | 175 / 149 / 160 MPa | same | 0.38 / 0.33 / 0.35; x 1.17 as HANDLE-EASY-MILL: 0.45 / 0.38 / 0.41 | simulated, one density; one hold at the butt that should carry nothing takes 50 N (9 %) | `fe.json` lock_folded |
| Arm folded: halves / long link / key | 178 / 93 / 48 MPa | same | 0.39 / 0.20 / 0.11 | simulated, one density | `fe.json` arm_folded |
| 200 N across the grip at the toe, stop as real contact, sharp edge: right / left | 274, 318, 350 / 274, 315 MPa | same | 0.76 on the third and rising | simulated, NOT converged: a sharp edge on a flat; at (-292.9, 6.9, -21.0) | `fe.json` grip_*_stop* |
| Same, edge broken by R0.5: right / left | 317 / 352 MPa | same | 0.69 / 0.77 | simulated, one density (the finest, 0.13 mm at the edge); NOT shown converged; contact pressure 665 / 658 MPa | `fe.json` grip_*_edge_third |
| Whole fold, every pair, 47 positions | largest overlap 0.22 mm3, pin B0 in its bore; least gap 0.2 mm, apart from the faces that lock, guide or stop (0 to 0.04) | nothing meets | | simulated, meshes thinned within 0.004 mm | `fold.json` fold |
| Halves to the bow's side plates; handle pushed 0.45 out of place | 0.44 mm (0.40 drawn); nothing touches | > 0 | | simulated on solids | `fold.json` bow |
| Left half off sideways, folded | free after pin B, left link, lever, 3 screws | | | simulated on solids | `fold.json` slide |
| Set-ups, all parts | about 45 -> 26, tilted 11 or more -> 3 | fewer | | counted (REST 15, halves 4, side woods 1, key 3, bow piece 3) | DESIGN.md files |
| Play | same four turning joints, 0.005 to 0.024 each; up to 0.6 mm at the toe folded, down the wedge takes it up | not worse | | hand calc. (REST's) | |
All knock values rest on the assumed 400 N at the toe.

## Faults of the drawn parts, how each is solved
| Fault | Solved by |
|---|---|
| M5x20 bottom out | head seats 1.0 higher, tap holes 7.8: 5.6 in the thread, 2.2 spare |
| 0.44 to 0.84 web in the lock area | **improved, not gone: 0.82 everywhere** (hand calc.): run-out moved to (-29.6, -9.1), slot's edge round left out there. The plates' corner sweeps past 1.6 mm from the longer slot, so web + air can't be more. Nothing presses on it: the key bears on the low flank |
| Set-screw holes in no solve | solved with the thread's notch right down to the bore, M2.5 in the long links at 36 degrees: numbers above |
| Nothing locates body and bow piece | top edges and rear faces cut in one plane, riser's ridge sideways; the bow piece is set by the lock itself in its M6 holes' 0.3 of room, then scribed |
| Pin fits not stated | one rule: holds H7, turns 8.02 to 8.03 |
| Middle wood glued to both | right half only, 8.2 thick |
| Bow piece's face 0.24 degrees off | 23.227 degrees |
| Pin A0's screw unreachable | hole turned 30 degrees, reachable handle down |
| Folded stop and key together | only the short link's flat is fitted (0.2 stock) until the key has 1 mm left |
| Hinge pins slide out | a stock flat screw's end in a notch of the pin, reach table at worst tolerance (`screws.json`); long pins 8 x 30 so the notch has its wall; a second screw on top in the three slanting holes |

## Decisions
- 12-28 Decided: grip halves from both plans as above; alternatives bones_1 whole (R0.75 floor, thin web), bones_2 whole (deep beds, hidden corners); why: fewest levels, thickest web, same two set-ups.
- 12-28 Decided: opening ends at x 4.8, not 5.8 or 3.5; why: 5.8 left 1.9 mm3 covered on the new pocket, 3.5 takes metal for nothing.
- 12-28 Decided: the key's 1 mm by longer slots (u 7.8, 19.0) and the tongue's neck 0.5 forward; alternatives a shorter key (less hook on the tongue), a thinner neck, a rounder key corner (web +0.2, but its folded flank a fifth shorter). Its back stays flush with the bow's face: 7.5 to 8 thick in its top 4 mm.
- 12-28 Decided: crank slot in the key 0.4 longer, crank window from 1.5 past home; why: the lever's pin met both before 1 mm.
- 12-28 Decided: 1.5 mm of air in the middle wood before the key's eye; why: the wood stopped the key after 0.3.
- 12-28 Decided, replaces "no thread in the last 1.0 mm, dog points": thread right through to the bore, flat stock screws, M2.5 in the long links; alternatives M3 through (u 0.94 to 1.00 at every angle), M3 with 0.3 plain (375 MPa, but a tap's tapered end cuts there too), M3x6 with its long point (stands out 2 mm at the bow end); why: no depth to hold, every stock screw reaches, tap and drill already on his list.
- 12-28 Decided: his 3 mm ball, 1 mm ball and R0.5 corner cutters do the halves; one long 4 mm R1 to buy for the bow piece's slot (about 8 EUR).
- 12-28 Decided: riser joint, ridges and grooves unchanged; why: RISER-FLAT.
- 12-28 Not done, said so: minutes, feeds, layers, nesting (Gabriel: "just minimizing setups is enough").
- 12-28 Decided: tongue_down's mesh coarser on the grip below z -60 (and 10 % overall in its second mesh); why: 2 300 nodes over Winder's cap; the judged spots keep their sizes.
- 12-28 Decided: the fold runs on meshes thinned within 0.004 mm; why: the knurl's 1.1 million triangles kept it from finishing, and 0.004 is far under the 0.2 mm gaps.
- 12-28 Mistake, corrected: my first neck stood 8.7 mm3 inside the bow piece; seen in the picture, trimmed flush, solves restarted.

- 12-28 Decided: long links' set-screw holes 36 degrees off the arm (REST 30, 40 while they were M3), with a 2.7 start spot at the bow end; alternative 40 (384 MPa); why: lowest, still one tilted set-up, the hex key gets at all of them (`keyreach.json`).
- 12-28 Decided: the stop face judged with real contact, not a rigid hold; why: a hold's edge gives a number that only grows with the mesh.
- 12-28 Decided: R0.5 on the stop face's outer edge, both halves; alternatives leave it and call it a contact edge, a bigger front round; why: a sharp edge makes the peak endless, the round is cheap and in the same clamping. Its inner edge (|y| 4.2) stays: 200, 234, 226 MPa, settled.
- 12-28 Checked: tongue_down warns "equilibrium 43 %": bookkeeping. Nodes shared by two holds are counted twice; without FIX3's x and z the reactions equal the load (187.9, 68.4 N). HANDLE-EASY-MILL's accepted solves say the same.
- 12-28 Solves 36 and 44 lost their clients; read from Winder's finished files, deck written again and equal within 1e-5 N.

- 12-28 Decided: the final halves handed over as closed meshes (`final_bone_<side>.ply`), not STEP; why: STEP solids built from the solver's halves carried their other toe end and hollows. My saved `bone_<side>.stl` had also been written before the longer slots; fold and cut runs build the shape from the script, so they had them.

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
**Condition for HANDLE-EASY-CAD, before it draws the two grip halves (every other part can go ahead):** read the two solves still owed of the stop edge with its R0.5. Pass: all at 391 MPa or less (u 0.85) and each half's two meshes within 5 %. Otherwise stop and bring it back. The finest meshes to compare with: right 317, left 352. If they don't agree, next geometry: R1.0 on that edge, or a longer, flatter front round.
| Case | Key in `C:/PX2work/fe_cache/` | Read it when its `.frd` is complete (about 85 MB; the right one's folder holds an 80 byte stub of a stopped run) |
|---|---|---|
| right, second mesh | 1142ab8efa8720d7 | `python docs/handles/fold/mill/plan/orphan.py fe grip_right_edge --fine` |
| left, second mesh | 77e15765cef89263 | `... orphan.py fe grip_left_edge --fine` |

Both requests wait in Winder's queue (clients 11724 and 11348, closed); the coordinator keeps them. If one never comes, send it again: `fe.py <case> <mesh>` with WORK set to `C:/PX2work/wt2/w1/scratch/mill_plan` (as orphan.py does). 30 min each in Winder's long lane. Then fill the row above and the sentence in PLAN.md.
- **Repeat on the saved parts before the halves are accepted** (the solver's halves have another toe end and other hollows than the CAD): the stop edge, `grip_left_edge` and `grip_right_edge`, two meshes each; the knock `tongue_down`, one mesh. The sideways, arm and lock cases (u 0.45 at most) only if their lock area is drawn differently.
- In the solved halves the web is 0.65 (final 0.82, more metal) and the longer crank window and crank slot are missing (only spring force there).
- Not replayed here: `hard_spots` stops with an error on the body's middle and on the key with its longer crank slot (it needs a clean solid; the key passed before that slot). Links: only their holes and patched notch corners show up. For those three, reach rests on `rest/reach.json` and HANDLE-EASY-MILL. HANDLE-EASY-CAD repeats both on the saved parts.
- The work folder is `C:/PX2work/wt2/w1/scratch/mill_plan` (its path is in the cache keys), copy in `C:/PX2work/scratch/backup_mill_plan/mill_plan`.
