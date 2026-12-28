# HANDLE-MILL-PLAN: one set of final handle parts, 26 set-ups instead of about 45

## Result (session 4, 2026-12-28)
Status: ready. One set of final shapes that fold, hold and can be cut. Knock (400 N at the toe, assumed) and every other load simulated on them; all under the 0.85 target; one spot, the stop edge, is not shown to be converged (below).
- **Knock, handle down, real contact, two meshes within 3 %:** hook 304 MPa u 0.66, key 318 u 0.69, halves 313 u 0.68.
- **Long link, the tightest part:** 379 MPa, u 0.82, two meshes within 1 %; its set-screw holes now 40 degrees off the arm. **Short link** 332, u 0.72, within 0.3 %.
- **Stop face, 200 N across the grip: the one open spot.** Its outer edge is a sharp corner pressed on a flat; the peak never settled (right half 274, 318, 350 MPa on three meshes; left 274, 315). It now gets a **0.5 round**, cut in the same clamping: right half **317 MPa, u 0.69**, left **352, u 0.77**, finest mesh, one density each. The halves are near mirrors here, so the 11 % between them is mesh scatter, and how much the round helps is not proven. **Open: the second mesh of both** (Next steps); the grip halves are not drawn before.
- Folded lock u 0.45 at most (with the 1.17 by hand), arm 0.39, 150 N sideways 0.42 (one density).
- Whole fold with all final parts, 47 positions: nothing meets; both locks have 1.0 mm of key travel left (0.12 drawn); 26 set-ups instead of about 45; every face of both halves reached. The 0.5 round came after these runs; it only takes 1.5 mm3 away.
- For the CAD: `docs/handles/fold/mill/plan/CHANGES.md`. For Gabriel: `docs/handles/fold/mill/PLAN.md`.
- To check first: `plan/fe.json` (tongue_down and _fine, grip_*_stop*, grip_*_edge*, link long dog10ma40), `broken()` in `plan/fe.py`, CHANGES.md sections 1, 5, 6.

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
| Long link, 1950 N: thread to the bore, 30 deg / 1.0 without thread, holes at 30 / 36 / **40** / 44 deg | 400 / 410 / 398 / **376** / 382 MPa; 40 deg finer: **379** | 460; u 0.85 | 0.87 / 0.89 / 0.87 / **0.82** / 0.83; finer **0.82** | simulated, one density but the 40; the 30 without the start spot's shape | `fe.json` link long * |
| Short link, 3670 N: smooth (REST) / final | 289 / 332 MPa (coarser 331) | same | 0.63 / 0.72 | simulated, two densities within 0.3 %; the peak is 10 mm off the threaded hole's axis, so not the thread | `fe.json` |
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
| Set-screw holes in no solve | solved with the thread's notch: thread ends 1.0 before the bore, long link's holes 40 degrees off the arm: numbers above |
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
- 12-28 Decided: tongue_down's mesh coarser on the grip below z -60 (and 10 % overall in its second mesh); why: 2 300 nodes over Winder's cap; the judged spots keep their sizes.
- 12-28 Decided: the fold runs on meshes thinned within 0.004 mm; why: the knurl's 1.1 million triangles kept it from finishing, and 0.004 is far under the 0.2 mm gaps.
- 12-28 Mistake, corrected: my first neck stood 8.7 mm3 inside the bow piece; seen in the picture, trimmed flush, solves restarted.

- 12-28 Decided: long links' set-screw holes 40 degrees off the arm (30 before), with a 3.2 start spot at the bow end; alternatives 36 (398 MPa), 44 (382), 1.5 without thread; why: lowest, still one tilted set-up, the hex key gets at all of them (`keyreach.json`). Handle end now 10.3 deep: M3x5 and M3x3.
- 12-28 Decided: the stop face judged with real contact, not a rigid hold; why: a hold's edge gives a number that only grows with the mesh.
- 12-28 Decided: R0.5 on the stop face's outer edge, both halves; alternatives leave it and call it a contact edge, a bigger front round; why: a sharp edge makes the peak endless, the round is cheap and in the same clamping. Its inner edge (|y| 4.2) stays: 200, 234, 226 MPa, settled.
- 12-28 Checked: tongue_down warns "equilibrium 43 %": bookkeeping. Nodes shared by two holds are counted twice; without FIX3's x and z the reactions equal the load (187.9, 68.4 N). HANDLE-EASY-MILL's accepted solves say the same.
- 12-28 Solves 36 and 44 lost their clients; read from Winder's finished files, deck written again and equal within 1e-5 N.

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

Both requests (clients 11724 and 11348, now closed) are set aside in Winder's queue by the coordinator; if one never comes, send it again: `fe.py <case> <mesh>` with WORK set to `C:/PX2work/wt2/w1/scratch/mill_plan` (as orphan.py does). 30 min each in Winder's long lane. Then fill the row above and the sentence in PLAN.md.
- In the solved halves the web is 0.65 (final 0.82, more metal) and the longer crank window and crank slot are missing (only spring force there). `up_bone_<side>.brep` has no R0.5 on the stop edge; `edge_<side>_*.brep` in `scratch/mill_plan/fe` has it.
- Not replayed here: `hard_spots` stops with an error on the body's middle and on the key with its longer crank slot (it needs a clean solid; the key passed before that slot). Links: only their holes and patched notch corners show up. For those three, reach rests on `rest/reach.json` and HANDLE-EASY-MILL. HANDLE-EASY-CAD repeats both on the saved parts.
- The work folder is `C:/PX2work/wt2/w1/scratch/mill_plan` (its path is in the cache keys), copy in `C:/PX2work/scratch/backup_mill_plan/mill_plan`.
