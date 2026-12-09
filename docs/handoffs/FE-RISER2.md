# FE-RISER2: the riser solves that waited for Winder (session 1)

**Plain summary (for Gabriel).** Every number is `simulated` (CalculiX on Winder) unless marked. Loads, supports and
the fused-assembly model are FE-RISER's, unchanged (`docs/handoffs/FE-RISER.md` §2-3). Riser bodies quoted at
7075-T6, Sy 503 MPa (FE-RISER-MAT, Gabriel 12-09).

- **The whole-riser dry fire now converges.** Peak **346.7 MPa** at the R1.5 end of the lightening window nearest
  the body seat, (-285.59, 24.22, 26.03), **+0.4 %** from local h 0.3 to 0.15 mm (two densities, 488k → 493k nodes,
  PARDISO, 12.56 GB on Winder). On 7075-T6: **u 0.689, margin 1.45** (with FE-RISER-MAT's +4.1 % stiffness bound:
  360.9 MPa, margin 1.39). It does not yield.
- **It confirms the submodel.** FE-RISER session 4 read the same corner on a submodel driven by the old,
  unconverged global solve: 344.7 MPa. The converged whole riser gives 346.7 MPa (+0.6 %). The slot-end answer
  stands; the 344.7 row in FE-RISER's spot table is the submodel, this one is the whole riser.
- **The twin has a dry-fire riser field now**, RiserLeft and (mirrored, see below) RiserRight: twin peak 339.5 MPa
  vs FE 346.7 MPa (-2.1 %), 187 coinciding points, peak vertex within one element. Registered in
  `data/fe_fields/manifest.d/FE-RISER2.json`.
- Every other spot the whole dry-fire riser reads above the slot end sits on a support-model edge already masked
  in the field: the singular rear corner next to the RearLimbHolder's butt lip (524 MPa, FE-RISER §4b, +42 % per
  mesh halving) and the corner of the bonded body-seat face (892 MPa at a vertex). Neither is a stress.
- **RiserRight's own solve and the RiserClamp dry fire with the new seat load**: see `## Next steps`.

## Dry-fire spots at Sy 503 MPa (7075-T6 riser body)

| Spot | Model | vM (MPa) | Two-density | u / margin (503) | Note |
|---|---|---|---|---|---|
| RiserLeft#1, R1.5 end of the window nearest the body seat (-285.59, 24.22, 26.03) | whole fused riser, 508ec309ab445a78 | **346.7** | +0.4 % (h 0.3 → 0.15) | **0.689 / 1.45** | governing riser spot in a dry fire; +4.1 % E bound: 360.9, margin 1.39 |
| same corner | submodel 39b2262dad764fcf (FE-RISER s4) | 344.7 | -0.3 % | 0.685 / 1.46 | driven by the old global 606b230d42945f75; agrees within 0.6 % |
| riser rear end, R≈1.8 slot-face corner (-342.39, 57.48, 18.27) | 508ec309ab445a78, outside peak_in | 524.4 | — | not quoted | singular (FE-RISER §4b, 369 → 984 MPa per halving), masked in the field |
| corner of the bonded body-seat face (-306.08, 17.65, 23.0) | field vertex | 892 | — | not quoted | end of a face held bonded to a rigid body: support-model edge, masked |

Seat reactions (dry fire, per side): body seat 2400 N, clamp seat 2406 N (the old unconverged record: 2390 N);
applied 3790 N, equilibrium 0.00 %.

## What changed

- `docs/fe/riser/run_fe_riser.py`: `riser_dry_case` and `riser_right_case` use ccx's iterative Cholesky only for
  local solves (`PX2_FE_WHERE=local`); on Winder the default PARDISO, like every other riser solve.
- `docs/fe/riser/results.json`: `riser_RiserLeftAsm_dry_fire_EA300_E40` is now 508ec309ab445a78 (converged,
  `replaces` 606b230d42945f75, kept in the cache: the slot-end submodel's cut faces were driven by it).
- `docs/fe/riser/register_fields.py`: dry-fire RiserLeft field (mask: the dense flange ring, the rear corners,
  the model edges) and its mirror on RiserRight go to `manifest.d/FE-RISER2.json`; the RiserRight entries keep
  the *approximate* tag until `docs/fe/riser/right_vs_mirror.json` shows every solved state agrees within 5 %,
  then the tag is dropped and the check is recorded (`mirror_check`), else the solved fields are registered. It
  keeps the `display_mesh_note` FE-EXPORT edited by hand in FE-RISER.json (regenerated file byte-identical).
- `docs/fe/riser/compare_right.py`: RiserRight solve vs mirrored field, vertex by vertex (peak, location, max
  difference over the unmasked vertices), into `right_vs_mirror.json`.
- `tests/test_fe_riser.py`: the RiserRight test accepts the tag dropped only with a passing comparison (acceptance
  line 2 authorises it); new tests for the dry-fire record and FE-RISER2.json fields, and this handoff.

## Decisions

1. **PARDISO on Winder, iterative Cholesky only locally.** The iterative solver was FE-RISER's way to fit the MSI;
   on Winder the direct solver is faster and is what the latched and shot riser solves used, so the dry fire and
   RiserRight are solved the same way. Alternative: keep the iterative key (also on Winder: slower, a different
   solver from the solves it is compared with).
2. **The converged whole riser replaces the held-back global record; the submodel row stays.** Both are listed;
   the whole riser is the governing number (346.7, the higher). Alternative: re-drive the submodel from the new
   global (the 0.6 % gap is inside the convergence band; no new information).
3. **Dry-fire riser fields baked (`mode: none`)**, like the shot: the bending pair and the 1.9 kN butt push do not
   scale together (FE-RISER decision 1).
4. **RiserRight's dry-fire field is the RiserLeft one mirrored**, under the same rule as its latched and shot fields
   (Gabriel 12-09 "Riser mirrored"; tagged approximate until the RiserRight comparison passes). Alternative: a
   RiserRight dry-fire solve (another ~35 min of Winder); only worth it if the latched/shot comparison fails.
5. **New fields in `FE-RISER2.json`, existing entries stay in `FE-RISER.json`** (one script writes both), so no
   (part, load_case) is registered twice. Alternative: move every riser entry to the new file (a large diff of
   unchanged entries).
6. **Order on Winder: the big dry fire first, then the clamp (minutes), then RiserRight.** Winder is shared by
   several agents; the RiserRight pair (about 30 min each, three passes at 12 GB) did not fit this session after
   the queue, so it goes to the next session rather than being killed half-way on Winder.

## Next steps
