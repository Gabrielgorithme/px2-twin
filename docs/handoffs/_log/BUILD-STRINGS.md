# BUILD-STRINGS: how the page's computed numbers were made (2026-12-23)

## Lengths and twist (hand formulas, assumed cord diameters from STR-SIZE)
- Eye loop (STR-SIZE `loop_len`): L = 2 sqrt(x² - r²) + r (pi + 2 asin(r / x)), x = throat to pin centre, r = pin radius + half the served leg.
  String x 12, r 3.559: 36.24. Cable cam eye x 12, r 7.682: 53.24. Knob eye x 14, r 7.479: 55.60.
- Finished pin to pin: string 529.27 + 2 x 12 = 553.27. Cable throat to throat 165.32 - 14 = 151.32; + 14 + 12 = 177.32 on Ø12 / Ø13 pins.
  Cam eye (53.24 long) on a Ø12 pin, r 7.182: x 13.36, so 178.68 on two Ø12 pins.
- Shortening by n turns, strands spread evenly over radius R (mean r² = R²/2) and sharing length: dL = (pi n R)² / L; per turn 2 dL / n.
  String L 529.27, R 0.9475: 8 turns 1.07, 11 turns 2.03 (0.37 per turn), 15 turns 3.77 (0.50 per turn).
  Cable L 151.32, R 1.1215: 2 turns 0.33, 3 turns 0.74 (0.49 per turn), 4 turns 1.31. Checked against CORD's outer-strand figures (0.5 % at 1/2 turn per inch, 1.1 % at 3/4).
- One wound turn = 2 (L + dL) + both eyes: string 1135.1, cable 413.0. Posts of diameter d: c-c = (turn - 2 pi (d/2 + bare leg/2)) / 2, bare legs 1.34 / 1.585.
- Serving thread = length / t x pi (d + 0.9 t): .017 string 1.66 + 2 x 2.31 + 2 x 0.46, cables 2 x (0.76 + 0.19) = 9.1 m; .030 2 x 0.52 m.
- Stretch at the bedding load: 13 kN per strand (slow, CORD): 650 / 130 000 x 553 = 2.8; 1400 / 182 000 x 177 = 1.4.

## Length sensitivity in the bow (draw_force, p2_sized, limb E 35, fixed-length strings, draw step 1 mm; simulated)
`B.build_design(load_definition("p2_sized"))`, then `delta_Ls_mm` or `delta_Lp_mm` moved by ±1 before `SIM._solve`, with the seats, kink and probe of
`docs/strings/DRAW-STRETCH/study.py`. Strain is `strain_total_pct` at full draw on the nut seat; energy is brace to latched.

| Case | Axle to axle at brace | Tp / Ts at brace, N | Latched force, N | Strain, % | Energy, J |
|---|---|---|---|---|---|
| base | 256.00 | 29.8 / 80.2 | 368.9 | 0.7371 | 15.45 |
| cables +1 | 258.42 | 26.4 / 72.2 | 352.8 | 0.7134 | 14.47 |
| cables -1 | 253.59 | 33.2 / 88.0 | 385.2 | 0.7604 | 16.45 |
| string half +1 | 256.90 | 28.7 / 76.8 | 362.8 | 0.7291 | 15.11 |
| string half -1 | 255.11 | 30.8 / 83.6 | 375.0 | 0.7452 | 15.79 |

The string's rest position moves only 0.1 mm per mm of cable and 0.3 per mm of string half: too little to read, hence the axle distance as the check.

## Chronograph bands, 190 gr (12.31 g), limb E 35
15.45 J x efficiency from `data/twin/bolt_best_estimate.json` at 222.5 kN: upper 0.819, best 0.764, low 0.700, high 0.822.
Energy 12.65 / 11.80 / 10.82 / 12.71 J; speed 45.3 / 43.8 / 41.9 / 45.4 m/s. 11 J is 42.3 m/s.
