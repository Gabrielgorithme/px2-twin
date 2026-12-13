# FE-AUTOREF handoff: the FE tool refines the mesh by itself

## Plain summary

`fe.solve(case, adapt=True)` now refines the mesh by itself. It solves, finds the elements where the stress changes
fastest near the peak, makes the mesh finer there, and solves again. It stops when the peak inside `peak_in` moves by
3 % or less between two rounds at the same place. It is off unless asked: no existing case and no cache key changes
(a test pins the five closed-form checks' keys taken before this task).

- **Textbook checks, no hand refinement (simulated, this PC):** Kirsch hole Kt 3.060 against 3.03 for finite width
  (+0.9 %), 3 rounds, 8 s. Stepped flat bar with an r 5 shoulder fillet: 214.6 MPa, Kt 2.146 against Peterson's curve
  fit 2.09 (+2.7 %) and against a hand-refined mesh at h 0.06 mm 214.7 MPa (−0.01 %), 3 rounds, 6 s against 15 s.
- **Sharp corners are not chased:** a sharp step gives 167.5 → 319.9 → 591.8 MPa as h goes 4.1 → 0.84 → 0.19 mm.
  The loop records it as `not_converged`, masks it and converges on what is left. If the final peak sits right at the
  edge of such a spot, the convergence line says it is the corner's tail, not a fillet value.
- **Real cases:** REAL_CASES

## What was built
- `tools/fe/adapt.py`: the loop, the per-element estimate, the size field (gmsh PostView background field from a size
  at each corner node of the last round's mesh, stored in `<cache>/_sizefields/<sha>.npz`), singular-corner detection,
  the loop record `<cache>/_adapt/<key>/adapt.json`.
- `tools/fe/api.py`: `solve(..., adapt=None)`; the summary prints an `adaptive` line and any singular spot.
- `tools/fe/case.py`: `size_field` is an optional case key (omitted unless a round sets it, so old keys stay).
- `tools/fe/mesh.py`: adds the size field to gmsh's Min of fields when the case has one.
- `tools/fe/adapt_cases.py`: the fillet and sharp-step checks (a separate file: the closed-form checks' keys hash
  `cases.py`).
- `tools/fe/test_fe.py`: five new tests (keys unchanged, bad settings, Kirsch, fillet, sharp corner).
- `docs/fe/autoref/run_proof.py` → `docs/fe/autoref/results.json`: every number above and below.
- `docs/fe/CALCULIX.md`: "Adaptive refinement" section.

## Decisions
1. **Estimator: the nodal von Mises change across each element, weighted to where the peak can be**, not a full ZZ
   recovery. CalculiX's .frd gives only nodal (already averaged) stresses, so a ZZ error would need the integration
   point values (a .dat output per element, large). The change across an element is a gradient × h measure, cheap,
   and the target is the peak in `peak_in`, so only elements inside `peak_in` with at least 0.6 × the peak are refined.
   Around the current peak the size is always halved, so every pair of rounds is a real two-density check (the same
   rule as the existing converge=True pass).
2. **Singular corner rule:** two rises in a row above 3 % at the same place, the second at least 0.6 × the first. A
   smooth peak's error drops about 4× per halving (ratio ~0.25); a re-entrant corner keeps rising at a near-constant
   rate (ratio ~1). The spot is masked with radius max(2 h of the middle round, 3 h of the last) and the loop goes
   on; alternative (stop the whole loop) rejected because the real governing fillet is usually elsewhere.
3. **Proof cases keep their ~1 mm load-zone sizing balls; every hot-spot tube is removed** (all `refine` balls,
   `h_peak`, every field finer than 0.5 mm: FE-CAM 1 ball + 2 tubes, FE-1212 11 balls + 7 tubes). Without the load-zone
   balls, FE-CAM's case cannot be meshed for its own selectors: the string bearing band (z 19.7–22.7 mm) needs faces
   under ~1.4 mm to have all six nodes inside it, while support FIX1 (a 1.6 mm ball, 1.50 mm from the nearest node of
   the part) only catches a face on a coarse mesh. Those are properties of the hand-written case, not of where the
   stress peaks, so the balls stay and the adaptive loop owns all refinement for the peak. Alternative: rewrite the
   supports, rejected (it would change the case being compared).
4. **Round 0 selector retry:** when a load or support selects no face on the first mesh, h is halved once (not more:
   the FE-CAM cam at h 0.31 would be about 2 M nodes).
5. **Each round is an ordinary cached solve** (the case plus `size_field` = the size file's sha), so the cache, the
   checkpoint helpers and `fe.load(key)` work on every round unchanged.
