# BAR-TOP-LOAD: at the strongest dry fire the knob's hole reaches u 0.99, not 0.96; a slightly longer hidden flare brings it to 0.94

## Result (session 1, 2027-01-02)
Status: needs_human (coordinator). No CAD, limit, STEP or visible shape changed. All simulated on assumed loads.
- **Worst the build sheet allows: 453 / 456 MPa on two meshes, u 0.99 of yield (460).** 5350 N, smallest knob (16.6), spigot with almost no play, screw at the weak end of 4 N·m (2.8 kN). No yield, by 1 %. Ringing adds 1 % at this hole (TENS-TOPO, glued knob): about 1.00.
- **Load and fit apart:** 5050 N with the fit so far 406 / 418 (u 0.91, TENS-TOPO's 417 again); same fit at 5350 N 435 / 445 (0.97); the fit adds the rest.
- **Cure, solved:** the flare R10 over 3.5 mm instead of R6 over 2.5: **429 / 431 MPa, u 0.94**, both flanks alike. Mouth D14.1 -> D14.3, under the knob's foot; same cutter, same set-up.
- **Torque alone is no cure:** even at 4.2 kN the hole reads 0.96 to 0.97, and more torque overloads the knob's thread (0.92 at 4.9 kN, KNOB-B-CHECK).
- **A loose screw (1.5 kN) yields a skin under 0.07 mm deep:** 467 / 470, u 1.02. Line added in `BUILD_STRINGS.md`.
- **Knob's screw on this bar:** shot fatigue 0.12 -> 0.13, largest knob 0.11 -> 0.14; dry fire 0.39 -> 0.38, 0.41 -> 0.39. At most 0.19 and 0.41 on either mesh: far from any limit.
Auditor first: the screw pull is read with the cable slack (`topload.json`, clamp), since it decides which row is "worst".

## Numbers
Full table: `docs/tens_topo/README.md`, last section. Source of every row: `docs/tens_topo/topload.json`.
| Quantity | Value | Limit / target | Margin or u | Label |
|---|---|---|---|---|
| Hole's edge, worst fit, 5350 N, 0.15 / 0.075 mm | 453 / 456 MPa | 460 yield; told 0.96 | 0.99 | simulated, two densities |
| Same with the longer flare | 429 / 431 MPa | same | 0.94 | simulated, two densities |
| Fit so far, 5350 N | 435 / 445 MPa | same | 0.97 | simulated, two densities |
| Fit so far, 5050 N | 406 / 418 MPa | same | 0.91 | simulated, two densities |
| Worst fit, friction 0.1 instead of 0.2 | 444 MPa | same | 0.96 | simulated, one density |
| Screw pull at 4 N·m, modelled ends | 4.19 and 2.85 kN | | | simulated; band 2.8 to 4.2 assumed |
| Screw pull in the 5350 N dry fire, strongest | 4.8 kN | 8.4 strips the thread | 0.57 | simulated / computed |
| Screw, shots with ringing, old -> new, floor 16.6; 19.0 | 31 -> 34; 29 -> 37 MPa half swing | 256 | 0.12 -> 0.13; 0.11 -> 0.14 | simulated; coarser cut-out 0.16 -> 0.16; 0.13 -> 0.19 |
| Screw, dry fire 5050 N with twist, same | 268 -> 244; 290 -> 257 MPa nominal | 940 | 0.39 -> 0.38; 0.41 -> 0.39 | simulated |
| Ringing at the joint on this bar, worst place | x 1.32 (old 1.36) | | | simulated, two meshes |

## Decisions
- 2027-01-02 Decided: the hole stays D13.02 in the model and play is taken on the spigot, as he makes it.
- 2027-01-02 Decided: worst screw pull is 2.8 kN with the cable slack. My first "weak" case was 1.5 kN (it read 3.5 under load); its rows are kept as "loose screw", not as the worst case.
- 2027-01-02 Decided: cure is the longer flare; tried R8 over 3.2 mm and a D12 spigot, 1 to 2 % gain only.
- 2027-01-02 Decided: one torque line in `BUILD_STRINGS.md`; play needs none (it moves the hole by 7 MPa at most, the other way from the knob's thread).

## Next steps
On yes: `python -m docs.tens_topo.whole.holeround docs/tens_topo/result/Tensioner_final.step 10 3.5 <name>`, and TENS-BAR-CAD uses that file (its gate says 0.91 at 5050 N). The ringing at the mount was not run again with it: 7 to 8 mm3 a side are taken from the arm's tip.

## Open for Gabriel
Are you okay for a slightly longer hidden round in the knob's hole, for a bit more strength? `docs/cards/BAR-TOP-LOAD_hole.png`
