# HANDLE-MILL-PLAN: one set of final handle parts, 26 set-ups instead of about 45

## Result (session 3, 2026-12-28)
Status: continue. Shapes and CAD list are final unless one of two running checks says otherwise. **Every strength case is now solved on the final shapes and all are under 0.85** (assumed 400 N knock; simulated). Two results at u 0.60 or more still lack a converged second mesh.
- **Knock, handle down, real contact:** tongue u 0.65, key 0.71, halves 0.68. First mesh only; the earlier shapes gave 0.62 / 0.69 / 0.67 on two meshes within 2 %.
- **Long link, the tightest part: 379 MPa, u 0.82**, two meshes within 1 %, with its set-screw holes turned from 30 to **40 degrees** off the arm (30: 0.89, over the target). New for the CAD.
- **Short link: 332 MPa, u 0.72**, two meshes within 0.3 %.
- **Right half's stop edge, 200 N across the grip:** the 395 MPa came mostly from holding the face rigid. With real contact 274, then 318 MPa on the finer mesh (u 0.69): **not converged**, a third mesh is owed. Limit for 0.85: 391.
- Folded lock u 0.45 at most (with the 1.17 by hand), arm 0.39, 150 N sideways 0.42 (one density).
- Unchanged from before: whole fold passes with all final parts, 47 positions; both locks have 1.0 mm of key travel left (0.12 drawn); 26 set-ups instead of about 45; every face of both halves reached.
- For the CAD: `docs/handles/fold/mill/plan/CHANGES.md`. For Gabriel: `docs/handles/fold/mill/PLAN.md`.
- To check first: `plan/fe.json` (tongue_down, link long dog10ma40 and fine, grip_right_stop and _fine), CHANGES.md sections 1, 5 and 6.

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
| Knock, handle down: tongue / key / halves | 300 / 325 / 312 MPa (before the last changes 286 / 319 / 307) | same | 0.65 / 0.71 / 0.68 | simulated, contact; first mesh only | `fe.json` tongue_down |
| Folded lock (562 N): key / halves / long link | 175 / 149 / 160 MPa | same | 0.38 / 0.33 / 0.35; x 1.17 as HANDLE-EASY-MILL: 0.45 / 0.38 / 0.41 | simulated, one density; one hold at the butt that should carry nothing takes 50 N (9 %) | `fe.json` lock_folded |
| Arm folded: halves / long link / key | 178 / 93 / 48 MPa | same | 0.39 / 0.20 / 0.11 | simulated, one density | `fe.json` arm_folded |
| 200 N across the grip at the toe, right half: stop as real contact, first / second mesh | 274 / 318 MPa | same | 0.60 / 0.69 | simulated, NOT converged (+16 %); at the stop face's front corner (-292.9, 6.9, -21.0). With that face held rigid: 267 / 395, the hold's own effect | `fe.json` grip_right_stop, _fine |
| Same, left half | 245 MPa (drawn 202); toe moves 0.493 mm (0.491) | same | 0.53 | simulated, one density, same spot, so not reliable | `fe.json` grip_left |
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
1. Winder, two solves (key: folder in `C:/PX2work/fe_cache/`). They were sent from `C:/PX2work/wt2/w1`, whose path is in the key, so its `scratch/mill_plan` must stay:
   - `tongue_down --fine`, 546feac950ed2748: was solving at the end, with no client now. When its folder has a complete `.frd`, read it: `python docs/handles/fold/mill/plan/orphan.py fe tongue_down --fine` (writes `fe.json`; tested on long:dog10ma36). If it never comes, `fe.py tongue_down --fine`.
   - `grip_right_stop --third`, 5daa098d1e8732ff: was waiting, its request ended with the session: send again, `python docs/handles/fold/mill/plan/fe.py grip_right_stop --third`. Another worktree needs `C:/PX2work/wt2/w1/scratch/` (mill_plan, rest and the other handle folders) copied into its own `scratch/` first.
   Both took 20 to 45 min with Winder busy.
2. Stop edge: within 5 % of 318 is converged. Still rising but under 391: say so, name it a contact edge. Over 391: a larger round on the stop face's front edge, and its two side edges at |y| 4.2 and 6.9 broken by R0.5. Then `grip_left_stop` with its second mesh too (left half: 245 MPa on the rigid hold only).
3. Tongue, key, halves: within 5 % of 300 / 325 / 312 MPa, done. If the tongue passes 0.85: neck back to its place and 0.5 off the key's hook front instead.
4. Then this Result, the table's rows and the two "still" sentences in PLAN.md ("In short").
5. In the solved halves the web is 0.65 (final 0.82, more metal) and the longer crank window and crank slot are missing (only spring force there).
6. Not replayed here: `hard_spots` stops with an error on the body's middle and on the key with its longer crank slot (it needs a clean solid; the key passed before that slot). Links: only their holes and patched notch corners show up. For those three, reach rests on `rest/reach.json` and HANDLE-EASY-MILL. HANDLE-EASY-CAD repeats both on the saved parts.
