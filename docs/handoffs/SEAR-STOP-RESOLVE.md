# SEAR-STOP-RESOLVE: on today's sear two spots miss the 0.85 target at the stop (u 0.90 and 0.86); 2.5 mm³ of metal fixes both

## Result (session 1, 2026-12-22)
Status: ready. No CAD edit. All stresses simulated (CalculiX), stiffest block (98A secant 200 MPa).
- **Dowel-hole edge: better.** 292 -> 263 MPa at 408 N (u 0.78), 386 -> 342 MPa at 600 N (u 0.74).
- **Nose-arm corner: worse, and it governs.** 283 -> **305 MPa at 408 N, u 0.90** (converged, +2.1 % from h 0.1 to
  0.05 mm); 373 -> 402 MPa at 600 N, u 0.87. Under the u < 1 fail line, over the 0.85 target.
- **Roller-axle bore: also over**, 290 MPa at 408 N, u 0.86 (converged, -0.3 %). It was not a row before.
- **The spec's guess was half right.** On the same model without the rounds the corner reads 254 MPa: the R0.75 round
  runs out into it and adds 17 % (h 0.2 on both). The rounds do lower the dowel hole (306 -> 261 MPa).
- **The old numbers came from a faulty model**: SEAR-CAD s20 had its nose-dowel and axle holes turned 2.79° from its
  own outline, and its lock pin in the hole that was filled. Old -> new therefore mixes that with the rounds.
- **Only the stiff end misses:** at the block's nominal secant stiffness (139 MPa) the corner is 254 MPa, u 0.75.
- **Fix, checked in FE at one density:** corner R0.75 -> R1.5 on the -Y cheek and axle lugs R2.0 -> R2.2: corner
  251 MPa (u 0.74), axle bore 277 MPa (u 0.82). Proposed as a geometry task below.
- Changed on the branch: `docs/fe/sear_stop/` and the two `sear_stop_lug_*` effort rows (218.1 / 292.4 -> 227.2 / 305.0
  and 287.0 / 375.6 -> 299.3 / 401.8 MPa).
- Auditor, check first: the hole positions (Decision 1) and the bore-selection check (Decision 3).

## Numbers
Limits (ledger #24): 338 MPa fatigue at 408 N, 460 MPa at 600 N. Target u 0.85 (#23, design target, not a breach).
Old = SEAR-CAD s20 (`docs/sear_cad/rb_field_s20/`). New = `docs/fe/sear_stop/stop.json`.

| Spot (vM, MPa) | 408 N old -> new | u | margin to 0.85 | 600 N old -> new | u | h 0.1 -> 0.05 |
|---|---|---|---|---|---|---|
| nose-arm corner R0.75 | 283.0 -> **305.0** | **0.902** | -5.8 % | 372.7 -> 394.5 (401.8 scaled from the fine 408 N mesh) | 0.858 (**0.873**) | +2.1 % |
| roller-axle bore | 318.2 (not reported) -> 290.1 | 0.858 | -1.0 % | 498.5 -> 382.1 | 0.831 | -0.3 % |
| nose-dowel bore edge | 292.4 -> 262.6 | 0.777 | +9.4 % | 385.5 -> 342.4 | 0.744 | +1.4 % |
| stop-face foot R1.5 | 259.3 -> 239.5 | 0.709 | +20 % | 341.7 -> 316.1 | 0.687 | -0.4 % |
| axle-lug layer step | 386.8 (sharp, singular) -> 189.9 | 0.562 | +51 % | 535.8 -> 250.1 | 0.544 | -2.2 % |

The 600 N column is one density (h 0.1). The model is linear with the same load direction, so the 408 N convergence holds.

| Governing corner against the block's stiffness | 408 N | u | 600 N | u |
|---|---|---|---|---|
| secant 200 MPa (stiff end, solved) | 305.0 | 0.902 | 401.8 | 0.873 |
| secant 139 MPa (nominal, scaled by force) | 254.3 | 0.752 | 334.9 | 0.728 |
| Gent 111 MPa (stiff end of that law, scaled) | 227.2 | 0.672 | 299.3 | 0.651 |

What the rounds did, same model, h 0.2, 408 N: corner 254.1 -> 296.2; dowel bore 305.7 -> 261.2 (372 on the sharp step
beside it, gone); axle step 256.6 -> 194.3; foot 242.5 -> 238.8 MPa.

Checks: CAD file hash today = the STEP's (adea466f); each bore 100 % held or loaded; unbalanced torque 0.8 % of the stop
torque. The corner stress is compressive (principal -304 / -10 / -5 MPa); it is still judged on von Mises against the
tension-based 338 MPa, as SEAR-CAD did, which is conservative for fatigue. The bore values are plain stresses, without
SEAR-7075B's 1.5 fretting factor (x1.5 on the axle bore would be u 1.29, on the dowel bore 1.17). SEAR-EDGE decided to
report that factor, not apply it, and it matters here only if those pins are pressed in the cheeks.

Keys: rounded 408 A/B/C 6d8579962e3f5527 / b13dd3974818c72c / ba172913a380944d; 600 B f7ad2291130dc146; before the
rounds 911bae40f2ffb9dc; proposal 0fdb4149637a2dbc.

## Decisions
- 2026-12-22 Decided: use the CAD solid with its own hole positions, not SEAR-CAD s20's model. The R3.3 nose lug and R2.0
  axle lug in s20's outline are concentric with the CAD's holes, not with the ones s20 cut (0.31 and 0.54 mm off); its
  lock pin sat at the old, filled hole. Reusing it "as is" would repeat a wrong part.
- 2026-12-22 Decided: write the holds in the pin's cylindrical axes. In s20 the split-face hold also clamped the pivot
  bore's edge round the pin (92 N in plane).
- 2026-12-22 Decided: 24 mesh elements per turn, and the script stops if a hole is under 99 % selected. A first try at
  7 per turn loaded 5 % of the lock-pin hole and read a false 588 MPa. SEAR-EDGE's solve was checked the same way: 100 %.
- 2026-12-22 Decided: keep SEAR-CAD's block loads (866 / 1141 N). With today's HSS backer they are 860 / 1134 N (0.7 % less).
- 2026-12-22 Decided: leave out 0.8 mm round the single stabilizer node (a point-load artefact) in the final read.
- 2026-12-22 Decided: update the two effort rows, since they carried the faulty model's lower values; no test changed.

## Next steps
Proposed geometry task (SolidWorks, backup first; a follow-on under "a short margin is fixed with geometry first"):
1. `Sear.SLDPRT`, -Y cheek: nose-arm corner R0.75 -> R1.5 (Ø3 end mill; today's R0.75 is also under the R1.1 rule, above
   its R0.6 minimum). +0.04 mm² of outline. Room: over the whole swing, at least 0.59 mm to every part (nut stop sleeve;
   the present cheek passes it closer), 1.56 mm to the Tensioner. Simulated 2D on the 12-21 twin meshes, which predate
   today's Tensioner edit; the other parts are held at the latch.
2. Both cheeks: axle lugs' outer radius 2.0 -> 2.2 mm. +1.5 mm² of outline. Room at the latch 1.46 mm to the triggers and
   1.87 mm to the trigger-block dowel. **Not cleared yet:** the triggers move during the swing and my check holds them
   still, so check the coupled swing in CAD first. The corner alone removes the worst miss; the axle bore is over by 1 %.
3. Re-solve the result with `docs/fe/sear_stop/stop.py` (new STEP and hash), two densities at the axle bore and corner.
R1.5 is a stock cutter size, not a proven minimum: nothing between R0.75 and R1.5 was solved.
