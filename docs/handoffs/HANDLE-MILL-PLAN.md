# HANDLE-MILL-PLAN: one set of final handle parts, 26 set-ups instead of about 45

## Result (session 2, 2026-12-28)
Status: continue. The shapes and the CAD list are final unless a solve says otherwise. **The strength of the final set is still not proven**: 5 of 8 handle cases are solved, one of them not converged; the knock on tongue and key, the folded lock, the arm and the long link's dog-point hole are not. Requests waited 1.5 to 2.5 h behind other tasks on Winder; four ran out of waiting time.
- **New: the whole fold passes:** all final parts, 47 positions, every pair that moves: nothing meets except pins in their own bores (0.22 mm3 at most, mesh facets). The test skips crank pin and key; `reserve.py` covers those at home and past it.
- **New, open: right half, 200 N across the grip: 267 MPa on the first mesh, 395 (u 0.86, over the 0.85 target) on the finer one: not converged.** The spot is at the edge of the down-stop face, held rigid in the model, so it may be the hold's own effect; not shown. Left half (245) and today's parts (260 / 202): coarse mesh only.
- **New: 150 N sideways, both halves:** 184 to 193 MPa, u 0.42 (today 216 to 221), one density.
- **For the CAD:** `docs/handles/fold/mill/plan/CHANGES.md` (one set of numbers, feature by feature). **For Gabriel:** `docs/handles/fold/mill/PLAN.md`.
- **Grip halves:** the best of both plans, two set-ups each, every face reached (Decisions).
- **Both locks had almost no reserve:** the key could go 0.12 mm past its drawn place, now 1.0, down and folded (from outlines; solids agree at 0.95).
- **Links:** M3 thread down to the pin's bore gives 400 MPa, u 0.87, over the target. So it ends 1.0 mm before the bore, with a dog-point screw; short link solved so: 331 MPa, u 0.72 (one density); long link not solved.
- Last known for the knock, before the slots, the neck and the crank slot changed: tongue 0.62, key 0.69, halves 0.67.
- The long link's highest spot is its set-screw hole at the **bow end** (HANDLE-MILL-REST's audit and HANDLE-EASY-CAD's spec say handle end).
- The auditor should check first: `plan/reserve.py`, `plan/fe.json`, CHANGES.md sections 1 and 5.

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
| Long link, 1950 N: smooth hole / thread to the bore / final | 360 / 400 / not solved | 460; u 0.85 | 0.78 / 0.87 / open | simulated | `fe.json` |
| Short link, 3670 N: smooth (REST) / final | 289 / 331 MPa | same | 0.63 / 0.72 | simulated, one density; the peak is about 10 mm off the threaded hole's axis, so not the thread | `fe.json` |
| Halves, 150 N sideways: left down / right down / folded | 184 / 193 / 193 MPa (drawn 216 / 218 / 221); toe moves 2.45 / 2.32 / 3.21 mm (2.43 / 2.26 / 3.25) | same | 0.40 / 0.42 / 0.42 | simulated, one density | `fe.json` side_* |
| Tongue, key, halves in the knock on the final shapes | not solved | same | open | | |
| 200 N across the grip at the toe: right, first / finer mesh | 267 / **395** MPa (drawn 260 on the first mesh); 0.6 mm under the stop face 182 / 191 | same | 0.58 / **0.86** | simulated, NOT converged, at the held face's edge (-292.4, 5.3, -21.0) | `fe.json` grip_right, grip_right_fine |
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
| Set-screw holes in no solve | solved with the thread's notch (400 MPa); thread now ends 1.0 before the bore, not solved yet |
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
1. **Winder first.** About 1.5 h of solving is left, but requests that wait lose their place when the session ends. Ask the coordinator to put these ahead (`front_pids.py` with their process numbers), otherwise the next session only waits again.
2. Solves, from the worktree, one process per case, in `docs/handles/fold/mill/plan/`: `links.py long:dog10`, `short:dog10 --fine` (u 0.72 needs its second mesh); `fe.py tongue_down`, `tongue_down --fine`, `lock_folded`, `arm_folded`. All mesh under the 250 000 cap; `arm_folded` first missed a held face and is refined there. They read `scratch/mill_plan/up_bone_<side>.brep` and `link_*_dog10.step`; if gone, `bones.py left right` first (20 min). `scratch/mill_plan/again.sh <log> <script> <args>` starts a case again when its request got lost while set aside; `fe.json` is written by several processes, so check every case is in it (a repeat comes from the cache). A client waits for the solve limit plus 62 min; the limit is now 7200 s, 3 h in all.
   `lock_folded` (from about 04:40) and `long:dog10` (from about 05:00) were still solving on Winder when their clients ended: they finish with nobody reading them. Submit them again only once `C:/PX2work/fe_cache/32ae17f5a5b8fb04/` and `.../a9b9ad927b42ceae/` have their `.frd`, or two runs write the same folder.
   **The right half's stop edge:** solve it against the bow body with real contact, or the drawn half with the same fine spot (`grip_right --fine`'s two refinements) and a third, finer mesh. If it stays over 0.85 with contact, round the stop face's front edge more; `tongue_down` has the handle on its stop too, look at the same spot there.
3. In the solved halves the web is 0.65 (final 0.82, more metal) and the longer crank window and crank slot are missing (only spring force there).
4. Then the numbers table, CHANGES.md ("not solved yet"), PLAN.md ("Not finished yet"). Second density for any u of 0.6 or more. If the tongue passes 0.85: neck back to its place and 0.5 off the key's hook front instead. If the link passes it: 1.5 mm without thread.
5. Not replayed here: `hard_spots` stops with an error on the body's middle and on the key with its longer crank slot (it needs a clean solid; the key passed before that slot). Links: only their holes and patched notch corners show up. For those three, reach rests on `rest/reach.json` and HANDLE-EASY-MILL. HANDLE-EASY-CAD repeats both on the saved parts.
