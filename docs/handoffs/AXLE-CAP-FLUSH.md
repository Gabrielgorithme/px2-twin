# AXLE-CAP-FLUSH: the axle can sit in one solid clamp, no cap and no screws; a keyed cap is the second way

## Result (session 1, 2026-12-28)
Status: ready. No CAD touched. Everything simulated unless marked; the solves are my own contact solver reading CalculiX's decks (on today's M3 it gives u 1.10 where CalculiX gave 1.14, so it may read about 4 % low). **CalculiX has not confirmed the new shapes: Winder's queue did not reach them.**
- **For the coordinator: picture `docs/cards/AXLE-CAP-FLUSH_options.png` (today, A, B). Sentence for Gabriel: "I'd take A: each clamp becomes one solid piece round the axle, with no cap and no screws; it holds a shot without a bolt, weighs a little less, and the whole tip slides off the limbs once the string and cables are off."**
- **A, no cap:** metal round the axle u 0.55 in a dry fire, 0.33 in the shot; bore wall in the shot u 0.68 (two meshes, 1 % apart).
- **B, keyed cap:** a 12 wide insert in a channel, two M4x8 set screws lengthwise in the seams. Screw joints u 0.53 / 0.32, a mean per mm of screw. The thread ends peak above that and were modelled as bonded: B is less proven than A.
- **C, today's cap deeper, M3x10 sunk level:** u 0.85 (0.89 if my solver reads low), on the target with nothing to spare, and the heaviest. Not in the picture.
- **Not perfect in any of them:** small dents where the axle's ends press (A at the bore's edge: 4 to 5 mm3 over 0.1 % strain, against 8 in his cap today), and the limb slot's face over the bore at u 0.87 to 0.94, over the 0.85 target. Today's clamp has the same spot at 0.94; Gabriel accepted that mark on 12-23. The dent at the bore's edge is not among what he accepted by name.
- Auditor first: the support along the axle in `model.py` (`closed_case`), then `bore_marks` in `quick.json`.

## Numbers
Per clamp (four on the bow). Dry fire 4750 N, shot 2020 N per axle. J: bolt energy against today, from LIMBCLAMP-ONE's 0.0134 J per gram per side.

| | Today, M3 | M4 raised (FRONT-SAFE) | **A: no cap** | **B: keyed cap** | C: M3x10 sunk |
|---|---|---|---|---|---|
| Sticks out | no | heads 4 mm | no | no | no |
| Dry fire, governing u | 1.14 screw | 0.79 / 0.72 screw (friction 0.1 / 0.2) | 0.55 metal round the axle | 0.53 screw joint, mean | 0.85 screw at friction 0.1, 0.80 at 0.2; my solver may read 4 % low |
| Slot face over the bore, dry fire (accepted mark) | 0.94 | not read | 0.87 / 0.94 (two meshes) | 0.90 / 0.94 | 0.85 |
| Shot u | 0.58 | 0.59 | 0.68 bore wall, fatigue | 0.32 screw joint, mean | 0.61 screw, yield |
| Parts + screws | 2 + 2 | 2 + 2 | **1 + 0** | 2 + 2 | 2 + 2 |
| Milling set-ups | 4 | 4 | **2** | 3 | 4 |
| Grams | 15.0 | 17.0 | **14.4** | 16.3 | 18.6 |
| Bolt energy | - | -0.05 J | +0.02 J | -0.03 J | -0.10 J |
| Room to cam / string / cable | 0.40 / 1.86 / 1.30 | not checked | 0.40 / 1.63 / 1.37 | 0.40 / 1.63 / **1.24** | 0.40 / 1.55 / **1.25** |
| Goes together | cap last, on the limb | same | tip built first, slid on | insert last, screws from outside | as today |

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| A, skin of the nose, dry fire | 242 / 251 MPa | 460 | 0.55 | simulated, two densities | `docs/axle_cap_flush/quick.json` |
| A, skin of the nose, shot | 112 / 106 MPa | 338 (25 000) | 0.33 | same | same |
| A, tension at the bore wall, shot, edge round R1.0 | 231 / 229 MPa | 338 | 0.68 | same | same |
| Same with R0.6 | 263 / 360 MPa | 338 | up to 1.06: rejected | same | same |
| A, bore's edge, dry fire: over 0.1 % / over 1 % | 5.0 / 0 and 4.0 / 0.3 mm3 | today's cap 8.1 / 2.1 | about half | same | same |
| A, blind end of the bore, dry fire, over 0.1 % | 9.7 / 10.1 mm3 | today 12 to 13.6 | dent, accepted kind | same | same |
| A, 2.0 floor with 743 N of axle end on it as well | 334 MPa tension; 417 at the dent | 460 | 0.73; 0.91 | simulated, one density | same, `:end` |
| B, worst mm of screw joint, dry fire / shot | 435 / 193 N/mm, 246 / 109 MPa bearing | 460 / 338 | 0.53 / 0.32 | simulated force, hand stress, one density | same, `seam` |
| B, metal at the thread ends, dry fire | up to 11 % strain, about 1 mm3 over 1 % | - | not judged: bonded, sharp ends | simulated | same |
| C, M3x10 12.9 tightened to 2450 N, friction 0.10 | 936 MPa (pull 2880 N, bending 337 MPa) | 1100 | 0.85 | simulated, one density for this shape | same |
| C, M3x8 tried first, finer mesh | 1026 MPa | 1100 | 0.93: rejected | simulated, not converged | same |

**Why today's cap exists, and what replaces it.** The cap lets cam and axle lift out with the clamps still on the limbs, and lets the half seat be milled from the side. With A:
- **On:** bearing and axle in the cam, a clamp over each end, then the set slides 24 mm on to both limbs and the two cross dowels go in. String and cables go on after.
- **Off:** string and cables off first, dowels out, the set slides back. Nothing but the limbs is within 25 mm of it in his CAD (27 December), so both clamps move together.
- **Loops on their posts:** both eyes pass the nose with the cam turned, best room 2.0 mm (string) and about 5.6 (cable). This replaces "take the caps off" in the string sheet.
- **What keeps the axle in:** the 2.0 floor of each blind bore. A 2.0 drift hole, off centre, pushes a stuck axle out.
- **Making it:** bore 6.05, 8.5 deep, interpolated from the cam's face, edge rounded R1.0, nose cut in the same set-up; pocket and outline from the mouth's side. No wider than 6.05: 6.10 doubles the axle's lean.
- **Dowels** now come out for service: hold them with retaining compound.
- **AXLE-PLAY:** no handoff yet. Bore 6.05 and floor position are unchanged, so its end stops and lean do not move. The clamp can no longer pinch the axle; it did not before either (6.00 in 6.05).

## Decisions
- 2026-12-28 Decided: A and B go to Gabriel, C stays in the table; alternatives show all three; why: C has no margin and is the heaviest.
- 2026-12-28 Decided: bore edge R1.0; alternatives none, R0.6; why: R0.6 reaches the fatigue limit on the finest mesh.
- 2026-12-28 Decided: foot 2.5 longer, away from the cam; alternative 1.0 floor; why: the floor carries the axle's end.
- 2026-12-28 Decided: clamp held along the axle at one corner, as in FRONT-SAFE's model; alternative a patch at the limb's edge, tried; why: the patch took the bending and made the dents vanish. Those runs were thrown away.
- 2026-12-28 Decided: dropped on hand sums: axle out sideways (groove in a wall already at u 0.74), sunk M4 (cap 22 wide on a 20 clamp), a step against leaning (its fit gap exceeds the slide it must stop).

## Next steps
Before A or B is cut, whichever Gabriel picks:
1. CalculiX check of A, queued on Winder: `python -m docs.axle_cap_flush.model closed:dry:2.0:round1.0` (folder `b266deffd5d478b8` in the FE cache if the queue has run it), then `closed:shot:1.4:el:round1.0`.
2. B only: a 0.5 chamfer on the corner by the cable, to win back the 1.30 (now 1.24, not drawn), and a solve with real thread contact.
3. The CAD edit belongs with LIMBCLAMP-ONE's clamp; the string sheet's step "take the caps off" changes with it.
