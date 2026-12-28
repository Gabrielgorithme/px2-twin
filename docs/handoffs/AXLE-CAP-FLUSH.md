# AXLE-CAP-FLUSH: the axle can sit in one solid clamp, no cap and no screws; a keyed cap is the second way

## Result (session 1, rework, 2026-12-28)
Status: ready. No CAD touched. A's numbers are CalculiX's; B's and C's are from my own solver on the same decks, which read up to 30 % low round A's bore (4 % on today's M3).
- **For the coordinator:** picture `docs/cards/AXLE-CAP-FLUSH_options.png`, shapes as solved. Sentence: **"I'd take A: each clamp becomes one solid piece round the axle, no cap, no screws; a shot without a bolt leaves only a small dent where the axle presses, but changing the string means knocking out the two cross pins and sliding the tips off the limbs."**
- **A, dry fire: the bore's wall in tension u 0.66 / 0.74** (von Mises where the axle does not press). The narrower nose first tried in this rework had 0.80 in CalculiX (the audited one, thinner still, was not solved there), so the nose is now as wide as the clamp, corners R7, R5 into the wall.
- **A misses 0.85, and yields, where the axle presses:** the rim of the pressed patch reads 0.91 / 1.07 on the two meshes, the audit's flank spot 0.3 mm or more inside the wall 0.93 / 1.10; 18 % apart, not converged. Metal over 0.1 % strain at the bore's edge: 6.2 / 4.6 mm3; over 1 %: 0 / 0.5 mm3 (today's cap: 8 and 2). More metal barely lowered the rim (0.97 to 0.91, same mesh). **For Gabriel to accept with A:** the lock says no yield in a dry fire; on 12-23 he accepted the axle-end dent, not this one by name.
- **A, shot: u 0.46** in fatigue (one mesh). **B: wall 0.65, screw joints 0.51** (own solver, threads modelled as bonded): less proven than A; the same error would put B's wall near 0.9.
- **String:** its eye cannot leave the post past A's clamp near rest, nor past today's cap. In A the string stays on its posts and the tips slide off with it. Checked on the CAD, not tried.

## Numbers
Per clamp (four on the bow). Dry fire 4750 N, shot 2020 N per axle. J against today, 0.0134 J per gram per side (LIMBCLAMP-ONE). Dents apart: they yield in every column.

| | Today, M3 | M4 raised (FRONT-SAFE) | **A: no cap** | **B: keyed cap** | C: M3x10 sunk (not in the picture) |
|---|---|---|---|---|---|
| Sticks out | no | heads 4 mm | no | no | no |
| Dry fire, governing u | 1.14 screw | 0.79 / 0.72 screw (friction 0.1 / 0.2) | **0.66 / 0.74** bore wall; 0.91 / 1.07 rim of the pressed patch, 0.93 / 1.10 flank beside it: yields locally | **0.65** bore wall with its rim; 0.51 screw joint (own solver) | 0.85 / 0.80 screw (own solver) |
| Slot face over the bore, dry fire (mark accepted 12-23) | 0.94 | not read | 0.87 / 0.86 | 0.82 / 0.93 | 0.85 |
| Shot u | 0.58 screw | 0.59 screw | 0.46 bore wall, fatigue | 0.32 bore wall, fatigue; 0.27 screw joint | 0.61 screw |
| Parts + screws | 2 + 2 | 2 + 2 | **1 + 0** | 2 + 2 | 2 + 2 |
| Mill set-ups (+ drill press for the cross pin's hole) | 4: clamp 2, cap 2 | 4 | **2**: slot side, cam side | 3: the same two, insert 1 | 4 |
| Grams / bolt energy | 15.0 | 17.0 / -0.05 J | 15.8 / -0.02 J | 16.3 / -0.03 J | 18.6 / -0.10 J |
| Room to cam / string / cable, mm | 0.40 / 1.86 / 1.30 | not checked | 0.40 / 1.65 / 1.47 | 0.40 / 1.64 / 1.32 | 0.40 / 1.55 / **1.25** |

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| A, bore wall free of the axle, dry fire | 305 / 341 MPa von Mises | 460 | 0.66 / 0.74 | simulated, CalculiX, two densities | `docs/axle_cap_flush/results.json` |
| A, rim of the patch the axle presses, tension leading | 417 / 494 MPa | 460 | 0.91 / 1.07, over 0.85, yields; 18 % apart, not converged | same | same |
| A, outer skin only | 160 / 161 MPa | 460 | 0.35 / 0.35, not governing | same | same |
| A, slot face over the bore | 401 / 396 MPa | 460 | 0.87 / 0.86, accepted spot | same | same |
| A, the audit's flank spot (6.6, -8.5, -16.0), 0.3 or more off the bore | 426 / 507 MPa, plastic 0.24 / 0.73 %; tension beside it 261 / 258 | 460 | 0.93 / 1.10, yields | simulated, CalculiX, two densities 19 % apart | FE cache `04b92bb7637a1489`, `a92200417242b872`, read with `model.spots` |
| A, tension in the bore wall, shot | 148 MPa | 338 (25 000) | 0.44; von Mises 155: 0.46 | simulated, CalculiX, one density (the finer mesh failed on an inside-out element) | same |
| A with the narrower nose first tried (7.0 round), dry fire: wall / rim | 370 / 444 MPa | 460 | 0.80 / 0.97 | same | kept in the FE cache, `b8b75f62e2ec99de` |
| A by my own solver, dry fire: wall / rim / skin | 308 / 406 / 140 MPa | 460 | 0.67 / 0.88 / 0.30 | simulated, one density | `docs/axle_cap_flush/quick.json` |
| B, bore wall, dry fire: rim / free of the axle | 243, 300 / 210, 253 MPa | 460 | 0.65 / 0.55 | simulated, own solver, two densities 23 % apart | same |
| B, tension in the bore wall, shot | 74 / 107 MPa | 338 | 0.32 | simulated, own solver, two densities | same |
| B, worst mm of screw joint, dry fire / shot | 416 / 164 N/mm: 235 / 93 MPa bearing | 460 / 338 | 0.51 / 0.27 | simulated force, hand stress | same, `seam` |
| B, metal at the thread ends | up to 6 % strain, 0.05 mm3 over 1 % | - | not judged: threads modelled as bonded | simulated | same |
| C, M3x10 12.9 tightened to 2450 N, friction 0.10 | 936 MPa | 1100 | 0.85 | simulated, own solver, one density | same |
| Cable eye over its post at rest, room to A / B / today's clamp | 2.4 / 1.8 / 1.6 mm | clear | - | geometry on CAD solids | `fit.json`, `eyes off their posts` |
| String eye: cam turn past rest before it clears A / B / today's | 126 / 124 / 121 deg | not reachable with the string on (it winds up) | - | same; reach reasoned | same |
| Both tips slid off with the string on, limbs strapped to 240 / 250 | axles end 248.5 / 258.5 mm apart | string goes straight at 256 | 7.5 / -2.5 mm | hand, cams held still | `fit.json` |

**On and off (limbs strapped as in the string sheet).**
- **A:** unhook the cables (already clear at rest), knock out the two cross pins and slide each whole tip 24 mm forward off its limbs with the string still on; going back, hang the string on the cams first, then the reverse.
- **B:** as today: undo the two set screws, take the insert off, and the cam lifts out with its axle and the string.
- A's strap has to hold the axles at 247 or less, or the cams must be turned a little to give string. Nothing but the limbs is within 25 mm of the sliding tip.

**Why today's cap exists.** So that cam and axle lift out with the clamps still on the limbs: the string's eye never clears the clamp near rest. And so that the half seat can be milled from the side.

**Making A's bore.** 6.05 by 8.5 deep with a flat floor: milled round with a 4 mm end mill from the cam's side, in the same set-up as the nose and the R1.0 edge, to a fit on the axle. No drill press. A reamer cannot reach the floor of a blind hole (its lead leaves about 1 mm), so not reamed. No wider than 6.05: 6.10 doubles the axle's lean. A 2.0 drift hole, off centre, pushes a stuck axle out. The edges on the back of the nose are broken by hand.

**AXLE-PLAY:** no handoff yet. Bore 6.05 and floor position are unchanged, so its end stops and lean do not move.

## Decisions
- 2026-12-28 Decided: A and B go to Gabriel, C stays in the table; why: C has no margin and is the heaviest.
- 2026-12-28 Decided: A's nose as wide as the clamp, corners R7, R5 into the wall, the clamp's 0.5 edges carried round; alternatives a nose narrowing to a round of 6.25, 7.0, 7.5 or 8.0; why: the wall drops from 370 to 305 MPa (same mesh) for 1 g, and the old blend left slivers.
- 2026-12-28 Decided: A's CalculiX solves ran on this PC (about 1 GB each, memory gate on), on the coordinator's word, Winder being full.
- 2026-12-28 Decided: bore edge R1.0 in A and B; alternatives R0.6 (reached the fatigue limit in A) and sharp (B's wall then at 0.87).
- 2026-12-28 Decided: foot 2.5 longer, away from the cam; alternative a 1.0 floor; why: the floor carries the axle's end.
- 2026-12-28 Decided: clamp held along the axle at one spot, as in FRONT-SAFE's model; alternative a patch at the limb's edge, tried and thrown away: it took the bending and hid the dents.
- 2026-12-28 Decided: dropped on hand sums: axle out sideways, sunk M4 (cap 22 wide on a 20 clamp), a step against leaning.

## Next steps
1. If B: check it in CalculiX first (`python -m docs.axle_cap_flush.model keyed:dry:2.0:round1.0`), then with real thread contact.
2. If A: draw it with LIMBCLAMP-ONE's clamp; rewrite steps 3 and 5 of the string sheet's section 8 (cables first, tips off with the string on). Try it once before the CAD is final.
