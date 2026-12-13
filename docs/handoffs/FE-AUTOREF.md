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
- **Real cases (simulated, this PC; Winder's queue held other tasks' solves for the whole session):**
  - **FE-CAM shot (154 gr E35 p2_sized), hand-tuned 498.3 MPa at the H1 root (key 13c2067c4c68972d, 88 485 nodes,
    Winder 177 s, 2.06 GB): the loop converged by itself**, 246.0 → 377.6 → 491.8 → 499.5 → 497.1 MPa in 5 rounds,
    −0.48 % between h 0.042 and 0.026 mm at the peak. **497.1 MPa, −0.24 % from the hand peak, 0.15 mm from it** (the
    hand mesh at the same spot: 498.3). Final round 138 723 nodes, **3.21 GB** ccx (a little over the 3 GB guide: the
    local `max_nodes` 140 000 is just at the edge), **1 283 s in all** (5 rounds, this PC) against the hand run's 177 s
    on Winder. Final key 25f656b7a6436323.
  - **FE-1212 trial 13 shot, hand-tuned 334.3 MPa at the H1 root (key 7d722f28235479d0, 190 279 nodes, this PC 290 s,
    3.93 GB): the loop converged by itself**, 309.4 → 305.6 → 326.5 → 331.7 MPa in 4 rounds, +1.57 % between h 0.17
    and 0.098 mm at the peak. **331.7 MPa at (−60.51, 71.18, 23.30), −0.8 % from the hand peak, 0.17 mm from it**
    (adaptive value at the hand peak's place 331.5 MPa, −0.84 %). Final round 72 592 nodes, **1.26 GB** ccx, **401 s in
    all** (4 rounds, this PC) against the hand run's 290 s and 3.93 GB. Final key 40dbcbe6ed5af619. Round 3's raw peak,
    443.9 MPa at (−65.19, 68.45, 23.32), sits on a small CAD face where gmsh made slivers that the loop had re-meshed
    (363.5 MPa there the round before, 271.0 on the hand mesh): registered as a `not_converged` sliver artifact and
    masked (Decision 14), not quoted as a stress.
  - Both runs flag a `peak_in` blind spot at (−63.05, 73.70, 23.32) (FE-CAM 582 MPa adaptive, 612.7 MPa on the hand
    mesh): the case's own `peak_in` leaves that spot out, so it is the case's choice, not the loop's.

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

9. **Focus instead of stopping when a round is too heavy (continuation 1).** When the next round would need more than
   `max_nodes`, the loop now refines only elements at >= 0.75 x peak, by a halving (`focus_frac`, `focus_cut`), and
   stops only if even that is too big. Offline on FE-CAM's round 2: plain round 3 ~350 000 raw (≈217 000 corrected),
   halving only 188 000, frac 0.75 + halving 144 000 raw; it took 70 721. Alternatives: change the default `frac` or
   `min_cut` (rejected: it changes the textbook rounds; a first version that focused from the second round on moved
   the Kirsch peak node 0.076 mm off the hole edge, failing the 0.05 mm test, which stays as it is), or wait for
   Winder (its queue held other tasks' solves all session). Below `max_nodes` nothing changes, so the five textbook
   checks keep their rounds and keys.
10. **No same-place condition on focus, and "same place" includes the last round's ridge.** On FE-CAM the peak walks
    along the H1 fillet root as h shrinks (−61.15 → −59.65 → −60.23 → −59.93 mm in x, 0.3–1.5 mm a round) while the
    value settles (499.5 → 497.1 MPa); the old rule (within 3 h, 0.13 mm at the end) never called two rounds the same
    spot. Now two peaks are also the same spot when the last round's mesh already had >= (1 − tol) x its peak within
    its own h of the new peak. A wrong spot would show a drop there, so it does not pass a moving hot spot off as
    converged. Alternative: a fixed 1 mm radius (rejected: arbitrary, and too wide for the textbook bars).
11. **The node estimate is corrected by the measured/raw ratio** of the last round (the first version divided by the
    already-corrected estimate, which compounded).
12. **Sliver re-mesh: a slight size change (×0.8, 1.6, 0.6, 1.25, 0.5 from the round's own field), not repeated
    halving.** On FE-1212 round 3, halving four times grew the flat elements at (−64.85, 69.13, 23.32) from 38 to 2 392;
    the hand case had two 0.06 mm balls ~1 mm from there for the same small CAD face. The CALCULIX.md advice for a flat
    element is "change h slightly".
13. **`ADAPT_VERSION` 2.0**: each loop-logic change above bumped it, so no stale loop record replays (one did, once,
    with the same version: the first focus test replayed a record of the abandoned variant).
14. **A peak on a sliver patch is a mesh artifact, masked and reported (continuation 2).** Rule: the round re-meshed a
    sliver, its peak sits within 1 mm of that patch, and the round before had less than (1 − tol) x that peak within
    the same radius. Then the spot goes into `not_converged` with `kind: "sliver"`, its value and the round-before value,
    and the peak is read again from the same round's fields (utilisation too, also when the record replays). 1 mm:
    the flat elements' centre (−64.82, 69.15) sits on the small face and the stress artifact on its edge, 0.79 mm away;
    the hand case put its 0.06 mm balls ~1 mm from there for the same face; the patch radius alone (3 local h,
    ~0.15 mm) missed it. Alternatives: keep sliver-patched elements out of the next round's candidates (rejected: the
    artifact would still be read as this round's peak and the loop would chase or stop on it), or a mesh-quality filter
    in the peak read of every solve (rejected: changes existing results and keys). Only acts after a sliver patch, so
    FE-CAM and the textbook rounds (no patch) are unchanged; unit test `test_adapt_sliver_artifact_rule`.
15. **FE-1212's proof comes from this PC's cached rounds, not a fresh Winder run.** With Decision 14 the loop converges
    on rounds 0–3 already solved here (max 1.26 GB, under the 3 GB guide), so no new solve was needed; a Winder rerun
    would repeat the same four rounds under other keys for no new information.

## Next steps
None for this task: both real cases and the three textbook checks converge by the loop; `results.json` holds every
number (`PX2_PROOF_WHERE=local python -m docs.fe.autoref.run_proof fe1212` replays FE-1212 from cache at once).
Local round keys (this PC): FE-CAM e14d00634014ed15 → d9c990843507c201 → d4c8f65e07c50e43 → 0caa994e53fd4d35 →
25f656b7a6436323; FE-1212 8c3d5be17868272f → b24131621308e7bd → 2d5335f652d77220 → 40dbcbe6ed5af619. FE-1212's
geometry is read from `scratch/fe1212/` (from run2/FE-1212) until FE-1212 merges.
