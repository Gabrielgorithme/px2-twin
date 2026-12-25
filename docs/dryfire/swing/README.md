# STRING-SWING: how the string's peak was found

Per side, limb E 37 GPa, `simulated` on `assumed` inputs; no dry fire has been measured. DRYFIRE-SETTLE's bow model with the string free to climb, the bolt guide and the deck in its way, air and gravity (`model.py`).

    python -m docs.dryfire.swing.study [check | one | draws | cords | nearby] ; .load ; .guide ; .neck

`study` needs numba and `scratch/settle/case_t5.pkl` as settle's README says; `guide` needs the `.npz` files `study` leaves in `scratch/settle/swing`. The guide's shape is his CAD's outline (BoltGuide.SLDPRT 8b99ae99, the file behind mesh set px2_2026-12-25), through `px2_twin/cad_outline.py`.

## 1. Where the string goes (likely run)
| ms | |
|---|---|
| 7.1 | first peak, 2565 N at the cam post; then slack |
| 14 | thrown back to x -158, 3 mm from the BoltHoldArm, the nearest part it is not modelled against |
| 18.8 | comes forward over the guide's cradle at 74 m/s, 26.8 mm high (cradle top 25.5) |
| 20.4 | pulled tight again: the second peak |
| after | crosses the guide several times more; hardest push 372 N at 45 ms |

Over the 30 draws the string first pushes on the guide between 9 and 28 ms (median 20) and hits it in every one. It ends up to x +40, and slack it is thrown as high as z 109. The plates and the stowed carriage beside the guide (one side outline, tops at z 23.0 and up, |y| 3.5 to 12.5) are in the model too: the string's legs hit them in every draw, 610 N in a run with only them, up to 1830 N. 24 of 30 draws pass x -10, the carriage's end.

## 2. One run means little
The second swing is chaotic: moving the string 0.01 mm at the nut, which nobody could measure, moves its peak by hundreds of N (`nearby`: 2580 to 3110 N with the guide, 2530 to 3240 without). Half the step or finer cord pieces do the same. So the inputs were drawn 30 times over their ranges (`study.py` SPAN: fibre loss 0.02 to 0.08, bearing friction, post and axle springs, wall 1e5 to 1e7 N/m with its loss and friction 0.05 to 0.3, string thickness and height, air), each run with and without the contact, and read as a crowd.

| Highest string force in 60 ms, N | lowest | 1 in 10 under | half under | 9 in 10 under | highest |
|---|---|---|---|---|---|
| guide in the way | 2296 | 2576 | 2810 | **3080** | 3462 |
| no contact | 2386 | 2579 | 2873 | 3162 | 3394 |
| first swing only | 2296 | 2422 | 2608 | 2877 | 3078 |

- The guide lowers the peak by about 2 %, and raises it in 10 runs of 30: it doesn't protect the string.
- The 9-in-10 value is known to 2940-3140 N with 30 runs. The later swing is the higher one in 19 of 30, at 20 ms in 28.
- Other cords: EA 272 kN 2440 to 2990 N, EA 340 kN 2610 to 2710 N: inside the band. The cable's own peak stays the first swing's (4940 to 5160 N at EA 313); axle 4530 to 4940, limb end 3800 to 4240 N, medians within 2 % of rule 28's.
- COUNT's 3130 N came from the older model. It is 1 % over the 3100 N taken here, so COUNT's cam cycle and counts stand.

One input at a time, contact on, first / later peak, N (`runs.json` has them all):

| Case | N | Case | N |
|---|---|---|---|
| likely | 2565 / 2584 | wall 1e5 / 1e7 N/m | 2679 / 2579 later |
| half the time step | 2561 / 3053 | friction 0.05 / 0.3 | 2860 / 2609 later |
| string pieces 1.7 mm | 2533 / 2641 | loss 0.02 / 0.08 | 3011 / 2642, 2411 / 2441 |
| string pieces 1.25 mm | 2440 / 2509 | two sides, one limb 5 % softer | 2633 / 2784 |
| bearing friction 0.15 | 2380 / 2716 | limb loss 0.05 | 2549 / 2463 |

## 3. Checks
All additions off, the model gives settle's numbers exactly (0.0 N apart over 25 ms). Energy is kept within 0.17 J of 17.3 J in the runs used. A slack node that turned up deep inside a cam groove or the deck used to be thrown out with energy from nowhere; it now waits until it has been outside (`DEEP`), which leaves the likely run unchanged to the last digit. Three runs still lose their balance late and are cut there: draw 07 at 30.6 ms, draw 25 at 58.9, `no air` at 39.5.
Not modelled: the string against the cams' faces, itself, or any part beyond |y| 12.5 or higher than the outline (nearest one checked on the likely run only: BoltHoldArm, 3 mm clear; draws that fly further back may touch it); its bending stiffness; cutting or wear on the wall's 0.66 mm edge.

## 4. The guide (`guide.json`)
The bar on its lugs as a beam under each run's pushes, elastic, hand sections, 6061 yield 276 MPa: bending 198 MPa half the time (u 0.72), 282 in 9 of 10 (u 1.02), 437 at worst (u 1.58); over yield in 4 draws of 30, and 733 MPa in one run with a stiffer cord (EA 340, loss 0.05). Push 471 N typical, 1510 N at most. Lug faces 142 MPa at most. It holds in most dry fires and may take a small bend in about one in eight; no sign of breaking. The wall's edge under the string is not judged.

## 5. When to change the string and cables
**String and both cables every 500 shots or once a year, whichever comes first, and after any dry fire.** Label: `assumed`, from the count and makers' advice, no test of his cord.
- The count (`docs/dryfire/count`, lowest strengths): cable 2740 shots, string 2500, within a factor of 5 either way: 500 is that factor taken off. 5000 shots on one set is not shown.
- Makers: crossbow string "at least every 2 years (but preferably annually) or after about 500 shots" (https://mankung.reamaze.com/kb/10-maintenance-and-repair/replacing-crossbow-string); every 2 years, cables with it (https://www.60xcustomstrings.com/blog/how-often-when-to-change-a-crossbow-string/); compound bows "2,000 - 2,500 shots" (https://www.60xcustomstrings.com/when-to-replace-bow-string).
