# FE-AUTOREF handoff: the FE tool refines the mesh by itself

## Plain summary

`fe.solve(case, adapt=True)` now refines the mesh by itself. It solves, finds the elements where the stress changes
fastest near the peak, makes the mesh finer there, and solves again. It stops when the peak inside `peak_in` moves by
3 % or less between two rounds at the same place. It is off unless asked: no existing case and no cache key changes
(a test pins the five closed-form checks' keys taken before this task).

- **Textbook checks, no hand refinement (simulated, this PC):** Kirsch hole Kt 3.061 against 3.03 for finite width
  (+1.0 %), 3 rounds, 11 s. Stepped flat bar with an r 5 shoulder fillet: 214.6 MPa, Kt 2.146 against Peterson's curve
  fit 2.09 (+2.7 %) and against a hand-refined mesh at h 0.06 mm 214.7 MPa (−0.04 %), 3 rounds, 4 s against 15 s.
- **Sharp corners are not chased:** a sharp step gives 167.5 → 327.6 → 567.1 MPa as h goes 4.1 → 0.82 → 0.20 mm.
  The loop records it as `not_converged`, masks it and converges on what is left. If the final peak sits right at the
  edge of such a spot, the convergence line says it is the corner's tail, not a fillet value.
- **Real cases:** not finished. Both ran on this PC (Winder had FE-MOVE3's queue ahead of every round) and both stopped
  at this PC's memory cap (140 000 nodes, about 3 GB) before the loop's own 3 % check:
  - **FE-CAM shot (154 gr E35 p2_sized), hand-tuned 498.3 MPa at the H1 root (key 13c2067c4c68972d, 88 485 nodes,
    Winder 177 s, 2.06 GB):** adaptive 246.0 → 377.6 → 491.8 MPa in 3 rounds, peak 0.43 mm from the hand one, −1.3 %
    (at the hand peak's spot −1.7 %; at the adaptive spot the two meshes agree to 0.4 %). h at the peak 0.063 mm;
    94 212 nodes, 2.26 GB, 570 s in all on this PC. The next round needs ~263 000 nodes: Winder.
  - **FE-1212 trial 13 shot, hand-tuned 334.3 MPa at the H1 root (key 7d722f28235479d0, 190 279 nodes, this PC 290 s,
    3.93 GB):** adaptive 309.4 → 305.6 MPa in 2 rounds (53 678 nodes, 0.91 GB, 75 s). Round 1 refined the spot at
    (−69.93, 95.39, 23.32) first (305.6 MPa; the hand mesh there 323.3); the H1 root is still at 294.7 (−11.9 %): not
    refined yet. The next round needs ~179 000 nodes: Winder.
  So the hand-free loop reaches FE-CAM's converged peak in the right place, but the acceptance line (both cases within
  3 % *and* converged by the loop) is not met yet. The adaptive meshes are 2–3× larger than the hand tubes for the
  same accuracy (the size field refines every element above 0.6 × the peak; the tubes only the fillet line).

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
6. **Outside the peak zone the size field asks for nothing (the global h)**, so gmsh meshes there as in round 0. The
   first version copied the last round's element sizes everywhere: on FE-CAM that made a sliver tet at a small CAD face
   (−69.14, 94.96, 23.89) twice in a row, even after halving the sizes there. Cost: after a singular spot is masked,
   the refinement elsewhere starts again from round 0's mesh (the sharp-step check takes 6 rounds).
7. **Grade 0.8 mm per mm** (was 0.4; the hand tubes use 0.5–1.3) and the node estimate corrected by the last round's
   measured ratio (it ran 1.3–2.3× high).
8. **The real cases ran on this PC, not Winder:** three FE-MOVE3 solves were queued ahead of every one of my rounds.
   The node cap here keeps ccx near 3 GB (CLAUDE.md), and that cap is what stopped both cases.

## Next steps
Done and committed: the loop, the tests, the CALCULIX.md section, the proof script; textbook proofs and the partial
real cases in `docs/fe/autoref/results.json`. Left: the two real cases run to the loop's own convergence, on Winder.

1. When Winder's queue is short (`C:/PX2work/fe_cache/_winder_queue/`), from the worktree:
   `PYTHONPATH=. C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -u -m docs.fe.autoref.run_proof cam fe1212 > scratch/autoref_winder.log 2>&1`
   (Winder is the default there, `max_nodes` 420 000, about 15 GB on Winder). Winder rounds have their own keys (local
   ones carry "local" in the key), so they start at round 0: about 4–5 rounds each, a few minutes a round.
2. FE-1212 needs its geometry module and STEP: from main once FE-1212 merges, else
   `git show run2/FE-1212:docs/fe/fe1212/cam1212_geom.py > scratch/fe1212/cam1212_geom.py` and
   `git show run2/FE-1212:docs/fe/inputs/LeftCam_2026-12-12_trial13.step > scratch/fe1212/LeftCam_2026-12-12_trial13.step`.
3. Local round keys (this PC): FE-CAM e14d00634014ed15 → d9c990843507c201 → d4c8f65e07c50e43; FE-1212
   8c3d5be17868272f → b24131621308e7bd.
4. If the loop is still too heavy on Winder, the lever is `frac` (0.6 → 0.75 cut FE-CAM's round-2 estimate from
   ~167 000 to ~120 000 nodes, offline check) or a smaller cut per round (`min_cut` 0.25 → 0.4). Change a default only
   with the textbook tests re-run.
5. Then put the converged numbers, time and memory against the hand runs in the summary above.
