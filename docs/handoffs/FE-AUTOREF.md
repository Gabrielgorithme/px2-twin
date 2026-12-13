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
    3.93 GB).** Local rounds 309.4 → 305.6 → 326.5 MPa (rounds 0–2), then round 3's peak **443.9 MPa at
    (−65.19, 68.45, 23.32)** (key 40dbcbe6ed5af619). **That spot is a sharp edge of the model, not a mesh artifact
    (audit 12-13, corrected here):** the peak node sits on trial 13 STEP edge 211, part frame (−1.448, 16.458, 0.000),
    where the cam's z 0 underside meets the lobe wall plane below z 0. That is a 270° inside edge with no round, 1.46 mm
    long from F1 (−1.211, 17.050) to (−1.753, 15.695), where the R0.5 torus 243 begins. A point test 0.01 and 0.03 mm
    off the edge finds material in 3 of the 4 quadrants. The value rose 287.5 → 443.9 MPa as h went 0.075 → 0.031 mm
    (≈ h^−0.49; a 270° notch gives r^−0.456), on well-shaped elements (worst quality 0.29 within 0.1 mm). The flat
    elements are 0.64 mm away. As modelled it is singular: it has no finite value, and the real part's value is set by the
    tool radius left there (FE-1212's side). At round 3 the H1 root reads 331.7 MPa, +1.57 % from round 2's 326.5 between
    h 0.17 and 0.098 mm, −0.8 % from the hand peak, 0.17 mm from it. That is a converged pair at the hand peak's place,
    but the earlier statement "the loop converged FE-1212 to 331.7 MPa" was wrong: the loop reached it only by masking
    the edge as a sliver.
    **Under the corrected rule, on Winder (continuation 2, 12-13), the loop converged FE-1212 by itself: 332.2 MPa at the
    H1 root, −1.03 % between h 0.109 and 0.055 mm at the peak, −0.6 % from the hand peak and 0.50 mm from it along the
    same root** (the adaptive mesh reads 332.1 MPa at the hand peak's own place, −0.7 %). 9 rounds 309.4 → 305.6 → 326.5
    → 443.9 → 371.6 → (304.6 re-read) → 328.3 → 335.6 → 332.2 MPa, **295 s of Winder time in all** (80 s in CalculiX),
    largest round 90 421 nodes, **1.67 GB** ccx, against the hand run's 190 279 nodes, 3.93 GB. Final key
    d53a10fee4cfaae6. Edge 211 never rose round on round: with the mesh there at h_min (0.025 mm) its nodal value jumped
    with node placement (443.9 → 371.6 → 351.3 MPa at h 0.032 → 0.035 → 0.029 mm), so it is now registered as
    `unresolved_at_h_min` (masked r 0.74 mm, the edge is 1.46 mm long) and the loop went back to the H1 root (Decision
    18). Its stress is not quoted: as modelled it has no finite value.
  - Both runs flag a `peak_in` blind spot at (−63.05, 73.70, 23.32) (FE-CAM 582 MPa adaptive, 612.7 MPa on the hand
    mesh): the case's own `peak_in` leaves that spot out, so it is the case's choice, not the loop's.
    FE-1212 flags one at (−65.37, 70.21, 23.92): 338.7 MPa adaptive, 338.8 MPa on the hand mesh, the same; again the
    case's `peak_in`, not the loop.

## What was built
- `tools/fe/adapt.py`: the loop, the per-element estimate, the size field (gmsh PostView background field from a size
  at each corner node of the last round's mesh, stored in `<cache>/_sizefields/<sha>.npz`), singular-corner detection,
  the loop record `<cache>/_adapt/<key>/adapt.json`.
- `tools/fe/api.py`: `solve(..., adapt=None)`; the summary prints an `adaptive` line and any singular spot.
- `tools/fe/case.py`: `size_field` is an optional case key (omitted unless a round sets it, so old keys stay).
- `tools/fe/mesh.py`: adds the size field to gmsh's Min of fields when the case has one.
- `tools/fe/adapt_cases.py`: the fillet and sharp-step checks (a separate file: the closed-form checks' keys hash
  `cases.py`).
- `tools/fe/test_fe.py`: new tests (keys unchanged, bad settings, Kirsch, fillet, sharp corner, sliver rule, unresolved-at-h_min mask).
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
14. **A peak on a sliver patch is masked as a mesh artifact only if it sits on a flat element (rework, audit 12-13;
    replaces continuation 2's rule).** The rule now has three parts: the peak is within 1 mm of a sliver patch, it is new
    there (the round before had < (1 − tol) × it within the reach), and one of the peak node's own elements, or one
    whose centroid is within 2 local h, has tet quality 6√2·V/l_rms³ < 0.1. Continuation 2's rule had only the first
    two parts. It hid FE-1212 round 3's 443.9 MPa, a real singular edge, and reported "converged": an unsafe mechanism.
    0.1 is gmsh's usual bad-element level. In FE-1212 round 3 the elements at the peak have q ≥ 0.29 and the nearest
    q < 0.1 element is 0.64 mm away, so the spot is now an ordinary peak. Alternatives: drop the sliver mask entirely
    (rejected: a genuine artifact on a flat element would then be chased or stop the loop), or check only the peak
    node's own elements (rejected: a flat neighbour one element away can still distort the nodal average).
    `test_adapt_sliver_artifact_rule` now also covers a well-shaped rising peak 0.64 mm from a flat element, which must
    not be masked.
15. ~~FE-1212's proof comes from this PC's cached rounds~~ (withdrawn with Decision 14's old rule): the cached
    rounds end on the singular edge, so the loop needs new rounds there. Those run on Winder (it is free until 12-15,
    so no local solve), with the same node cap as this PC (`PX2_PROOF_MAX_NODES=140000`) so its rounds match the
    recorded ones.
16. **After a singular spot is masked, the loop reads the same round's peak again without it and refines around
    that peak** (before: the halo was switched off for one round, and refinement elsewhere started again from round
    0's mesh). This saves a round per singular spot. FE-1212's edge needs three readings (rounds 3–5) before it counts
    as singular, so `run_proof` gives FE-1212 `max_rounds` 9 (default 7). The singular rule itself (two rises > 3 %, the
    second ≥ 0.6 × the first) is unchanged. A rule seeded with the previous round's value at a new spot would classify
    it one round earlier, but was rejected: FE-CAM's coarse rounds 246.0 → 377.6 → 491.8 rise in the ratio 0.66, which
    such a rule could take for a singularity at a smooth fillet. `ADAPT_VERSION` 2.1.
17. **Where the FE-1212 spot is: classified by geometry, not by more mesh.** The STEP check (edge 211, the quadrant
    test) and the measured exponent settle it as singular as modelled. The coordinator (12-13 21:05) confirmed the
    same edge, and FE-1212 is adding the real tool radius there. FE-1212's files are not touched here.

18. **A peak still moving by more than 3 % with the mesh at h_min is registered `unresolved_at_h_min`, masked and the
    loop goes on (continuation 2, 12-13; `ADAPT_VERSION` 2.2).** The Winder run under the v2.1 rule stopped at round 5
    with "h_min reached at the peak without converging" and never got back to the H1 root: at edge 211 the mesh cannot
    get finer than h_min, so the singular rule (three rising rounds) never fires; the values jump with node placement
    instead (443.9, 371.6, 351.3 MPa). A peak that does not settle at h_min (0.025 mm here, an eighth of the smallest
    corner radius his end mills leave, r 0.2, DESIGN_LOCK) is a singularity or a feature below what the mesh resolves: either way not a finite peak. The mask
    starts at the streak's spread + 3 h and doubles, up to 2 mm, while the re-read peak sits on its rim (the next node
    along the same edge); the stop "h_min reached" stays when fewer than 2 rounds are left, when the change is within
    tol (stable at h_min), or when nothing off the rim is found within 2 mm. Alternatives: lower h_min (rejected: an
    edge has no finite value, so it only costs rounds), or grow singular masks the same way (not done: not needed by
    any case so far, and it would change the sharp-step check). The value is reported, never quoted.
19. **FE-1212's geometry restored into `scratch/fe1212/` from `run2/FE-1212`** (`docs/fe/fe1212/cam1212_geom.py` and
    `docs/fe/inputs/LeftCam_2026-12-12_trial13.step`): the ignored folder was gone from this worktree. Both files are
    byte-identical (sha256) to the copy in another worktree, and round 0 reproduced the recorded local round 0 exactly
    (29 643 nodes, 309.4 MPa at the same place). `run_proof` still reads it from `scratch/` until FE-1212 merges.

## Next steps
- None for the loop. FE-1212 converged by itself on Winder (above); FE-CAM converged earlier and is unaffected by
  Decision 18 (its loop never reached h_min at its peak). Rerunning `python -m docs.fe.autoref.run_proof fe1212` with
  `PX2_PROOF_WHERE=winder PX2_PROOF_MAX_NODES=140000` replays from cache (round keys b7cc31f00227c694 → c0e7efa55fa30e3b
  → 3959390df2000fcd → 10ee60264837df03 → b3f01e56326a7c7e → 976312613786e942 → 49512cf33cf63acd → 3a4d32599a035ac3
  → d53a10fee4cfaae6).
