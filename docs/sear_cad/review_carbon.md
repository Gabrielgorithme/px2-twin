# Independent Expert Review: SEAR-7075D (All-7075-T6 Home-Machined Sear)

## 1. Verdict Trust and Weakest Points
**Architecture trusted; "ready-to-cut" verdict not yet trusted [opinion].** R3 is the right all-7075 physics route because 77% of
sear inertia sits in the cheek bush assembly (`SEAR-7075C.md`), cutting lock-pin fatigue to `u = 62.8 / 369.8 = 0.170`
(`hand_rows.json`) [computed]. However, five technical gaps make the real margins much thinner than the summary table claims:
- **Uncoupled `v = -1.00 mm` geometry:** `hook.py`, `stop_dyn.py` and `pivot3d.py` keep today's axle (`v = -0.52`), rest `-0.805°`
  and close `4.8°`; the omitted `|-1.00 - (-0.52)| = 0.48 mm` bush shift exceeds the `0.537 - 0.276 = 0.261 mm` Wide open-rest
  bush-to-liner clearance (`hand_rows.json`) [computed] and leaves `S9`/`F3`/`S12` unverified at `v = -1.00, c = 5.49°` [opinion].
- **12-draw sample (`latch_rows.json`):** 12 draws miss a 5% failure tail `0.95^12 = 54.0%` of the time [computed]. Excursions
  from nominal (`3.788 - 3.293 = +0.495°` creep; `0.9079 - 0.8410 = -0.0669 mm` R3 [computed]) imply `σ ≈ 0.495/1.65 = 0.30°` and
  `0.041 mm`, putting `3σ` tails at `~4.19° > 4.0°` and `~0.785 < 0.80 mm` [estimated: normal tail from 12-draw max].
- **Pivot S12 masking, clearance, fatigue & fretting (`pivot3d.json`):** The `0.15 mm` boss moves the face to `5.25 + 0.15 = 5.40`
  `mm`, so a `0.20 mm` mask reaches `y = 5.20 mm` (`S12_boss_interior`), reading **412.1 MPa** (`426.2 MPa` at `0.12` boss;
  `493.4-499.7` at the sharp edge) vs `395.8 MPa` quoted for `y <= 5.05` [computed]. With `+10%` tol, `412.1*1.10 = 453.3` and
  `426.2*1.10 = 468.8 > 460 MPa`; at `517 N` shots, `412.1*517/600 = 355.1 MPa` (`390.6 > 369.8 MPa` stacked 25k limit) [computed].
  Zero-play FE also omits `10-20 µm` running-fit stress concentration (`+10-20%` [estimated: loss of pin-bore conformity]) and
  `sqrt(2.03^2 + 2.92^2) = 3.56 µm` cyclic pin-flexure fretting (`1.0x` used vs `1.5x` at pressed holes) [computed slip; opinion].
- **Missing load cases (sear bounce, fast pull, drop, dry fire):** `stop_dyn.py` ends at `Fn = 0` with zero normal damping [opinion].
  At 50% TPU restitution [estimated: elastomer impact hysteresis], bounce energy is `0.5*247 = 123.5` to `0.5*402.6 = 201.3 mJ`—
  `123.5/3.7 = 33.4x` to `54.4x` the `3.7 mJ` snap in `SEAR-7075D.md`, scaling bare-pad stress by `sqrt(33.4) = 5.78x` (`636-1012`
  `MPa`) [computed] while a pulled trigger rotates the conforming pad away [opinion]. Post-break `36.2 N` pull (`I = 9.40e-6 +`
  `1.0e-6 + 0.005*0.0291^2 = 1.463e-5 kg·m²`) moves the trigger `0.5*(36.2*0.0291/1.463e-5)*0.002^2 = 8.25°` in `2 ms` [computed]
  (past `5.0°` cap) onto the upper `15.14°` lipless CA-glued liner under `<= 0.6*912.4 = 547.4 N` traction [computed]. The `9.06 g`
  hook (`hook.json`) at `~28 mm` `+x_B` of `PT` gives `0.00906*28*1962 = 498 N·mm` CW pull torque in a `200 g` butt-down drop vs
  `17.36*29.1 = 505.2 N·mm` floor hold [computed on estimated 200 g shock]. Dry-fire nut rebound into the open sear is unchecked [opinion].
- **Wear, anodise & radii:** Pivot mean bearing is `1274.1/(2*3.0*1.89) = 112.4 MPa` (`96.8` at `517 N`) [computed]; bare 7075
  there, under the steel spring leg, at bush ends without steel washers, and at 7075-on-7075 close pads risks galling/wear that
  erodes `0.041 mm` R3 margin [opinion]. Type II/III anodise (`+5-25 µm`/face) shifts fits and cuts 7075 fatigue `15-35%` [estimated:
  Al2O3 crack knock-down], failing `S12` (`355.1`), `S9` (`374.4*517/600 = 322.6` [computed]) and `F3` (`312.7 MPa`) [opinion].
  Boss exits need `<= 0.04 mm` polish (`0.2` chamfer gave `505 MPa`), and `S9`'s `9°`-faceted `R1.05` needs a true arc [opinion].

## 2. Out-of-the-Box Improvements (All-7075 + Stock Steel, Home-Machinable)
| Improvement | Effect | Cost | How to Verify |
|---|---|---|---|
| **2-half split sear** (`y = 0` split, stack-reamed) + set existing `TRIG-STOCK` eccentric rest bush at assembly | Cuts `S12_boss_interior` `-33.7 MPa` (`467.9 - 434.2`, `pivot3d.json`) & deletes `529-602 MPa` lock-pin gap spike; D12-like scatter adds `+0.185°` creep (`3.788 - 3.603°`) & `+0.024 mm` R3 (`0.8648 - 0.8410`, `latch_rows.json`) [all computed] | 2 sear parts instead of 3 (2 setups each) + 1 dowel subplate [opinion] | Refined `monoboss` `pivot3d.py` at `v = -1.00`; `>=500`-draw `latch_wide.py` w/ calibrated rest [opinion] |
| **Pocketed `1.65 mm` TPU close-stop pad** (`0.15 mm` proud, upper half tapered off above `z_B 2.5`) | `+0.150 mm` clearance (`0.515 - 0.276 = 0.239 >= 0.20 mm` 2-pivot stack); stiffness `143.5*12.25/1.65 = 1.07 N/µm` cuts `3.7 mJ` snap to `sqrt(2*1065*3.7)/12.25 = 7.2 MPa` & `123.5 mJ` bounce to `41.8 MPa` [all computed] | One `1.5x3.5 mm` setup-1 pocket/half + `<0.1 g` printed TPU [opinion] | Sweep over `th = -1.55..19.9°`; run `stop_dyn.py` to `10 ms` past rebound [opinion] |
| **`Ø1.5x7` stock cross-pin liner lock** (`R28.1`, `7 mm` centre band) + `+5°` upper channel + `4.5 mm` liner + `4 mm` tapered tip | Zero glue demand (`28.1 - 0.75 - 26.61 = 0.74 mm` bush clearance); `4.5 mm` liner cuts `408 N` strain to `0.3155` (`1 - 0.3155/0.40 = 21.1%` margin) & forces `-4.6%` (`571.0*641.5/672.5 = 544.7 MPa` axle, `stop_dyn.json`) [computed]; `+5°` covers `th ~10°` & tip taper cuts drop torque `~35%` [estimated: geometry scaling] | One `Ø1.5` setup-2 hole/half + `0.5 mm` shift (`2.38 - 0.5 = 1.88 mm` to nut [computed]) | `hook_fe.py` w/ `Ø1.5` hole in `21 MPa` zone; CAD mid-plate check above `z_B 0` [opinion] |
| **Stock `3x4.5` SF-1 steel-backed PTFE bushes in frame plates** (`|y| >= 5.5`) + bare greased 7075 sear bores (no anodise) | PTFE bush takes `48.8°` sliding (wear life unknown; compliant hold drops boss-edge peak `493.4 - 484.7 = 8.7 MPa`, `pivot3d.json` [computed]); bare 7075 keeps `100%` of `369.8 MPa` 25k limit vs `15-35%` anodise loss [estimated: S-N data] | Two stock `3x4.5` bushes in reamed `Ø4.5` frame holes; `R11 = 1.55 mm` untouched [opinion] | `pivot3d.py` w/ `+0.012 mm` bore play & bush stiffness; 500-cycle dry-cock check [opinion] |

## 3. Close-Stop Pad Clearance (0.185 vs 0.20 mm): Real Problem and Fix
**Yes—it violates the `0.20 mm` rule and hides a real rub/unlatch risk [opinion].** In `SEAR-7075D.md` and `close_ear.json`, S1/S2
nominal clearances (`0.365 / 0.374 mm`) minus the stated `0.18 mm` (`0.188 mm` in `close_ear.py`) leave `0.185 mm` (`0.177 / 0.186`
`mm < 0.20 mm`) [computed]. Worse, `close_ear.py`'s `0.188 mm` omitted the two frame-plate hole tolerances (`2*0.04`) and second
pivot play (`0.008`) present in `hand_rows.py`'s `0.276 mm` stack (`0.276 - 0.188 = 0.088 mm`), plus the `±0.26°` latch spread
(`0.26*pi/180 * 11.992 * 0.828 = 0.045 mm`), leaving a true linear worst gap of `0.365 - 0.276 - 0.045 = 0.044 mm` [all computed].
Because the pad normal `(+0.974, -0.225)` is `99.6%` radial to `PT` (`0.974*0.951 + 0.225*0.309 = 0.996` from `close_ear.json`)
[computed], the pad slides concentrically past the latched cheek throughout take-up (`-1.55°..3.79°`): burrs, grit, anodise or load
deflection can drag pull or hold the sear off latch (safety hazard) [opinion]. **Fix:** thin protrusion to `0.14-0.15 mm` (at `0.15`
`mm`: S1 = `0.365 + 0.150 = 0.515 mm`, leaving `0.515 - 0.188 = 0.327 mm` and `0.515 - 0.276 = 0.239 >= 0.20 mm`; closes at `7.708`
`+ 3*0.28 = 8.55° = latch + 3.06°` [computed]), taper off the pad above `z_B = 2.5 mm`, and pocket the §2 TPU bumper [opinion].

## 4. Must-Check Gate Before Cutting Metal
1. Re-solve `hook.py`, `stop_dyn.py`, `pivot3d.py` and cheek `S9`/`F3` on CAD read-back at `v = -1.00, c = 5.49°, rest = -1.55°` [opinion].
2. Check `MidPlateV2` vs hook centre band above `z_B = 0` in 3D CAD, and nut cocking sweep vs the `8.55°` close stop [opinion].
3. Run `>= 500` Wide draws in `latch_wide.py` with `COMP = "p3d"` (currently left on `"d2_7075"` fallback in code) [opinion].
4. Solve `pivot3d.py` with `10-18 µm` bore clearance, checking `y <= 5.20 mm` at `517 N` vs `369.8 MPa` (bores left un-anodised) [opinion].
5. Run `stop_dyn.py` through post-shot rebound (`10 ms`) against a pulled trigger (`3.3-19.9°`) and fast pull (`th` to `12°`) [opinion].
6. Verify `200 g` drop safety (on/off safe), true-arc `R1.05` at `S9`, steel bush thrust washers, and `<= 0.04 mm` boss edge break [opinion].
