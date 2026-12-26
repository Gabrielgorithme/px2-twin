# GUIDE-GLUE: can the bolt guide's own lugs and pockets hold it in a dry fire?

`simulated` on `assumed` inputs: DRYFIRE-HITS' bow, its 30 sets of inputs, limb E 37 GPa, cord EA 313 kN, no bolt. No dry fire and no glue joint measured. Shapes from his CAD's export px2_2026-12-25. His CAD is untouched.

    python -m docs.dryfire.guide_glue.study glued | study closed | glue | shapes | fe_lugs | loads | room | picture      (in this order; branch.py says how to get GUIDE-HOLD's code)

Three numbers in a row are typical / 9 in 10 / worst of the 30.

## 1. What is there today
| | |
|---|---|
| Long sides of the guide to the plates | 0.10 mm gap each side, 2.2 to 2.6 mm high, x -171 to -23: 679 mm2 in all. Ahead of x -23 the plates are cut back for the carriage (|y| 6.2): nothing to glue to |
| Lugs in their pockets | 0.2 mm gap sideways; **open on top** |
| Seat of one lug | only **0.6 x 0.4 mm** is flat: the pocket's two corner reliefs (1.8 mm cutter) meet almost in the middle |
| Where glue could run | up: the string passes 0.47 mm over the guide, so the joint has to be wiped flush with the plates (z 23.0). Down: the carriage's pin passes 1.90 mm under the guide, so no drop may hang there. Ahead: stop 2 mm before the carriage's groove |

## 2. Glue alone: no
`bond.py`: guide and strips as two beams with stretch, bending and shear, tied by the glue all along both sides. The strips give about 1 mm per 100 N, and the glue has to force the guide to follow, so its ends and the places the string hits carry almost everything.

| Glue, over all 679 mm2 | Stress it must stand, MPa | Shear strain it must stand at 9 in 10 |
|---|---|---|
| stiff epoxy (EA 9466, G 614 MPa) | 34 / 67 / 82 | 11 % |
| same, 0.2 mm thick instead of 0.1 | 27 / 50 / 61 | 8 % |
| tough, G 100 | 16 / 30 / 36 | 30 % |
| flexible, G 10 | 6.3 / 9.8 / 14 | 98 % |
| rubbery, G 3 | 3.6 / 5.6 / 7.3 | 190 % |
| rubbery, G 1 | 1.9 / 3.1 / 4.4 | 310 % |

What glues give on aluminium (makers' data sheets): 3M DP460 24.1 MPa on abraded metal, Loctite EA 9466 26.0 MPa with 3 % stretch at break, Loctite 648 retaining compound 18 MPa. What can be counted on is about **6.5 MPa**: 24.1 x 0.7 scatter x 0.6 at 50 C x 0.8 home work (TRIG-GLUE) x 0.8 ageing (`assumed`). Nothing is added for the speed of the blow, and the 0.1 mm gap costs nothing (the sheets test at 0.13 to 0.20).
- **Torn piece by piece, at 6.5 MPa the glue lets go completely in 30 of 30 dry fires; at the full 24.1 MPa of a fresh joint, in 15 of 30.** The guide then jumps out as today.
- Check of `bond.py`: without glue its strips sink within 5 % of GUIDE-HOLD's solid FE (2664 against 2644 um per 100 N).
- On the low side: a glue that yields before it breaks holds longer than this. The strain column is the check that does not depend on it: at 6.5 MPa it would have to stretch well over 100 %.
- On the high side: twist, and the pull across the joint, are left out.
- Glue at the lugs only: about 13 mm2 per pair for 400 N or more, 30 MPa. No.
- Coming off: 648 needs about 250 C (its sheet), which ruins the 7075-T6 plates. DP460 still holds 1.5 to 2.9 MPa at 121 C (its sheet), so heat alone does not free it. And glued on both sides, the two inner plates become one piece.

## 3. What holds: the same lugs, in pockets closed on top
The plates are two separate parts pushed together from the sides over the pins; the sear already sits trapped between them this way. So a pocket does not have to be open on top: the guide is laid in when the second plate goes on. No screw, no glue, no hole in the OutPlateV2s or the liner.

| | today | new |
|---|---|---|
| Pockets, both MidPlateV2 | open, 3.15 long, 0.6 deep | roof at z 22.05, 0.95 mm of plate left over it; 1.1 deep (|y| 4.6); rear 8.1 long, front 11.0; corner reliefs R0.6 |
| Pocket floors | on the guide's underside | 0.5 lower, same slope |
| Lugs | 3.05 long, to |y| 3.9, top z 23.0 | 8.0 long: x -168.63 to -160.63 and -37.20 to -29.20; to |y| 4.4; top z 22.00 |
| Lug ends | relief R0.6 into the bar | rear: the same, it places the guide along the bow. Front: round R2.0 instead, the bar bends most there |
| Bar | underside z 20.38 to 20.87 | 0.5 mm lower all along, one plane with the lugs |
| Seat of one lug | 0.6 x 0.4 mm | 6.4 x 0.9 and 8.0 x 0.9 mm |
| Mass | 8.5 g | 10.1 g |

(GUIDE-LUG, 12-26: the front lug is now 6.7 long, R4.0 rounds; `docs/cad/GUIDE-LUG/CHANGE_LOG.md`.)

Machining: the same set-ups as today, guide from the top, plates from the inner face. New tool: a 1.2 mm end mill for the pockets (1.7 and 2.2 mm high), corner radius about 0.2; break the plates' pocket edges 0.2. Bar stock 8.8 wide instead of 7.8. Play up and down 0.05 mm: keep it under 0.1.
**The price: the guide only comes out with one inner plate off.** With screws it lifts out in place.

## 4. Loads and stresses, play 0.05 mm (`loads.json`)
| | value | limit | u | four screws (GUIDE-HOLD) |
|---|---|---|---|---|
| Guide leaves | cannot: 0.9 mm of lug under a roof | - | - | 0 of 30 |
| Pair of lugs, front: held down | 250 / 455 / 628 N | - | - | - |
| Same, carried on its floor | 338 / 778 / 927 N | - | - | - |
| Guide, bending | 120 / 176 / 255 MPa | 276 | 0.43 / 0.64 / 0.92 | 0.30 / 0.45 / 0.53 |
| Guide round the front lug | 120 / 221 / 263 | 276 | 0.43 / **0.80** / 0.95 | screw hole 0.42 / 0.69 / 0.94 |
| Guide at the rear lug's relief | 138 / 221 / 257 | 276 | 0.50 / **0.80** / 0.93 | - |
| Lug seats, pressure | 25 / 54 / 64 | about 390 (assumed) | 0.16 at worst | - |
| MidPlateV2 round the rear pocket | 210 / 265 / 403 | 460 | 0.46 / 0.58 / 0.88 | about 1.0 at 9 in 10, see below |
| MidPlateV2 round the front pocket | 94 / 157 / 168 | 460 | 0.20 / 0.34 / 0.37 | not read |
| MidPlateV2 strip at its slot's rear end | 189 / 294 / 364 | 460 | 0.41 / 0.64 / 0.79 | 0.33 / 0.59 / 0.86 |
| OutPlateV2 strip at its slot's rear end | 172 / 309 / 453 | 460 | 0.37 / 0.67 / 0.99 | 0.37 / 0.63 / 0.92 |
| MidPlateV2 web, today's sharp shape | 423 / 629 / 861 | 460 | 0.92 / 1.37 / 1.87 | 0.77 / 1.37 / 1.87 |
| Screw | none | | | 0.38 / 0.66 / 0.98 |

- The web loads the same as with screws, so MID-WEB's rounded web (u 0.80 at 9 in 10) is needed with either; not re-solved here.
- With 0.15 mm of play the rear lug's relief goes to 0.50 / 0.88 / 1.27 and the front lug stays at 0.68 and 0.99: hence the tight play.
- **The open rear pocket is itself a weak spot.** With the strip bent, its top corner reads 1.76 times the slot's rear end (638 against 362 MPa per 100 N, sharp edge, not converged; GUIDE-HOLD's own mesh 495 against 368). Scaled from GUIDE-HOLD's 0.59 that is about u 0.8 to 1.0 at 9 in 10 with the screws. Closed, the same place reads 354 on a converged mesh.
- FE: plate corner reliefs and the guide's bending converged within 2 % on two densities. Lug root and pocket back edge are sharp in the model and do not converge (22 to 32 %); read 0.2 mm away, as the cutter's radius leaves them.
- Runs: `closed` 30 draws to 120 ms (one cut at 56, where the energy balance drifted 2 %); `glued` 30 (three cut at 61 to 69). Hits are taken as equal on both sides, as in GUIDE-HOLD; a hit on one side only would load that side's lugs more.
- Tried first: today's bar and lugs with only a roof added: guide bending 131 / 207 / 282 MPa, over yield at worst. 0.5 mm more depth without longer lugs left seats and roots too small.

## 5. Room (`room.json`)
Above the guide nothing changes: bolt, vanes, string and carriage swing keep today's gaps. Under it: carriage's pin 1.90 -> 1.40 mm; top edge of the plates' slot 1.29 -> 0.79 at the rear. Nut when it turns: 1.09 -> about 0.94 mm (hand) if the rear end is cut to full depth. Plate left under the rear pocket 0.79 mm, 0.62 at a relief: in the FE.

Sources: DP460 data sheet (overlap shear and hot strength), EA 9466 data sheet (August 2019), Loctite 648 data sheet (August 2013: 18 N/mm2 on aluminium, about 250 C to take apart). Links to the first two in `docs/handoffs/TRIG-GLUE.md` section 6; 648: https://nonprod.docs.rs-online.com/e037/0900766b81314038.pdf
