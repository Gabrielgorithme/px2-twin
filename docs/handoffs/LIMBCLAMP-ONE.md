# LIMBCLAMP-ONE: yes, the limb clamp can be one piece; 8.2 g less per clamp, new end less stressed than today's

## Result (session 1, 2026-12-27)
Status: ready.
**Yes.** The slot's open end is closed by a 2.0 mm metal wall; the plastic spacer, two M4, nuts and washers go (28 loose pieces).
- **Squeeze:** none is lost. The spacer (5.10) is as thick as the slot, the limb is 5.00: tight screws press the spacer, not the limb. It ties the open walls and stops sideways turning; the metal end does both.
- **Weight:** 12.1 g against 20.3 g per clamp, 16.4 g per side.
- **Strength:** same model, same 4750 N dry fire: new end 174 MPa (today's open end 222), axle-side wall 340 (350), marks at the bore as today. Nothing below z 10 changes.
- **Limb in the closed pocket** with its play, dry fire with the axle's twist: new end 123 MPa; it presses the limb's edge with 113 MPa, less than the mouth's flat edge does (234), which is there today. Against an assumed 120-150 MPa that is u 0.75-0.94, the weakest point of the yes: one density, one case, an upper value; the shot and today's clamp were not solved in this model.
- **Shot, 190 gr:** 14.3 -> 14.6 J, axle 1509 -> 1339 N. **Dry fire:** cable +8 N in 5050, axle -270 N.
- **One load rises every shot:** the string's second swing, 634 -> 804 N (mean of five bolts, 186-194 gr). It touches the string's loops and the cam's string post, u 0.62 at 872 N (estimate).
- The model holds one node to keep the clamp from turning; 561 MPa there is that support, not the clamp, and is left out (2 mm ball, both shapes).
Nothing changed in the CAD, limits or checks. Solids: `docs/limbclamp_one/clamp_new.step`, `clamp_new_lower.step`. Picture: `docs/cards/LIMBCLAMP-ONE_old_new.png`.
Audit first: `clamp.py` against the CAD export, then `joint.json`.

## Numbers
All simulated on assumed inputs (limb E 37 GPa, string stiffness) unless said. Old -> new. Loads per side.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Clamp with what holds the slot | 20.3 -> 12.12 g | as light as strength allows | -8.2 g | CAD volume x density | `clamp.json` |
| New metal outside today's clamp + spacer | 65 mm3, all inside the old outline; top z 22.58 -> 17.10 | no clearance smaller | - | CAD export | `clamp.json` |
| 30 x 5 limb (R2.5 edges) in the pocket | 0 mm3 of overlap, play 0.10 / 0.10 | goes in | - | CAD export | `clamp.json` |
| New end, dry fire 4750 N | 222 -> 174 MPa (169 coarse) | 460 yield | u 0.48 -> 0.38 | two densities, 3 % | `joint.json` |
| Axle-side wall, dry fire | 350 -> 340 MPa (340 coarse) | 460 | u 0.76 -> 0.74 | two densities, <1 % | `joint.json` |
| Wall by the bore, dry fire, plastic strain at a node | 0.45-0.64 -> 0.59-0.61 % | one dry fire, no fracture; mark accepted 12-23 | as today | two densities, local peak not converged | `joint.json` |
| Pocket face over the bore, plastic strain in an element | 0.06-0.10 -> 0.03-0.05 % | mark accepted 12-23 | as today | same | `joint.json` |
| Highest stress in the shot, wall by the bore, 1815 N | 209 -> 208 MPa | 338 at 25 000 cycles | u 0.62 | one density | `joint.json` |
| New end in the shot, 1815 N | 122 -> 62 MPa | 338 | u 0.36 -> 0.18 | one density | `joint.json` |
| New end, limb in contact, dry fire + twist 22 400 N mm (upper value) | 123 MPa | 460 | u 0.27 | one density; a held limb node takes 179 N, 7.5 % of the load | `pocket.json` |
| Limb's edge against the new end, same case | 113 MPa pressure, 88 MPa compression in the limb | 120-150 across the fibres (assumed) | u 0.75-0.94 on the pressure | one density though over u 0.6; reads high: limb too stiff across its fibres, twist an upper value | `pocket.json` |
| Mouth's flat edge on the limb, same case | 234 MPa pressure | in today's clamp too | - | one density | `pocket.json` |
| Corner of the limb's end on the pocket floor, same case | 483 MPa pressure at one point | in today's clamp too | not judged | one density, local peak | `pocket.json` |
| Limb's edge in the shot | about 50 MPa | 120-150 (assumed) | about u 0.4 | estimate, scaled by load and twist | - |
| Bolt energy 154 / 190 / 250 / 400 gr | 13.2 / 14.3 / 14.6 / 15.1 -> 13.6 / 14.6 / 14.9 / 15.5 J | 11 target | +0.3 to 0.4 | simulated | `shot.json` |
| Bolt speed 190 gr | 48.2 -> 48.7 m/s | - | +1 % | simulated | `shot.json` |
| Cable's highest peak 154 / 190 / 250 / 400 gr | 1624 / 1266 / 1020 / 888 -> 1291 / 1161 / 946 / 756 N | 5050 dry fire | falls | simulated | `shot.json` |
| Axle's first peak, same bolts | 1766 / 1509 / 1327 / 1107 -> 1460 / 1339 / 1220 / 913 N | 4750 | falls | simulated | `shot.json` |
| Cam's largest turn, same bolts | 281 / 280 / 277 / 276 -> 293 / 283 / 276 / 275 deg | - | 154 gr turns 12 deg further | simulated | `shot.json` |
| Cable's first peak comes earlier | 0.3 to 0.4 ms | - | - | simulated | `shot.json` |
| Dry fire: cable / axle / limb end / string at the cam | 5046 / 4695 / 3948 / 2589 -> 5054 / 4422 / 3767 / 2321 N | 5050 / 4750 / 3920 / 3100 (rule 28) | cable level, rest falls | simulated | `shot.json` |
| Dry fire, soft and stiff strings: cable | 4602 and 5353 -> 4639 and 5362 N | - | under +1 % | simulated | `shot.json` |
| String's second swing, 186-194 gr | 543-699 -> 724-873 N, means 634 -> 804 | 3091 string (assumed) | u 0.28 | simulated, 5 bolts each | `shot.json` |
| Cam's string post at 872 N | about 211 MPa | 338 at 25 000 cycles | u 0.62 | estimate, scaled from the dry fire | below |
| One limb's push on its post, 190 gr, 26 MPa cushion | 871 -> 874 N; dry fire 1058 -> 1103 | - | +4 % dry | simulated | `post_push.json` |

## The string's second swing (680 -> 872 N at 190 gr)
After about 9 ms the string hangs slack most of the time. When the cam comes back through about 272 deg the string snaps taut for 0.2 to 0.5 ms and stops the cam and the limb tips.
With lighter tips that comes about 1 ms earlier (15.8 against 17.4 ms), before the cable has loaded again: the cable carries 320-500 N at that instant, against 630-850 N today, so the string stops more of the return alone. One of today's runs supports this: at 194 gr its cable is nearly slack then (86 N) and its string peak is the highest of the five (699 N). It is the likely cause, read from ten runs, not a separate proof.
The rise holds over 186-194 gr, so it isn't scatter there; at 154 and 250 gr the second swing falls (660 -> 623, 648 -> 492), at 400 gr it rises (461 -> 555).
It touches the string's loops and the cam's string post, on every shot. The string's highest load over all bolts goes from 794 to 873 N. Post: 0.93 x 460 MPa at 1768 N (its dry-fire result) scaled to 872 N.

## Play and fit
- Today the limb can turn 0.34 deg at most in its 0.10 mm (STR-08); the closed pocket is cut to the same sizes, so that stays.
- **Measure the limbs first.** Cut the pocket to the real limb: thickness + 0.05 to 0.10, width + 0.10. The spacer forgave a limb that was not 30.0 wide, the closed pocket does not.
- A loose one gets a 0.05 metal shim on the flat far wall.
- Machining: pocket and outline from the mouth side in one set-up, two holes gone. The 17 mm deep, 5.1 wide pocket stays: it carries the limb.

## To draw it (after his yes)
Pocket 5.10 x 30.10, z -15.00 to 15.10, new end a full round R2.55 (4 mm cutter), mouth R1.5 carried round. Outside ends at z 17.10 with R4.55 corners, 0.5 x 45 deg carried round. Two holes 4.1 removed. Both configurations (Default, Lower). Then out of the assembly: 4 spacers, 8 M4x14, 8 nuts, 8 washers.

## Decisions
- 2026-12-27 Decided: yes, one piece; alternatives keep the spacer, or a metal spacer; why: lighter, fewer parts, less stressed, no squeeze to lose.
- 2026-12-27 Decided: end wall 2.0; alternative 3.0 (about 13 g); why: u 0.38 leaves no reason for more weight at the tip. A thinner wall was not solved and would save about 0.3 g per 0.5 mm.
- 2026-12-27 Decided: drawn again on his current clamp instead of the solid made ahead; why: that one lacked the mouth's round on the axle side and the outer chamfer.
- 2026-12-27 Decided: the 100 MPa front cushion is left out of the post's push; why: the root model doesn't converge there.
- 2026-12-27 Decided: the limb-in-pocket contact is solved for the dry fire only; alternatives today's clamp and the shot beside it; why: 40 min a solve. The pocket's floor, mouth and cam-side end are the same metal today, so only the new end needed judging. `python -m docs.limbclamp_one.pocket new:shot old:dry` gives the rest.
