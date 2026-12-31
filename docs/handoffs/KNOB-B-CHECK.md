# KNOB-B-CHECK: knob B is ready to draw, with a shorter screw, a deeper seat and a close fit

## Result (session 2, 2026-12-31: screw and thread redone after the audit)
Status: ready. No CAD file changed. Dimensions with tolerances and STEP files: `docs/dryfire/knob_b/README.md`.
- **Screw: M6 x 10 (ISO 10642), not x 12.** The blind end is safe by its dimensions: 0.13 mm of thread left past the screw at the worst mix, arm's thickness included, and at least 1.1 mm of metal under the top.
- **The head end is not safe for every screw the standard allows.** It lets 3 mm under the head go without full thread; the knob takes 2.0 at worst. So each bought screw gets a hand check (README): spigot's end to head, at most 4.5 mm less the head's depth in its seat. Cure: another screw. If none passes, the free bore goes from 1.4 to 1.9 at most (takes 2.5 mm), **which misses the target: knob u 0.86 at 0.02 play, 0.92 at 0.03**, under yield.
- **New find: a real M6 head is wider than KNOB-LOOK drew it.** In its 12.8 seat it would stand up to 0.37 below the arm. The seat is now D13.6: head 0.03 to 0.48 inside.
- **Joint holds in a dry fire (5050 N) on two meshes:** hole's edge u 0.78 (0.79 at the lowest clamp), knob 0.76 (0.80 at the largest size), screw 0.58.
- **The fit matters:** the spigot is cut to its hole, 0.03 mm of play at most (knob u 0.85). With 0.06 one spot at the first thread goes over yield (508 MPa). Tighten to **4 N·m**, not 5: at 4.9 kN of clamp that spot reads u 0.92.
- **Low rear edge with ringing, B's own bar: carry u 0.88** (0.87 / 0.88 on two meshes, 2 % damping; today's bar 1.00 / 1.00 in the same runs). **Misses the 0.85 target.** If the real frequencies are 3 % higher it reads 1.02, just over yield; today's bar reaches 1.22 the same way.
- Cheapest cure solved: bar 0.5 mm thicker under its middle, u 0.75 to 0.78. It needs the body plates' tops 0.5 mm lower, so it is not applied.
- Nearest part to the largest knob over the firing cycle: 13.7 mm; to its cable's eye 12.9.
- He sees the same knob as on the picture. Only from below, the ring round the screw's head is 0.4 mm wider.

Auditor first: the first thread, where screw and knob are glued in the model (`P_*` in `results.json`); the 3 % shift.

## Numbers
Simulated on assumed loads, half bar with mirror plane. Limits: 7075 460 MPa, screw 10.9 940 MPa. Folder `docs/dryfire/knob_b/`.

| Dry fire 5050 N, MPa, coarse / fine | Smallest knob, 0.02 play | Smallest, 0.03 play | Largest, 0.02 play |
|---|---|---|---|
| Hole's upper edge | 263 / 357, **u 0.78** | 281 / 351, u 0.76 | 283 / 321, u 0.70 |
| Same, highest element average | 245 / 261 | 254 / 258 | 240 / 259 |
| Knob, at the first or last thread | 353 / 349, u 0.76 | 404 / 389, **u 0.85** | 344 / 366, u 0.80 |
| Screw, of 940 | 539 / 500, u 0.53 | 558 / 545, u 0.58 | 444 / 505, u 0.54 |
| Bar, rear corner's top | 321 / 322, u 0.70 | 321 / 326, u 0.71 | 323 / 324, u 0.70 |

| Bore at its maximum, 1.9 | Smallest, 0.02 play | Smallest, 0.03 play | Largest, 0.02 / 0.03 play, coarse |
|---|---|---|---|
| Knob | 368 / 394, **u 0.86** | 400 / 421, **u 0.92** | 372 / @BIG@ |
| Hole's upper edge | 271 / 325 | 287 / 317 | 330 / @BIGE@ |

Largest knob with 0.03 play at the bore as drawn, coarse: knob @B14@.
The hole's edge is a contact edge: its one highest node still climbs with the mesh (263 to 357), the averages agree within 8 %.
At 0.03 play the coarse mesh has one node at u 0.88; the fine one has none over 0.85.

| One density | Knob | Hole's edge | Screw |
|---|---|---|---|
| Play 0.06 | **508, over yield** (12 nodes over 400, average 366) | 295 | 673 |
| Clamp 4.9 kN | 422, u 0.92 (average 303) | 273 | 561 |
| Clamp 3.0 kN with 0.03 play, near the bottom of the 4 N·m band | 313, u 0.68 | 362, u 0.79 | 479 |
| 5350 N, top of the band | 354, u 0.77 | 296 | 565 |

| Low rear edge with ringing, u of 460 MPa | Today, coarse / fine | B, coarse / fine | B, largest knob | B, bar 0.5 / 1.0 mm thicker |
|---|---|---|---|---|
| Dry fire, 2 % damping | 1.00 / 1.00 | **0.87 / 0.88** | 0.87 | 0.75 / 0.77 |
| 5 % | 0.95 / 0.96 | 0.86 / 0.87 | 0.86 | 0.74 / 0.64 |
| 2 %, cable 0.5 deg down | 1.13 / 1.13 | 0.83 / 0.84 | 0.83 | 0.78 / 0.80 |
| Highest of these with all frequencies up to 3 % off | 1.22 / 1.22 | 1.02 / 1.02 | 0.92 | 0.87 / 0.84 |
| Normal shot at 1520 N, 2 %, u of 338 MPa | 0.75 / 0.75 | 0.59 / 0.59 | 0.57 | 0.45 / 0.44 |
| Same, cable 0.5 deg down | 0.81 / 0.81 | 0.67 / 0.66 | 0.65 | 0.50 / 0.48 |

`ring.json`, `shot.json`. Coarse 0.35 mm, fine 0.2 mm at the edge; the last two columns one density. The joint is glued in this model; gluing the spigot too, or only the front half of the foot, moves the 0.87 by 0.01 at most.
Everywhere else on B's bar with ringing: 0.75 or less (corner's top, cable down). One node where the front edge break ends reads 0.8 to 1.1 on a coarse mesh and is under 0.66 once meshed at 0.3 mm (`Bownfr`).

| Thread and room | Value | Label |
|---|---|---|
| Thread holding, bore 1.4 / at its maximum 1.9: least | 1.54 / 1.14 mm (usual 3.26 / 2.76) | computed |
| Pull that strips the knob's thread, least: bore 1.4 / 1.9 | 8.4 / 6.2 kN, against 4.3 (top of the 4 N·m band with the dry fire): u 0.51 / 0.69 | computed, strengths assumed |
| Spare past the screw's end, worst | 0.13 mm | computed |
| Unthreaded length under the head it can take, worst: bore 1.4 / 1.9 | 2.0 / 2.5 mm, standard allows 3.0 | computed |
| Metal under the top: worst / nominal | 1.1 / 1.3 mm | computed |
| Largest knob, D22 rim: nearest part at rest / over the cycle | 15.0 / 13.7 mm (5x33 dowel, pulling away after latching) | simulated, 502 samples |
| Its cable's eye | 13.5 / 12.9 mm | same |
| Weight a side: smallest / largest knob / whole bar | 4.6 / 5.5 / 78.8 g | computed |

## Decisions
1. 2026-12-31 Decided: M6 x 10 with a flat hole floor; alternatives x 12 (1.5 mm too long at worst), a 118 degree drill point (full thread ends 1 mm short); why: the only one that clears the blind end at every tolerance. The head end needs decision 7.
2. 2026-12-31 Decided: seat D13.6 and spigot hole 5.6 deep, not 12.8 and 6.0; why: ISO 10642's head gauge is 13.44; the shallower hole keeps the metal between them.
3. 2026-12-31 Decided: thread starts 1.4 from the spigot's end (was 2.3), 1.9 at most; why: a shorter screw needs the length.
4. 2026-12-31 Decided: spigot fitted to its hole by hand (play 0.01 to 0.03) and 4 N·m; tried a bevel at the first thread: worse; why: play and extra clamp both load the first thread. 4 N·m gives 2.8 to 4.2 kN (K 0.24 to 0.16 assumed).
5. 2026-12-31 Decided: groove stays at z 21; tried 21.2, inside the same outline: level cable 0.84, but 0.88 with the cable down. No gain.
6. 2026-12-31 Decided: the thicker bar is reported, not applied: the coordinator kept the body plates on 12-30, and it is a new CAD change.
7. 2026-12-31 Decided: a measured limit on the bought screw, with a deeper bore as its cure; alternative: a 2.4 bore that takes every standard screw; why: that could leave 0.5 mm of thread (u 1.46), this keeps the thread at u 0.69 at worst. Another screw comes before the deeper bore, because the bore costs the knob margin (u 0.85 to 0.92 at the loosest fit).
8. 2026-12-31 Decided: spigot length 0/-0.05 (was -0.1), tap hole +-0.05 (was 0.1), arm 10.0 +-0.05 at the knob; why: with the old ones the metal under the top was 1.0 at worst, with nothing to spare.

Not solved: the arm touching the body's plate in a dry fire (known from TENSIONER-EDGE-CAD), the screw's hex socket, loosening over many shots.

## Next steps
None. KNOB-B-CAD draws from the README's table.
