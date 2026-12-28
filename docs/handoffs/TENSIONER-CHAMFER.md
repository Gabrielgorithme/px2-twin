# TENSIONER-CHAMFER: his chamfers are back on the tensioner, and it is stronger than today's

## Result (session 2, 2026-12-28)
Status: ready.
- **Shape:** `docs/cad/TENSIONER-CHAMFER/Tensioner_chamfer.step`. His 1.0 x 45 deg edge runs again without a break on top: middle, root step, both arms, rear corners, block. Out on both arms it is **2.0 mm wide on both faces**: his was 1.0 on a 5 mm arm (20 %), the arm is 10 mm now. It narrows to 1.0 along the rear edge in one S of two R40 rounds, 12.6 mm long, and into the front blend in one straight line. No step, no bare edge on the arms.
- Same outside size (14.0 mm tall, same box), 28.52 cm3, 80.1 g (81.6 today). Both knob holes chamfered above and below; one lacked its top edge.
- **Strength paid for by leaving out the 1 mm pocket under the middle** (his `Cut-Extrude7`), whose corner governed. Governing spot now the rear corner: **359 MPa, u 0.78 at 5050 N; 381 MPa, u 0.83 at 5350 N** (limit 391).
- Room round the filled pocket corrected after the audit: **0.92 mm to the sear**, 1.14 mm to StopBlock98A (session 1 said 1.09 and 1.27, with no saved output). Now saved in `chamfer.json`; shape and strength unchanged.
- Pictures `old_new.png`, `other_edges.png`; list `OTHER_EDGES.md`; edit script `tensioner_edit.py`, all in `docs/cad/TENSIONER-CHAMFER/`.
- **Not done:** the script is **not rehearsed** (Winder's SolidWorks did not answer at 09:3x, 09:40 and 10:38); only `cad_rehearse.py check` passed.
- **Weak point, audit first:** Winder's queue was hours long, so the whole joint was solved here on a light mesh (38-39 000 nodes). On today's part that mesh reads 6-7 % **higher** than takeup.py's fine one (380 against 357, 417 against 390), so it errs on the safe side.
- The model prints 640 MPa on one line, where the handle's grip is held rigidly; not a real stress (see Numbers).

## Numbers
All in MPa, simulated, limit 391 (0.85 x 460, 7075-T6). Submodels at 0.25 / 0.12 mm driven by the light whole solve, cable 30 N down.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Rear corner, 5050 N: today / **new** | 380 / **359** (0.25 mm: 380 / 359) | 391 | 0.83 / **0.78** | simulated, two densities | `docs/dryfire/parts/chamfer.json` sub |
| Pocket corner, 5050 N: today / **new** | 417 / **220** (394 / 220) | 391 | 0.91 / **0.48** | simulated, two densities | same |
| Root, rear end, 5050 N, new | 295 (296) | 391 | 0.64 | simulated, two densities | same |
| Root, front edge, 5050 N: today / new | 238 / 203 | 391 | 0.52 / 0.44 | simulated (today: whole solve only) | same, whole |
| Round the knob, 5050 N: today / new | 295 / 277 | 391 | 0.64 / 0.60 | simulated, one density, light mesh | same, whole |
| **5350 N, new:** rear corner / root rear / front / old pocket | **381** / 313 / 216 / 233 | 391 | **0.83** / 0.68 / 0.47 / 0.51 | simulated, two densities | same |
| Same spots in takeup.py's fine solve, today | rear 357, pocket 390 | 391 | 0.78 / 0.85 | simulated | `takeup.json` |
| Real cable, 9 N up instead of 30 N down | rear corner x 0.95: 341 | 391 | 0.74 | simulated, ratio of two linear solves | `chamfer.json` arm, down |
| Normal shot, 1520 N, rear corner | 108 | 338 (fatigue, 0 to max) | 0.32 | simulated, scaled from the dry fire | same |
| Edge variants, rear corner / pocket (arm alone) | today 330 / 338; 1.0 all round 336 / 344; 2.0 out wide 330 / 337; + pocket R1.0 330 / 327; + pocket R1.5 327 / 425; **+ no pocket 320 / 187** | | | simulated, one density | `chamfer.json` arm |
| Line where the handle's grip begins (x -229.6, y 10.5) | today 355, new 640 on the line; 253 / 244 at 0.6 mm; 232 / 230 at 1.0 mm | | the line never converges: the face is held rigidly up to it | simulated | `chamfer.json` grip |
| That line with the grip ending 2 mm earlier (arm alone) | today 182, new 163 | 391 | 0.42 | simulated, one density | `chamfer.json` held |
| Room round the metal that fills the pocket | **0.92 mm to the sear** (launch, sample 220 of the firing cycle); 1.14 mm to StopBlock98A at rest. Same at 1.0 and 0.5 mm point spacing | 0 | 0.92 mm | simulated, two densities, mesh set px2_2026-12-27 | `docs/dryfire/parts/chamfer.json` clear (`chamfer.py clear new`) |
| Today's part beside the pocket, same check | 0.83 mm to the sear, same instant | 0 | 0.83 mm | simulated, one density | same |
| Inside corners a cutter cannot make | 14 marks, the same 14 as today; no new one | | | simulated | `tools/inside_corners.py --axis y` |

His own sizes, read from his features: `Chamfer1` 1.0 x 45 deg (records in `docs/cad/CAD-A3.md` section 2, `docs/tens_resolve/fillet/readback_2026-12-21.json`; same on the 30 Nov and 7 Dec exports). His CAD today is the 12-26 file (SHA-256 d088c57d...), so `Tensioner_hole.step` was the start.

## Decisions
- 2026-12-28 Decided: 2.0 mm on the arms, both faces; alternatives 1.0 all round, 1.5; why: his own proportion, and it costs no strength (330 against 330 MPa).
- 2026-12-28 Decided: fade of two R40 rounds; alternative R20 (9 mm long); why: R20 showed as a kink in the picture. R20 and R40 give the same stress.
- 2026-12-28 Decided: no pocket under the middle; alternatives corner R1.0 (-3 %), R1.5 (worse, its edge runs out); why: takes away the governing spot, less machining, 0.92 mm of room left to the sear, and today's plate beside the pocket is already closer (0.83 mm), so the fill does not govern. No file says what his pocket was for; Gabriel is told, not asked, as it only adds margin and is not visible from above.
- 2026-12-28 Decided: solved the joint here on a light mesh, with today's part as control, and withdrew my own Winder requests; alternative wait for the queue; why: about 10 solves stood ahead.
- 2026-12-28 Decided: no added set-up: the top edges are cut from above, the lower ones from below, as today, with a 45 deg chamfer mill following the sketch's line.

## Next steps
For TENSIONER-CHAMFER-CAD:
1. Rehearse `tensioner_edit.py` first. Its directions (`SIDES`) come from the API's description, untried; volume and edge-length asserts stop a wrong one.
2. SolidWorks may refuse the wide cut where it lies in `Chamfer1`'s own plane (past the fade). Then end the sketch exactly at the fade's end.
3. Compare the saved part with the STEP: 0.02 mm. The STEP's -y half is stored as B-splines (gmsh's mirror), same shape.
4. The washer under the arm is R12 and the flat there now R11.5 at the nearest place: up to 0.5 mm of washer hangs over the chamfer; it is in the solve.
5. If Winder is free: `python -m docs.dryfire.parts.chamfer whole new_5050 new_5350`, then `sub` for both, for the fine mesh.
