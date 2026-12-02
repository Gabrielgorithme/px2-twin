# TRIG-22 handoff: rear carriage pin, Ø4 / Ø5 / A6, recommendation for CAD-C

Frame B, mm, N, MPa. Pin stresses are `simulated` (twin loads, Euler-Bernoulli pin in both planes,
`px2_twin/sims/slider_beam/rear_pin.py`). E limb, mu, plate fixity, slider and pin moduli and the 500 MPa pin limit
are `assumed`. Walls are `from CAD` (CAD-16, `data/cad_snapshots/2026-12-02_dowels_fits.json`) or derived from it by
plain geometry, as stated. Nothing is validated.

Reproduce: `python -m px2_twin.sims.slider_beam.pin_options` writes `docs/carriage/pin_options.json`.

## Recommendation: Ø5 pin (A3) with the slot's rear end kept where it is

The recommendation is good for 600 N string force at full draw, mu 0.3, both support bounds, both levers. The worst
case is 397 MPa, a margin of 103 MPa (21 %).

- On the as-built lever, the pin reaches the 500 MPa limit at **771 N**. On the frozen lever it reaches it at
  **755 N** (loose bound, mu 0.3; stress is linear in F).
- At the 517 N nominal the worst case is 342 MPa.
- The flank pressure stays under the 60 MPa W300 limit. Today `beam_flank_peak_hooks` is 38.8 MPa WARN (as-built,
  mu 0.3; the target is 30).
  - With both carriage pins at Ø5, the row drops to 28.3 MPa.
  - slider_beam uses one `dowel_d_mm` for both pins, so the case with only the rear pin resized is not separated.
    Today's 38.8 is its upper bound.

Ø4 fails the loose bound already at 517 N: 503–664 MPa. A6 sits at the limit at 600 N (500.3 MPa as-built, mu 0.3)
and fails on the frozen lever (545). A6 also needs two parts that do not exist.

The pin already needs resizing at 517 N: Ø3 reaches 559–1553 MPa. It is not only an overload question.

Rear stop with the hand pushing on (end-cap load), for the recommended Ø5 on the as-built lever:

- Up to 120 N at the grip (DESIGN_LOCK §2): at most **428 MPa**, wherever the stop is taken. On the frozen lever it
  is 603 MPa if the outer sliders take the stop.
- Up to 150 N (the twin's `hand_force_limit_N`): 543 MPa at the loose bound if the **outer** 2x2 sliders take the
  stop, and **420 MPa** if the **mid** 4.3x0 sliders take it.

So the recommendation includes the stop on the MidPlate slots (item 3 below). It costs 0.3 mm of OutPlate slot
length and nothing else.

## Comparison: pin bending, maximum over the hook path to the rear stop

The maximum is always at the rear stop. Stiff means clamped at the plate inner faces (|y| 8.1). Loose means pinned
at the plate outer faces (|y| 10.0). For A6, both bounds sit at |y| 3.2. Limit 500 MPa. The last column is the
margin at 600 N, both bounds (a negative margin is a fail).

| option | lever | mu | stiff 517 | loose 517 | stiff 600 | loose 600 | margin @600 |
|---|---|---|---|---|---|---|---|
| Ø3 today | as-built | 0.1 | 559 | 1174 | 649 | 1363 | -863 |
| Ø3 today | as-built | 0.2 | 630 | 1330 | 731 | 1543 | -1043 |
| Ø3 today | as-built | 0.3 | 704 | 1492 | 817 | 1732 | -1232 |
| Ø3 today | frozen | 0.3 | 728 | 1553 | 845 | 1802 | -1302 |
| Ø4 | as-built | 0.1 | 234 | 503 | 271 | 584 | -84 |
| Ø4 | as-built | 0.2 | 264 | 569 | 306 | 661 | -161 |
| Ø4 | as-built | 0.3 | 295 | 639 | 342 | 741 | -241 |
| Ø4 | frozen | 0.1 | 236 | 505 | 274 | 586 | -86 |
| Ø4 | frozen | 0.3 | 306 | 664 | 356 | 771 | -271 |
| **Ø5 (A3)** | as-built | 0.1 | 119 | 263 | 138 | 305 | +195 |
| **Ø5 (A3)** | as-built | 0.2 | 134 | 299 | 156 | 347 | +153 |
| **Ø5 (A3)** | as-built | 0.3 | 150 | 335 | 174 | 389 | +111 |
| **Ø5 (A3)** | frozen | 0.1 | 119 | 261 | 139 | 303 | +197 |
| **Ø5 (A3)** | frozen | 0.2 | 137 | 300 | 159 | 348 | +152 |
| **Ø5 (A3)** | frozen | 0.3 | 156 | 342 | 181 | 397 | +103 |
| A6 | as-built | 0.1 | 213 | 311 | 247 | 361 | +139 |
| A6 | as-built | 0.2 | 236 | 372 | 273 | 432 | +68 |
| A6 | as-built | 0.3 | 260 | 431 | 301 | 500 | -0.3 |
| A6 | frozen | 0.2 | 215 | 391 | 250 | 453 | +47 |
| A6 | frozen | 0.3 | 238 | 469 | 276 | 545 | -45 |

The rear stop with the hand pushed to 150 N (`limits.hand_force_limit_N`, an assumed overshoot) at E 35 / 517 N. The
end caps react R:

| option | lever | mu | R (N) | caps on mid sliders, stiff / loose | caps on outer sliders, stiff / loose |
|---|---|---|---|---|---|
| Ø4 | as-built | 0.3 | 513 | 377 / 808 | 462 / 1049 |
| **Ø5** | as-built | 0.1 | 707 | 177 / 381 | 237 / 551 |
| **Ø5** | as-built | 0.3 | 513 | 193 / 420 | 236 / 543 |
| **Ø5** | frozen | 0.3 | 1026 | 240 / 516 | 328 / 764 |
| A6 | as-built | 0.3 | 513 | 331 / 775 | 901 / 1340 |

With the hand at 120 N, Ø5 gives:

| lever | R (N) | caps on mid sliders, stiff / loose | caps on outer sliders, stiff / loose |
|---|---|---|---|
| as-built | 231 | 169 / 373 | 189 / 428 |
| frozen | 636 | 208 / 449 | 262 / 603 |

Sensitivity on Ø5, as-built, mu 0.3, 600 N, loose bound (stiff in brackets): 388.9 (174.3) MPa at the nominal
inputs.

| input varied | result, MPa | change | verdict |
|---|---|---|---|
| limb E 30 / 40 | 388.9 / 388.9 | 0.0 % | negligible, checked: the draw curve scales with E, so the 600 N case is the same |
| slider E 2500 / 4500 | 393.7 / 385.7 | +1.2 / -0.8 % | negligible, checked |
| pin E 190 GPa | 387.6 | -0.3 % | negligible, checked |
| mu 0.1–0.3 | in the table | about ±12 % | carried in the table |
| support bound | stiff vs loose | about ×2.2 | carried in the table |

Independent check: `test_pin_options.py`. At the pinned bound, sigma_x(Ø5) = sigma_x(Ø3) × (3/5)³, within 1e-5.

## Parts each option forces to change, and the walls left

Each wall is the least wall, in mm, with today's value in brackets. A loaded metal wall under 2.0 mm is **bold**.
The 2.0 line is AUDIT_STANDARD E's investigate line.

### Ø4: not recommended (it fails the loose bound at 517 N)

- **Pin:** a new Ø4 headed pin with a clip, length as today (shank y -18.5..14.5). Not in stock (NORTH_STAR §4 has
  Ø3 dowels only).
- **PlateSliderV3 and _M boss** (R3.5, 7075): the wall left at a Ø4.0 bore is **1.50** (2.00). Growing the boss to
  ≥ R4.0 restores 2.0.
- **PlateMidarmV2 and _M eye** (R4.0, 7075): the wall left at a Ø4.1 bore is **1.95** (2.45). Growing the eye to
  ≥ R4.05 restores 2.0.
- **Four slotted plates**, slot 5.2:
  - bottom edge: 3.4 (3.9);
  - MidPlateV2 rear end: **1.93** (2.43) with the same cap centres, or 2.43 if the rear extremity is kept;
  - MidPlateV2 front end: 4.21;
  - OutPlate to the nut-pivot hole: 5.95.
- **Iglidur cushions**, four sliders (2x2 ×2, 4.3x0 ×2): bore 4.0, ends Ø5.1, and the flange grown from Ø6 to Ø7 to
  keep 1.5 mm.

### Ø5 (A3): recommended. Every metal wall ≥ 2.0 with the geometry below

1. **Pin:** a new Ø5 headed pin with a clip, shank y -18.5..14.5 as today, with the clip groove outboard of the
   M3 spacer as today.
   - The material must have a bending yield above 500 MPa: a hardened dowel-grade steel, for example ISO 8734
     type A, or a QT alloy steel.
   - The CAD assigns generic "Alloy Steel" (library yield 620, `assumed`). Ø5 is not in stock: it is a purchase.
2. **PlateSliderV3 and _M boss** (7075): R3.5 leaves 1.00 at Ø5.0 (CAD-16). Grow the boss to **R4.75**, which
   leaves **2.25**; R4.5 is the minimum (2.0).
   - The boss sweeps the slab y 8.1..10.0, between MidPlateV2 (≤ 7.5) and OutPlateV2 (≥ 10.5).
   - The nut-pivot axis is 10.3 from the boss centre at the rear stop. A R4.75 boss plus the pivot's R1.5 need
     6.25, so it clears.
   - CAD-C checks the sweep for anything else in that slab.
3. **Four slotted plates**, slot width 6.2 on the same axis z 6.0:
   - **Rear end:** keep the extremity at x -187.0697 (today's). The rear cap centre moves forward 1.0 to x -183.9697,
     R3.1. MidPlateV2's rear-end wall stays **2.43**. With CAD-16's same-centre variant it would be **1.43**,
     loaded at the rear stop.
   - **Stop on the mid sliders:** both OutPlateV2 slots run 0.3 deeper, rear cap centre x -184.2697 (extremity
     -187.3697). Only the 4.3x0 sliders in the 4 mm MidPlates take the stop.
   - **Front end:** the front cap centre moves forward 1.0, to x -16.7297. The extremity is then -13.6297, so the
     pin keeps today's forward travel with the slider of item 5. MidPlateV2's front wall becomes about 3.3: 3.71
     with CAD-16's centres, recomputed to the corner (-14.6, 12.05) that CAD-16 names. CAD-C re-measures it.

   Walls left at 6.2:

   | wall | now | at 6.2 |
   |---|---|---|
   | bottom edge z 0, all four plates | 3.9 | 2.9 |
   | MidPlateV2 rear end | 2.43 | 2.43 |
   | MidPlateV2 front end | | about 3.3 |
   | OutPlateV2 to the nut-pivot hole, R1.5 | | 5.55 |
   | OutPlateV2 mirror plate to the nut-pivot hole, R1.25 | | 5.80 |
   | OutPlateV2 to the front slot z 14.9 | | 5.8 |

4. **PlateMidarmV2 and _M eye** (7075, 2.5 thick per half): R4.0 leaves 1.45 at a Ø5.1 bore (CAD-16). Keep 0.1
   diametral clearance, bore Ø5.1, and grow the eye to **R4.75**, which leaves **2.20**.
   - The eye blends into the R25 profile arc, which moves with it.
   - **TRIG-CHK2** ("nut closing on the real midarm eye") must run on the grown eye.
5. **Iglidur W300 cushions**, four new sliders (2x2 ×2, 4.3x0 ×2):

   | dimension | new | today |
   |---|---|---|
   | bore | Ø5.0 | |
   | across flats | 6.1 (radial wall 0.55) | 0.55 |
   | end radius | 3.05 | |
   | flat | 3.0, kept so that the flank area does not shrink | |
   | flange | Ø8.0 (1.5 wall) | Ø6.0 |
   | flange thickness | 2.0 / 0.3 | 2.0 / 0.3 |

   - The arc centres are not symmetric about the pin: **0.5 behind, 2.5 ahead**. The pin then stops at
     x -183.52 as today, so the over-travel stays 1.8 mm (DESIGN_LOCK §2).
   - W300 behind the pin at the stop is **1.05** (2.05 today). It works in compression against the slot end, not
     as a metal wall.
   - At the stop it carries 17.7 MPa (as-built, 150 N hand, R 707 N over two mid sliders, Ø5 × 4 mm). On the
     frozen lever it is 31 MPa. The twin's W300 limit is 60.

### A6: Ø3 pin, support at |y| 3.2 and a bushed eye. Not recommended

- **New parts** that do not exist:
  - a metal (Al or brass) sleeve-slider replacing each 4.3x0 slider, tied in x to PlateSliderV3;
  - a midarm eye bush.
- **Midarm eye:** a Ø5 bush bore in the R4.0 eye leaves **1.50**, so the eye must grow anyway.
- **Stress:** at the limit at 600 N (500.3 MPa, as-built, mu 0.3) and over on the frozen lever (545).
- **End caps on the outer sliders:** 901–2593 MPa.

## What this hands to CAD-C, and what it does not check

- **To CAD-C:** check items 1–5 against STR-03's build. The pin load scales with the build's string force: Ø5 holds
  to 755–771 N. Re-measure the walls marked "about" and confirm the boss sweep.
- **Not modelled:**
  - contact in the bore clearance;
  - plate yaw stiffness between the bounds (the bounds carry it);
  - shear deformation (L/d about 2 for Ø5);
  - the stress concentration at the plate edge;
  - fatigue.
- **Front pin D1:** stays Ø3. Its z-plane bending is at most 126 MPa on the hook path (as-built, mu 0.3,
  simulated). Its x bending from mu·N1 is not modelled.
