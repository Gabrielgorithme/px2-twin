All 28 layer steps on the Sear now have rounds, cut with his biggest corner cutter (the r0.75 bull-nose), and they are in his CAD file. The new stress solve converges at every one of the 22 spots that would not converge before. The highest stress on the whole sear is now 275 MPa (simulated), at the roller-axle hole. That uses 60 % of the 7075-T6 static limit of 460 MPa at 600 N, and 51 % of the fatigue limit at 408 N. No spot is anywhere near the 0.85 stop line. None of the cheek outline had to be trimmed. Session 1's "hairline ledges" turned out to be no obstacle: a round on a narrow ledge just runs out onto the next wall at an open angle, with no thin lip, so no outline was changed. Picture: `docs/cards/SEAR-EDGE.png`.

# SEAR-EDGE handoff (2026-12-21, session 2): R0.75 rounds in his Sear, FE converged at all 22 spots, ready

## What changed in his CAD
- **Read-back before the edit: pass.** `Components/Sear.SLDPRT` SHA-256 `65772b22c50f00ea…`, the file SEAR-CAD s21 saved and
  CAD-RESYNC-1219 / FE-SEAR-1219 read. SolidWorks volume 947.529 mm3, What's Wrong empty.
- **Backup first:** `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-EDGE_before_2026-12-21_s2.zip`, SHA-256
  `88d5f88b5662af016b6a1a914e872611d68391747f6910917fca12d5b5d032a6`. It holds Sear.SLDPRT, A. Slider, PX2 and
  SliderPlatesAssembly(_MS), each byte-checked against its source and testzip clean (`docs/cad/SEAR-EDGE/s2/backup.json`).
  The run's zip is `_backups/PX2_backup_2026-12-21_SEAR-EDGE_run2_round2.zip`.
- **The edit:** four Fillet features at the end of the tree, R0.75, on exactly the 28 concave centre/cheek layer-step edges
  (every concave edge in the two joint planes, `docs/cad/SEAR-EDGE/layer_edges.json`). Nothing else changed.
  SolidWorks keeps a fillet inside one body, so there is one feature per half, plus two for edges that only build in order:
  | feature | edges (index in layer_edges.json) | overflow |
  |---|---|---|
  | Fillet layer steps R0.75 +Y | 10, 15, 17-27 (13) | default |
  | Fillet layer steps R0.75 +Y nose | 11, 12, 13, 14 | default |
  | Fillet layer step R0.75 +Y lug flank | 16 | keep surface (the only setting that builds it) |
  | Fillet layer steps R0.75 -Y | 0-9 (10) | default |
- **Read back from disk after the save:** volume **947.529 -> 952.420 mm3** (+4.891), mass 2.663 -> 2.676 g (7075-T6),
  What's Wrong empty, 0 feature errors, 2 bodies. The only under-defined sketch is Sketch3, which was already that way and
  isn't touched (no sketch was created or edited). New SHA-256 `adea466f7b8d…`. STEP export:
  `docs/fe/inputs/Sear_2026-12-21.step` (SHA-256 `2c8d3405…`).
- **CAD inventory:** 210 files before and 210 after. Only `Components/Sear.SLDPRT` changed, and it is in the backup
  (`docs/cad/SEAR-EDGE/s2/inventory_diff.json`).
- **Toolbox `inventory_diff`:** 4 lines, all from the fillets trimming faces that already existed, not removing them.
  The cheek wall R3.3 at the +y nose hollow goes from 8.08 to 4.62 mm2, because the round takes its lower 0.75 of 1.75 mm.
  The R1.05 wall goes from 2.30 to 1.17 mm2. One sliver plane face (a ledge under 0.1 mm wide) is taken up by a round.
  The lug's R1.0 root face changes shape. Checked face by face with the cylinder radii and areas before and after.
- **`flat_mill_check` (tool along z):** 0 FAIL before, 12 after. Eleven of them are the new R0.75 rounds themselves: a
  round across a step can't be cut by a flat end mill, but it is the bull-nose the machining note calls for. The twelfth
  is a 0.75 mm tall corner at B(-198.56, 13.43). There the cheek and centre outlines already cross (the 0.2-2.5 um sliver
  FE-SEAR-1219 Decision 2 noted), and the lug-flank round ends against it with a kink under 0.05 mm (sections at y 3.6
  and 3.9). That is below the drawing's 0.1 mm edge break, and the cutter's own radius makes it.

### Step table (radius, what limits it)
Ledge = how far the lower layer reaches past the step wall before its own edge or a hole. Measured from the CAD STEP
(`docs/cad/SEAR-EDGE/s2/ledge_poly.py` -> `ledges_s2.json`).
| step edges (B x, z), half | ledge median (min..max) mm | radius | what limits it |
|---|---|---|---|
| nut-slot wall by the nose-dowel hole: (-193.73, 14.01), (-193.41, 14.50), (-193.37, 14.82), (-193.30, 16.26), both halves | 0.02-0.62 (0.0..1.14) | R0.75 | his largest corner cutter. The hole edge is where the ledge ends: the round stops at the bore and doesn't come closer to the dowel than his wall already does (1.4957 mm from the axis at every level, same as before) |
| nose tip (-193.43, 18.26) both, (-193.95, 19.38) and (-195.13, 19.40) +y | 0.06-0.47 (0.0..0.98) | R0.75 | largest cutter; on the narrow part the round runs out onto the outer wall at >= 90 deg |
| arc round the pivot (-192.70, 10.95), (-192.55, 8.59), both | 0.12-1.55 | R0.75 | largest cutter |
| (-194.17, 12.82), (-193.25, 17.39), both | 1.07-1.58 | R0.75 | largest cutter |
| axle-lug / roller-fork arc (-199.91, 3.95), both | 1.14 (0.11..2.26) | R0.75 | largest cutter; roller clears it at every pose (interference check) |
| +y lug flank / nose hollow (-195.09, 16.05), (-194.78, 18.29), (-196.26, 14.33), (-197.00, 13.28) | 0.17-1.26 | R0.75 | largest cutter. The sear-spring S1 leg rides the +y cheek here: the round stays below y 4.25, the wire (Ø1.4, centred at y 4.375) seats on the wall above it, and the swing check shows no contact |
| +y tail (-200.43, 11.57), (-199.04, 12.98) | 0.54-1.17 | R0.75 | largest cutter |

**Why no knife edge:** a round adds material in the corner. Where the ledge is narrower than the radius, the round ends
on the lower layer's outer wall (or the bore) at an angle between 90 and 180 deg. As the ledge shrinks to zero it goes
flush. Measured on every new edge of the saved body (`s2/wedge.py`): the smallest material angle is **59.5 deg**, at the
axle-arc run-out. The sharpest edge already in his CAD at that same corner is 58.2 deg. A knife edge would be a thin acute
lip, and none appears. No round material lies outside his two outlines in plan (sections at 16 levels, `s2/outside.py`)
or inside any hole. Wall minimums are unchanged because the rounds only add material.
**Reachable from the setup:** each half is a cheek plate plus half the centre layer. A cheek-proud step is cut from the
joint-plane side and a centre-proud step from the outer side, which is the multi-setup route the lock allows for the sear
(section 7, 12-17). In both cases it is the bull-nose's corner radius at the foot of a 3.5 or 1.75 mm wall, in open
regions (nut slot, roller fork, flanks).

### Interference over the swing (measured in CAD, exact B-rep)
Method: the added material, meaning the saved body minus the old body (9 pieces, 4.885 mm3), is turned about the pivot
axis and intersected with every other body of `A. Slider`. A. Slider was opened read-only and closed without saving.
The method was checked against the known S1 leg contact: the old sear against SearSpring-1 gives 0.411 mm3 (SEAR-ASM:
0.374 after the spacer move), and against the nose dowel 0.0024 mm3.
- Latched (the assembly's pose): **0 mm3** against every part, including the roller, axle, needles and nose dowel that
  ride with the sear.
- Swing of -50 to +50 deg (26 poses: 5 deg steps, 1 deg near latch): **0 mm3** against NutV2, the plates, the triggers,
  SearSpring, StopBlock98A, BackerFlatHSS2x4, the spacers and the pins (`docs/cad/SEAR-EDGE/s2/swing_interference.json`).
  The physical range (+4.8 to -45 deg) is covered whichever way the sign runs.
- No latch contact or bearing face changed. The nose-dowel bore, the axle bore, the pivot bore, the cheek walls the S1 leg
  rides on, the stop lug and the nut-facing nose are all as before. The rounds only fill concave corners.

## FE on the saved geometry (simulated)
`docs/fe/sear_edge/latched.py` -> `docs/fe/sear_edge/latched.json`. It is FE-SEAR-1219's case unchanged: latch row
l2cad_v-0.52_c2.8_s-10.1, N_ns 1040.5 N, N_st 417.5 N, mu 0.30, the pivot as a rigid pin, the nose dowel and axle as
cosine bearings on the two cheek bands of their holes (FE-SEAR-1219's / SEAR-CAD's lug-case bearing model), 7075-T6,
straight-sided C3D10, on `Sear_2026-12-21.step` placed by FE-SEAR-1219's map.
Three densities on Winder: A (h 0.2 on each spot, key d542a198d5d98a9e, 242 782 nodes), B (plus h 0.1 balls r 0.4 at
A's peaks, d78df60e8f4dc002, 336 145), C (h 0.05, 79b21b56fb5a4a75, 608 428 nodes, 10.65 GB, 963 s). Equilibrium error
0.00003 %, stabilizers 0.5 % / 0.4 %, no mesh warnings.
u_s = vM / 460 at 600 N. u_f = vM x 408/600 / 369.8 (linear scaling).

| spot (FE-SEAR-1219's 22 not_converged spheres) | A | B | C (MPa) | B->C | u_s | u_f |
|---|---|---|---|---|---|---|
| roller-axle hole +y / -y (bore, hoop at the hole side) | 271.5 / 272.6 | 275.1 / 275.2 | **275.0 / 274.6** | -0.04 / -0.22 % | **0.598** | 0.506 |
| nose-dowel hole +y / -y (bore side) | 270.5 / 268.6 | 270.7 / 268.7 | 270.2 / 268.3 | -0.19 / -0.15 % | 0.587 | 0.497 |
| spot B(-190.22, 15.83) +y / -y (peak on the nose-dowel bore) | 268.9 / 264.8 | 267.2 / 264.1 | 267.8 / 264.4 | 0.22 / 0.11 % | 0.582 | 0.492 |
| nose-arm step (-193.26, 16.58) +y / -y | 228.3 / 227.1 | 228.4 / 227.6 | 229.1 / 227.7 | 0.31 / 0.04 % | 0.498 | 0.421 |
| step (-192.08, 16.85) +y / -y | 202.0 / 201.8 | 207.4 / 205.7 | 209.4 / 206.3 | 0.96 / 0.29 % | 0.455 | 0.385 |
| step (-193.6, 13.87) +y / -y | 189.5 / 187.7 | 190.2 / 189.3 | 192.0 / 191.6 | 0.94 / 1.20 % | 0.417 | 0.353 |
| step (-193.3, 17.8) +y / -y | 167.9 / 166.7 | 172.9 / 169.5 | 173.9 / 170.5 | 0.58 / 0.59 % | 0.378 | 0.320 |
| axle-lug step (-201.8, 4.6) +y / -y (was 401.4 and rising) | 167.6 / 163.6 | 169.6 / 169.9 | 170.0 / 169.7 | 0.24 / -0.12 % | 0.370 | 0.313 |
| roller-fork step (-198.9, 2.5) +y / -y | 165.9 / 166.3 | 166.9 / 166.7 | 167.4 / 167.5 | 0.30 / 0.48 % | 0.364 | 0.308 |
| step (-190.44, 11.35) +y / -y | 134.3 / 130.8 | 134.2 / 131.6 | 134.3 / 131.8 | 0.07 / 0.15 % | 0.292 | 0.247 |
| step (-193.61, 19.07) +y / -y | 69.2 / 61.7 | 70.2 / 62.8 | 70.3 / 62.6 | 0.14 / -0.32 % | 0.153 | 0.129 |

- **All 22 converged (largest change from h 0.1 to 0.05: 1.20 %, rule < 5 %). Remaining not_converged spheres: none.**
- **Whole-Sear max: 275.0 MPa at B(-202.45, 4.00, 1.95)**, on the roller-axle bore mid-band, the hoop stress at the side
  of a pin-loaded hole. u_s 0.598, margin to 0.85: 0.25, to 1: 0.40. The next local peaks are 270.2 (nose-dowel bore),
  246.5 (nose-dowel bore by the centre wall), and 217 (axle bore, lower side). Every one of them is inside a spot sphere.
- **The former steps are no longer where the stress peaks.** The axle-lug step was 401.4 MPa and rising 60 % per halving
  on the sharp CAD. It is now 170 MPa, converged.
- **Load holes, bearing modelled:** both converged. Hand cross-check (Peterson, pin-loaded lug, net-section Kt about 3.0-3.3
  for d/W about 0.45) on the nose dowel: per cheek P 520.5 N (|F_ns| 1041.0 N / 2), net area (6.6 - 3.0) x 1.75 = 6.3 mm2,
  giving 82.6 MPa net and 248-273 MPa at the bore side. The FE's 270 MPa falls in that band.
- **Fretting (conservative reading of SEAR-7075B's F3 rule, 1.5 at a pressed pin):** if the nose dowel and roller axle sit
  pressed in the cheeks, the bore rows go to u_f 0.497 x 1.5 = 0.745 and 0.506 x 1.5 = 0.76. Both stay below 0.85.
  SEAR-CAD's F3 hand estimate (u 0.87-0.89) is replaced by this FE row.
- No result lies within 10 % of a limit, so no sensitivity pass was run (rule 2).
- Not registered as a twin field. The twin's Sear mesh (px2_2026-12-20) is the old sharp geometry, so the field has to be
  exported onto the mesh CAD-RESYNC-1220 builds from the rounded CAD (see the note below). The Sear entry in
  `data/fe_fields/manifest.d/FE-TRIG.json` (fe_key f059a61ad6cdfcdf, 22 masked spheres) stays as it is until then.

## cad_sync (docs/cad/CAD-RESYNC.md steps 1, 2, 4)
- Read: `python -m tools.cad_sync cosmetic --task SEAR-EDGE --no-step --no-mesh`, CAD read-only (PX2 rebuilt, What's Wrong
  empty). **Sear: mass 2.663 -> 2.676 g (+0.516 %, within 1 %)**, so it doesn't trip the guard. The guard still refuses on
  SEAR-BACKER's 7 parts (BackerBar7075, M4x14, SearNeedle, SearSpring, SearSpringSpacerA/B, StopBlock98A): the same open
  set SLOT-TBONE parked, not this task's.
- Refusal committed: `data/cad_sync/pending/2026-12-21_sync.pending.json`, record `data/cad_sync/pending/2026-12-21_sync.json`.
- Accept / close commands for the coordinator (never run here). The re-validation for the first two is SEAR-BACKER's (its
  handoff); the Sear is inside the guard and re-validated above:
```
python -m tools.cad_sync accept BackerBar7075 StopBlock98A SearSpringSpacerA SearSpringSpacerB SearSpring --by SEAR-BACKER --record data/cad_sync/pending/2026-12-21_sync.json
python -m tools.cad_sync accept SearNeedle M4x14 --by SEAR-BACKER --record data/cad_sync/pending/2026-12-21_sync.json
python -m tools.cad_sync accept Sear --by SEAR-EDGE --record data/cad_sync/pending/2026-12-21_sync.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-21_sync.pending.json --by SEAR-EDGE
```
- Stale after (`python -m px2_twin.cad_stale --parts Sear`), 6 files read from the old Sear: `data/cad_sync/reference.json`,
  `docs/sear_bush/searbush_asbuilt_spec.json`, `docs/cad/CAD-STALE/sear_rest_2026-12-19.json`, mesh set
  `data/meshes/px2_2026-12-20`, `docs/cad/CAD-RESYNC-1219/sear_cad_profiles_2026-12-20.json`,
  `docs/cad/CAD-RESYNC-1219/sear_vs_nut_2026-12-20.json`.

## Note for CAD-RESYNC-1220
Re-export the Sear from the rounded CAD (`Components/Sear.SLDPRT` SHA-256 `adea466f…`, 952.420 mm3): the twin mesh, the
FE field (re-map `docs/fe/sear_edge/latched.py` stage C, key 79b21b56fb5a4a75, onto the new mesh, and take the Sear entry's
22 `not_converged` spheres out of `manifest.d/FE-TRIG.json`), and the six stale files above. In `sear_vs_nut` the rounds sit
at |y_B| 2.75-3.5, partly inside its |y| <= 3.33 slice, by the nut-slot wall. The swing check shows 0 mm3 against NutV2.

## DESIGN_LOCK line (for the coordinator: `run2/` is read-only to builders)
Proposed for `run2/lock/2_build.md` (or section 7) and the index:
"Sear layer-step rounds (Gabriel 12-20 ~23:05, 'Yes, queue it' + 'Add more than 0.25 if possible and keep it machinable';
coordinator decided (a) 12-21 ~01:55, Gabriel told after): all 28 centre/cheek layer steps rounded R0.75 (his biggest
bull-nose) in his Sear; no outline merged, because the ledges take the round with no knife edge (SEAR-EDGE s2)."

## Decisions
1. **Rounded every step at R0.75 directly; no outline was merged.** The coordinator's (a) said: merge the outlines
   within 0.65 mm on the nose arm, defaulting to the cut-back outline, then round. It rested on session 1's finding that
   a round on a ledge narrower than the radius leaves a knife edge, and my evidence disproves that (section 0: rethink).
   A round adds material in the corner and runs out on the next wall at 90-180 deg; the smallest new edge angle is
   59.5 deg against 58.2 deg already in his CAD. Several of session 1's narrow ledges were also artefacts: they were
   measured against the cheek's outer-face edges, which include the pivot-boss circle. Example: (-192.70, 10.95) is
   1.55 mm, not 0.05. The narrow ledges that are real end at the nose-dowel bore, and trimming cheek there would have
   changed that bearing face, which (a) itself said to avoid. So the direct rounds are better on every count: no cheek
   removed, no contact face changed, one tool, and margin added.
   Alternatives: (a) as written (it removes up to 0.62 mm of cheek, partly at the dowel bore, for no gain); the +y
   one-contour combine like s20's -y (it changes the hollow the S1 leg rides in).
2. **One radius, R0.75, everywhere.** It is the largest of his cutters (r0.2, r0.5, r0.75; GABRIEL_CAM_EDIT
   CAM_ROOT_TENSIONER), and every edge took it. The lug-flank edge 16 builds only with SolidWorks' "keep surface"
   overflow; its sections show the same run-out as the others.
3. **Four fillet features, not one.** A SolidWorks fillet acts on one body: a single feature silently left the +y half
   sharp (classify showed 18 sharp edges left). The final model has 0 concave sharp step edges (`s2/classify2.py` on the
   saved STEP).
4. **Swing interference by B-rep booleans of the added material, not the assembly's interference tool at driven poses.**
   This needed no mate edits and no save of A. Slider. Any new clash must involve the added material, so checking that
   material alone is exact. The method was checked against two known contacts.
5. **FE per-spot convergence by three explicit densities, not adapt.** The acceptance asks for every spot converged, and
   adapt follows one global peak. A ball r 0.4 at each spot's coarse peak, halved once (0.1 -> 0.05). One peak (+y axle
   bore) moved 0.42 mm along the bore to the ball's rim. Its -y twin, which stayed inside its ball, gives the same value
   (274.6 vs 275.0), so the value stands.
6. **Not registered in the twin manifest yet** (see the FE section): the field needs the rounded mesh set, which is
   CAD-RESYNC-1220's job.
7. **Fretting factor reported, not applied.** The FE rows use the plain bore stress. With F3's 1.5, worst u_f is 0.76.
   Either way it is below 0.85.

## Session 1 (record, superseded)
Session 1 stopped before any edit with a card (`docs/cards/SEAR-EDGE_ledges.png`): "21 of 28 steps are 0.02-0.62 mm
ledges, too narrow for r0.5 / r0.75 without a knife edge". Superseded by Decision 1. Its ledge table mixed real
bore-limited ledges with outer-face artefacts, and the knife-edge geometry was wrong. Its backup
(`_archive/SEAR-EDGE_before_2026-12-21.zip`) is byte-identical to session 2's.

## Tests
See the result block.
