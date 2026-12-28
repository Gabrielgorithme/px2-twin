# FEWER-SCREWS: today's front limb holder bends past yield, a thicker one fixes it with both screws kept; three other screws can go

## Result (session 1, 2026-12-28)
Status: ready.
- **Told first: today's front limb holder is over yield, with both cushions.** 2.5 mm of 6061 at its middle: 299 MPa with a medium cushion (u 1.08 of 276), 440 with the hardest (u 1.59; 424 on the coarser mesh, 3.6 % apart), more at the screw hole's edge (450 / 599). With one cushion alone, hardest: 380 (u 1.38). With the hardest it is there at rest already. Cushion stiffness was never measured: it decides how far over.
- **Front holder, one screw: no.** Two screws stay. One M4 in the middle passes less well (hole edge u 1.04, clamping falls to 1.25 kN), and if it breaks the cushions can throw the holder (about 12 g, at most 1.1 J); nothing holds it a second time.
- **Fix, both screws kept:** middle 4.5 instead of 2.5 (6 mm plate, same one-sided milling), arms 2.7, 7075, cushion 2.3 taller. Hardest cushion: **u 0.82 (0.84 coarser)**, medium u 0.48. Script ready.
- **Bolt hold bracket: yes**, two in line; its ear corner is over yield in the worst dry fire either way (u 1.16, today 1.23). **Body front: yes**, a 3 x 24 pin and one M3. **Lever's middle arm: yes**, the rear screw alone, with LEVER-RING's shape; side push u 0.37. When the lever snaps back (upper bound) the neck by the rear pin is over yield with one screw or two alike: 592 / 591 MPa, u 1.29 / 1.28.
- **For BOW-EDITS-CAD's riser:** both front M4 holes 6.0 deep, thread full to 5.5 at least; M4 x 10 **12.9**, 2.4 N·m, threadlocker; the riser's two long edges under the holder broken 0.6.
- Four edit scripts in `docs/cad/FEWER-SCREWS/`, never run (this task has no SolidWorks). No CAD changed.
- Auditor first: the contact model `front.py` (cushion pressed by the limb, not a force), and that 1.10 mm covers full draw, shot and dry fire.

## Numbers
FE in CalculiX, contact and friction 0.15, tightening 2.7 to 3.1 kN reached; elastic. Cushion stiffness, friction and tightening assumed. "Hardest" and "medium" are the pushes of FE-RISER's 100 and 50 MPa cushions.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Today, both cushions, medium: push / holder ≥ 0.5 mm from corners and contact / hole edge | 416 N / 299 / 450 MPa | 276 yield 6061 | 1.08 / 1.63 | simulated, one density | `docs/fe/fewer_screws/front_results.json`, `today:both:2690:el26:a` |
| Today, both, hardest | 633 N / 440 (424) / 599 (595) MPa | 276 | 1.59 (1.54) / 2.17 (2.16) | simulated, two densities (coarser in brackets) | same, `el52:a`, `el52:c` |
| Today, one cushion alone, hardest | 555 N / 380 / 514 MPa | 276 | 1.38 / 1.86 | simulated, one density | `today:one:2690:el52:c` |
| Today at rest, both, medium / hardest | 224 / 337 MPa | 276 | 0.81 / 1.22 | simulated | same rows |
| Push per cushion on a rigid holder, soft to hardest: full draw / shot / dry fire | 192 / 198 / 206 N to about 700 | - | - | simulated, stiffness assumed | `loads.json` |
| **New holder**, both, hardest: hole edge / arm corner | 379 (388) / 345 (357) MPa, push 765 N | 460 yield 7075; target 0.85 | **0.82 (0.84)** / 0.75 (0.78) | simulated, two densities | `pock3_two:both:2690:el52` |
| New holder, both, medium: hole edge | 222 MPa, push 431 N | 460 | 0.48 | simulated, one density | `pock3_two:both:2690:el26:c` |
| New holder, one cushion alone, hardest | 305 MPa | 460 | 0.66 | simulated, one density | `pock3_two:one:2690:el52:c` |
| New holder, 25 000 shots, each between rest and the worst instant | 288 to 379 MPa at the hole edge | 338 for 0 to max | 0.50 | hand (Goodman, strength 524 assumed) on simulated | `pock3_two:both:2690:el52:a` |
| One M4, the spec's shape (middle 4.5, arms 3.0, 7075), hardest: hole edge / clamping left | 480 MPa / 1250 of 2890 N | 460 | 1.04 | simulated, one density | `mid2_one:both:2690:el52:c` |
| One screw breaks: energy in the cushions, thrown speed | 1.1 J, 13 m/s at most | - | - | hand, upper bound | `hand.json` |
| M4, two per holder: outside load each in shot and dry fire | 416 medium, 633 hardest; new holder up to 765 N | - | - | simulated | `front_results.json` |
| M4: pull it adds / clamping left at 2.8 kN / swing per shot | 90 N / 2.1 kN / ±4 MPa | - | opens at none | simulated | same |
| M4 at the hardest tightening (4.1 kN) | 594 MPa | 12.9: 1100; 8.8: 640 | 0.54; 0.93 | hand | `hand.json` |
| Riser thread, M4 x 10 in 5.5 | 80 MPa | 265 | 0.30 | hand | `hand.json` |
| Bracket, 280 N dry fire (worst of 30), three screws / two in line: plate off the heads | 238 / 224 MPa | 193 yield | 1.23 / 1.16 | simulated, one density | `bracket_results.json` |
| Same, inner corner at the ear, sharp in the model | 607 / 563 MPa | - | not a margin | simulated | same |
| Same, pull on the screws | 456, 676, 426 / 410, 720 N | thread about 5600 N | 0.13 | simulated | same |
| Front pin, 1720 N dry fire all on it: shear / pressure in lock / tear-out | 162 / 82 / 41 MPa | 800 / 276 / 159 | 0.20 / 0.30 / 0.26 | hand, load upper bound | `hand.json` |
| Clamping left by the one M3 at 1 N·m | 1.7 kN | - | - | hand | `hand.json` |
| Middle arm, one screw, 120 N sideways on the grip while cocking: stress / halves open at the crank | 168 MPa / 0.29 mm (screw not tightened; the lever's arms stop it at about 0.2) | 460 | 0.37 | simulated, one density | `midarm_results.json`, `one:side:2.8` |
| Middle arm, lever snaps back 2708 N (upper bound), one / two screws: neck by the rear pin | 592 / 591 MPa | 460 | 1.29 / 1.28 | simulated, one density, elastic | same, `one:snap:2.8`, `two:snap:2.8` |
| Same: halves open in mid-span, one / two screws | 0.26 / 0.11 mm | nearest part 1.05 mm (LEVER-RING) | - | simulated, same | same |
| Front tie screw beside its hole, 25 December export | 2.15 mm | 0 | - | from the export; live read left to the script | `midarm_edit.py` prints it |

**Holder in the shot and dry fire.** The limb presses the cushion by a set distance, so the push hardly changes: 0.87 mm at rest, 1.10 at the worst solved instant of full draw, shot and dry fire. 5 of 67 dry-fire instants didn't solve; their bound is 1.37 mm (medium), about a quarter more push: today's holder is then further over, the new one at about yield at the hole edge with the hardest cushion, u 0.6 with the medium.

**If the one screw came loose at full draw** (reasoned): the cushions let go after about 1.6 turns with 4 mm of thread still in, so nothing flies; the limbs stay on the rear holder and post, string and cables stay tight. But the limb then has no front stop, and the screw can work right out in later shots. If it breaks, the holder flies. The spec says: then keep two.

**Room.** Nothing stands within 40 mm outside the holder on the 25 December export except its own screws; strings, cables and limbs move on the other side; the folded handle ends 23.5 mm from the middle, the holders start at 55 (RISER-FLAT).

**Shapes read:** the holder drawn here equals his CAD part to 0.001 mm³; the live files of holder, cushion, bracket, slot master, Tensioner and middle arm have their recorded hashes.

## Pictures, today against proposed
`docs/cad/FEWER-SCREWS/`: `front_holder.png`, `bracket.png`, `body_front.png`, `middle_arm.png` (made by `pictures.py`).

## For BOW-EDITS-CAD (POSTS-SCREWS-CAD), each on a copy first
1. `holder_edit.py`: holder `D1@Boss-Extrude1` 4 → 6, `D1@Cut-Extrude3` 1 → 3.3, 7075, R0.5 inner corners; cushion 7.5 → 9.8, stud neck 3.1 → 2.8; four M4 x 8 → M4 x 10. Holder 2340.0 → 2816.0 mm³.
2. Riser: holes and broken edges above, with RETAINER-FLAT's flat pocket (7.35 mm metal, so 1.35 stays under a 6.0 hole).
3. `bracket_edit.py`: bracket 1307.39 → 1344.22 mm³, Tensioner +25.04. The front screw is bought as M3 x 6 countersunk: the 8 long one touches the inner plates' top.
4. `front_pin_edit.py`: one number, `D2@FrontBolts` 3.2 → 3.0 in the slot master; ream 3H7 with the other body pins, a hand clamp on the lower corner while drilling. Kept in by BODY-PINS' bond and punch dents (rough guess 92 N per end); comes out with a 2.5 punch, dents redone after.
5. `midarm_edit.py`: left +31.7, right +148.8 mm³. `midarm_touch_edit.py` of TRIGGER-TOUCH checks for the front hole: run it before this one.
Sketch-quality, edit-test and patch-audit tables come from that session: they need SolidWorks.
Lists: M4 x 8 −4, M4 x 10 12.9 +4, M3 x 8 countersunk −1, M3 x 25 −1, M3 nut −1, 3 x 24 dowel +1, M3 x 8 −1. Both holders fit in the offcut of the rear holders' 12 mm 7075 plate (P45).

## Decisions
- 2026-12-28 Decided: finish the study after finding today's holder over yield; alternatives stop there; why the fix needs the same model, and it is told first.
- 2026-12-28 Decided: the limb presses a modelled cushion; alternatives a fixed force (as FE-RISER); why the holder bends away 0.4 to 0.9 mm at its ends, and a stiffer one takes more push (633 N today, 869 at 1 mm more everywhere).
- 2026-12-28 Decided: two screws, middle 4.5, arms 2.7; alternatives +1 mm everywhere (hole edge u 1.32: stiffer arms take more push), arms 3.0 (u 0.88), one screw (u 1.04 and no second hold); why the only one under 0.85, still milled from one side. Geometry fix without asking (Gabriel 12-21); he is shown old against new.
- 2026-12-28 Decided: two densities for the governing case, one for the rest (lock, "Precision"); the second is 1.35 times coarser, as Winder's queue never reached the finer one.
- 2026-12-28 Decided: the front tie screw goes; alternatives keep it; why it doesn't change the neck's stress, only 0.15 mm of opening for an instant.
- 2026-12-28 Decided: bracket's two screws in line; alternatives keep three; why slightly less stress, and no screw tip at the inner plates.

## Next steps
None for this task. Not solved, both there today and not made by fewer screws: the bracket's ear corner (dry fire) and the middle arm's neck beside the rear pin (snap back) are over yield under their upper-bound loads. The cushion's stiffness needs a measurement.
