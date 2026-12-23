# DRAW-STRETCH: the strings' stretch takes 2.5 % off the draw force

Build p2_sized, limb E 37 unless said. Everything is simulated on assumed inputs; EA is assumed (slow drawing 170 kN, 145 to 195, `docs/strings/CORD_STIFFNESS_2026-12-22.md`). Script and raw numbers: `study.py`, `results.json`.

## The option
`SIM.solve_at_string_x(..., stretch=StringStretch(170e3))` (also `run_with`; `px2_twin/sims/draw_force/stretch.py`). Off by default. Each string is a linear spring, L = L0 (1 + (T - T0) / EA). L0 is today's twin length; T0 is the brace tension, because STR-SIZE's build lengths are brace lengths (`core/string_model.py`, `length_corrections`). So the bow at rest is today's exactly, and only the draw changes.

- Off: the whole output is byte-identical to main (p2_sized at E 35 and 37 on two holders, and four presets, one SHA-256 each).
- EA 1e9 kN gives today's curve within 2e-6 N.
- Hand work = limb + string energy within 2.2 mJ, as with fixed lengths.
- Draw step 0.5 against 0.25 mm: same to 11 digits (each point is solved on its own). Twice the limb steps and half the cam outline step: 0.0002 N, 0.0007 J.

## Draw curve and limits

| | Today | EA 145 | **EA 170** | EA 195 | Limit |
|---|---|---|---|---|---|
| Brace, string / cable, N | 31.4 / 84.7 | same | same | same | |
| Latched on the nut, N | 389.7 | 378.2 | **379.8 (-2.5 %)** | 381.0 | 600 |
| Full draw on the hooks, N | 407.5 | 395.0 | 396.8 | 398.1 | |
| Rear stop on the hooks, N | 426.6 | 413.4 | **415.3 (-2.7 %)** | 416.7 | |
| Energy latched, limbs + strings, J | 16.32 + 0 | 15.51 + 0.46 = 15.97 | **15.63 + 0.39 = 16.02 (-1.9 %)** | 15.71 + 0.35 = 16.06 | |
| Limb strain, full draw, bending / with membrane, % | 0.739 / 0.747 | 0.723 / 0.730 | **0.725 / 0.732** | 0.727 / 0.734 | 0.77 |
| Limb strain, rear stop (cocking peak), % | 0.758 / 0.766 | 0.741 / 0.749 | 0.743 / 0.751 | 0.745 / 0.753 | 0.81 |
| Highest hand force, N | 93.4 | 91.0 | 91.4 | 91.6 | 120 |
| Stretch from brace to latched, string half / cable, mm | 0 | 0.28 / 0.58 | 0.24 / 0.50 | 0.21 / 0.44 | |

Every limit gets a little more room. The EA range moves the latched force by 2.9 N in all.

What else could move it (latched N / energy J / highest hand force N):

| Case | Force | Energy | Hand |
|---|---|---|---|
| Today, E 37 | 389.7 | 16.32 | 93.4 |
| EA 170 | 379.8 | 16.02 | 91.4 |
| EA 170, lengths true with no load instead of at brace | 378.2 | 15.92 | 90.9 |
| 13 kN per strand on each string's own count (primary 130, cable 182 kN) | 379.9 | 16.02 | 91.4 |
| EA 170, cable 0.59 mm shorter: today's strain at full draw again | 389.6 | 16.64 | 94.7 |
| Today, E 35 (the twin's page) | 368.9 | 15.45 | 88.4 |
| EA 170, E 35 | 359.9 | 15.17 | 86.6 |

So if the cable is set by full-draw strain rather than by length, the force is today's again and the energy is 1.9 % above today's.

## To compare with a scale: force on the carriage hooks, N

| Draw from brace, mm | Today | EA 145 | EA 170 | EA 195 |
|---|---|---|---|---|
| 40 | 27.8 | 27.7 | 27.7 | 27.7 |
| 60 | 57.0 | 56.5 | 56.6 | 56.6 |
| 80 | 104.5 | 103.1 | 103.3 | 103.5 |
| 100 | 174.0 | 170.7 | 171.2 | 171.5 |
| 120 | 268.4 | 261.1 | 262.1 | 262.9 |
| 140 | 399.4 | 387.2 | 388.9 | 390.2 |

E 37; every 10 mm in `results.json`. Limb E alone (+-2 GPa) moves these by 5.7 %, more than the stretch: a scale reading cannot separate the two without the brace force or the limb test.

## The shot, 190 gr
Today's shot model already has springy strings, but it starts them unstretched while holding full tension. The study counts the stretch from brace, with the same dynamics (`_with_stretch`). Held still at the latch, that model gives draw_force's stretched tension and energy within 0.1 %. One EA for draw and shot in each row. Today / with stretch:

| EA kN | Bolt J | Bolt m/s | String peak N | Cable peak N | Axle peak N |
|---|---|---|---|---|---|
| 145 | 12.26 / 12.21 | 44.6 / 44.5 | 597 / 577 | 1316 / 1249 | 1687 / 1602 |
| 170 | 12.66 / 12.60 | 45.3 / 45.2 | 617 / 596 | 1357 / 1291 | 1739 / 1656 |
| 195 | 12.97 / 12.90 | 45.9 / 45.8 | 633 / 612 | 1389 / 1326 | 1781 / 1700 |
| 222.5 (the twin's shot) | 13.25 / 13.18 | 46.4 / 46.3 | 646 / 625 | 1416 / 1355 | 1814 / 1738 |

- The bolt loses 0.05 to 0.07 J (0.5 %), not the draw's 1.9 %: the energy in the stretched string comes back during the shot. It stays above 11 J in this model, which leaves out BAL-11's extra losses.
- The cable peak falls 4 to 5 %. It is the same lumped model as today's 1416 N, so it does not replace SHOT-FREE-TIP's 1290 N.
- Shot step 0.5 against 0.25 us: under 0.02 N and 0.0001 J.
- A cord is stiffer in the shot (about 209 kN) than in the draw (170). No row mixes the two.

## Proposal for the default
1. Yes: turn it on in the twin at EA 170 with brace lengths, in the next rebuild that re-solves the build anyway. Not alone now, and never on the draw curve without the shot start and the hand-over.
2. On the page (E 35) the latched force goes 369 -> 360 N, energy 15.45 -> 15.17 J, strain at full draw 0.747 -> 0.734 %, highest hand force 88 -> 87 N, and at EA 222.5 (computed at E 37) shot cable 1416 -> 1355 N, bolt 13.25 -> 13.18 J. Parts sized on today's loads stay on the safe side: no FE needs redoing.
3. Check at the switch: minimums get tighter. The low end of the latched band goes 331 -> about 323 N, so the worst-tolerance trigger pull, 10.4 N (TRIG-TOL-REAL), could fall to about 10.1 N against his 10 N (scaled by hand, not simulated).

## What the switch has to touch
`shot_energy` reads draw_force's `U_J` as if the strings were fixed (with the option on, `U_J` is the limbs only), and `shot_dynamics` and `string_handover` make their own fixed-length solves. Today none of them passes `stretch`, so nothing can switch by accident.

## Not modelled
Groove friction on the wrapped string, the eye loops' own stretch, creep, a stiffness that grows with load.
