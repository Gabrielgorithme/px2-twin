# BAR-TOP-LOAD: the knob's hole reached u 0.99 at the strongest dry fire; the longer hidden flare brings it to 0.94 (0.96 at most), and its STEP is ready for the CAD

## Result (session 2, 2027-01-02)
Status: ready. No limit, visible shape or CAD changed. All simulated on assumed loads.
- **On the bar now in his CAD (`Tensioner_final.step`) the worst fit his build sheet allows reads 453 / 456 MPa on two meshes, u 0.99 of yield (460)**: 5350 N, smallest knob (16.6), spigot with almost no play, screw at the weak end of 4 N·m (2.8 kN). 5050 N with the fit so far: 406 / 418, u 0.91.
- **Cure, agreed by the coordinator (2 January 10:05):** flare R10 over 3.5 mm instead of R6 over 2.5. Worst case on the finished STEP: 434 MPa on the fine mesh, 438 and 441 on two coarse ones, **u 0.94, 0.96 at most** (session 1's trial cut 431 and 429: the 3 % is mesh scatter). 5050 N with the fit so far: 388 on both meshes, **u 0.84**.
- **For BAR-FLARE-CAD:** `docs/tens_topo/result/Tensioner_flare.step` (his part's frame), `flare_frame_B.step`. Against the old file nothing but the two flares moved (0.0004 mm at most elsewhere). Mouth D14.29 on the arm's top, flare starts at z 15.5, 3.5 under it.
- **Ringing, corner at the mount: 0.852 / 0.843** on two meshes (was 0.831 / 0.861; the stop was 0.87). With frequencies 3 % off 0.90, as before. The coarse mesh is a hair over the 0.85 target, like the old bar's fine one.
- **Shots at 3 % off:** 0.64 on the fine mesh (was 0.57), 0.58 on the coarse (was 0.55): the only row that rose clearly, still under 0.85.
- **Knob's screw on this bar (solved on the old flare):** shot fatigue 0.12 -> 0.13, largest knob 0.11 -> 0.14; dry fire 0.39 -> 0.38, 0.41 -> 0.39.
- **A loose screw (1.5 kN) yields a skin under 0.07 mm deep** on the old flare (u 1.02), 0.96 on the new one. Line in `BUILD_STRINGS.md`.
Auditor first: `flarecheck.json`, and that the screw pull is read with the cable slack (`topload.json`, clamp).

## Numbers
Full table: `docs/tens_topo/README.md`, last section. Sources: `docs/tens_topo/topload.json`, `judge.json` (ring, shot: `flare`, `flare_fine`), `flarecheck.json`.
| Quantity | Value | Limit / target | Margin or u | Label |
|---|---|---|---|---|
| Hole's edge, old flare, worst fit, 5350 N, 0.15 / 0.075 mm | 453 / 456 MPa | 460 yield; told 0.96 | 0.99 | simulated, two densities |
| Same, longer flare, cut in the model | 429 / 431 MPa | same | 0.94 | simulated, two densities |
| Same, the finished STEP | 438 and 441 / 434 MPa | same | 0.94 to 0.96 | simulated, two densities |
| Longer flare, fit so far, 5050 N, finished STEP | 388 / 388 MPa | same | 0.84 | simulated, two densities |
| Old flare, fit so far, 5050 N; 5350 N | 406 / 418; 435 / 445 MPa | same | 0.91; 0.97 | simulated, two densities |
| Old flare, worst fit, friction 0.1 instead of 0.2 | 444 MPa | same | 0.96 | simulated, one density |
| Corner at the mount, ringing, coarse / fine, old -> new | 0.831 / 0.861 -> 0.852 / 0.843 | 0.85 target; 0.87 stop | | simulated, two densities |
| Same, frequencies 3 % off | 0.890 / 0.901 -> 0.899 / 0.896 | 1 | | simulated, two densities |
| Shots with ringing, the bar; 3 % off | 0.48 / 0.49 -> 0.50 / 0.48; 0.55 / 0.57 -> 0.58 / 0.64 | 0.85 | | simulated, two densities |
| Metal taken | 12 mm3 a side; 18 357 -> 18 333 mm3 | | | computed |
| Screw pull at 4 N·m, modelled ends | 4.19 and 2.85 kN | | | simulated; band 2.8 to 4.2 assumed |
| Screw pull in the 5350 N dry fire, strongest | 4.8 kN | 8.4 strips the thread | 0.57 | simulated / computed |
| Screw, shots with ringing, old bar -> new, floor 16.6; 19.0 | 31 -> 34; 29 -> 37 MPa half swing | 256 | 0.12 -> 0.13; 0.11 -> 0.14 | simulated; coarser cut-out 0.16 -> 0.16; 0.13 -> 0.19 |
| Screw, dry fire 5050 N with twist, same | 268 -> 244; 290 -> 257 MPa nominal | 940 | 0.39 -> 0.38; 0.41 -> 0.39 | simulated |

## Decisions
- 2027-01-02 Decided: the hole stays D13.02 in the model and play is taken on the spigot, as he makes it.
- 2027-01-02 Decided: worst screw pull is 2.8 kN with the cable slack. My first "weak" case was 1.5 kN (it read 3.5 under load); its rows are kept as "loose screw", not as the worst case.
- 2027-01-02 Decided: cure is the longer flare; tried R8 over 3.2 mm and a D12 spigot, 1 to 2 % gain only.
- 2027-01-02 Decided: one torque line in `BUILD_STRINGS.md`; play needs none (it moves the hole by 7 MPa at most, the other way from the knob's thread).
- 2027-01-02 Coordinator: yes to the longer flare (Gabriel's standing rule of 12-21).
- 2027-01-02 Decided: the new STEP's hole solves are driven by the old bar's whole solves of the same load, as the trials were; 12 mm3 at the arm's tip should not change how the arm moves (first frequency 714 to 715 Hz on both).
- 2027-01-02 Corrected: session 1 said the mouth goes from D14.1 to D14.3 and loses 7 to 8 mm3 a side; measured on the files it is D14.22 to D14.29 and 12 mm3.
- 2027-01-02 Decided: the finished STEP's worst case was meshed twice at 0.15 mm because it read 3 % over the trial; the range is reported, not the lowest figure.

## Next steps
None here. BAR-FLARE-CAD puts the flare in his CAD.
