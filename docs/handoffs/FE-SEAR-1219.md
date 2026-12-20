No u rises and the margin grows: the twin's Sear map is now Gabriel's 12-20 7075-T6 sear, converged peak 146.8 MPa (simulated) against 460 MPa, u 0.319 (was 457.2 MPa twin / 469.2 FE against 655 MPa, u 0.70 on FE-TRIG's old 4140 sear).

# FE-SEAR-1219 handoff (2026-12-20, sessions 1-4)

Session 1 stopped at needs_human (the twin build was not on the 12-20 CAD); the coordinator chose option (a): TWIN-MESH-1220
moved p2_sized to px2_2026-12-20, merged here first (`git merge main`).

## Old -> new (simulated, latched 600 N mu 0.30)
Simulated. u = vM / allowable.

| field | FE peak (MPa) | allowable (MPa) | u | where |
|---|---|---|---|---|
| old: FE-TRIG, CAD-D2 three-plate 4140 sear (key 5a4516362bb60960), N_ns 1012.4 N | 469.2 (converged +4.6 %) | 655 (4140) | 0.716 FE / 0.698 twin (457.2 MPa, held on 12-17) | upper cheek |
| **new, final (pass 6, key f059a61ad6cdfcdf), converged -0.5 % from local h 0.361 to 0.18 mm** | **146.8** | 460 (7075-T6) | **0.319** | smooth centre-layer face by the nose-arm root B(-194.18, -2.17, 13.13); twin export 322 matching points, twin peak 146.8 (+0.0 %) |
| new, sharp layer steps (singular, not design values) | 233-401, rising 7-60 % per halving | 460 | — | nose arm, roller fork, axle lug (keys in Decisions 6 / manifest reasons) |

No u rises and no margin gets shorter on the smooth field. A higher allowable-based u than 0.32 only remains possible at the
sharp layer steps, whose value depends on the R0.25 drawing-note radius (not in the CAD): the axle-lug step reached 401 MPa
(u 0.87) at h 0.05 mm and was still rising, so it must be rounded as the drawing note says.

## What was done
- **Geometry: the sear exactly as Gabriel's CAD holds it.** `docs/fe/inputs/Sear_2026-12-20.step` is a byte copy of
  CAD-RESYNC-1219's read-only STEP export of `Components/Sear.SLDPRT` (SHA-256 `65772b22...`, the file SEAR-CAD session 21
  saved after Gabriel's "Yes, apply all"; STEP SHA-256 `2bab70a7...`, both in `docs/cad/CAD-RESYNC-1219/sw_export_2026-12-20.json`).
  `docs/fe/sear_1219/geom.py` places it in frame B at the twin's export pose: CAD-RESYNC's model-frame map, then a rigid fit
  (2.7908 deg about the pivot) of the STEP's B-rep vertices onto the twin's px2_2026-12-20 Sear#1: **all 197 B-rep vertices of the
  fused body within 1 um of a twin vertex** (measured). The two halves (471.47 / 476.06 mm3, not mirror images: up to 1.4 mm
  apart at the nose arm's layer step) are fused into one body; volume 947.99 mm3 (SolidWorks 947.53, +0.05 %).
- **The twin's sear sits in the CAD's latched pose**: its nose-dowel and axle holes (circle fits of the mesh sections) are
  SEAR-CAD's rest-pose holes turned -2.79 deg about the pivot (radii from the pivot 6.4994 / 11.0053 mm vs 6.5000 / 11.0052).
- **Loads**: the latch twin's own 600 N mu 0.30 row of the CAD design (`l2cad_v-0.52_c2.8_s-10.1`, rest -0.95, new stock spring;
  `audit_out/sear_cad/rows_d2_7075.jsonl`, CAD-RESYNC-1219 latch_recheck): N_ns 1040.5 N, N_st 417.5 N, latched sear 2.657 deg,
  contact normals fn_ns (-0.0589, 0.9983), fn_st (0.9696, -0.2445) in the latched frame, turned into the export pose by
  2.657 - 2.791 deg; the friction tangent T_ns = -32.2 N balances the moment about the pivot (FE-TRIG's
  `sear_balanced_forces`, SEAR-CAD `pivot3d.latch_loads`). Nose dowel and axle as cosine bearings on the two cheek bands of their
  holes, half each side; the pivot bore held as a rigid frictionless pin; equilibrium error 0.00003 %, stabilizers 0.6 % / 0.4 %.
- **Material 7075-T6**, E 71.7 GPa, nu 0.33, allowable 460 MPa at 600 N (coordinator 12-19 note; Gabriel 12-17 all-7075).
- **Sharp layer steps.** The CAD's centre/cheek layer steps are unrounded (SEAR-CAD's machining note puts a bull-nose >= R0.25
  there, not modelled in the CAD). Every peak the convergence check landed on in passes 1-4 was such a step or a load-application
  hole edge, and each rose under refinement: nose-arm step 276.7 MPa (+7.5 %, moving 1.6 mm), roller-fork step -y 233.3 (+27.8 %),
  +y 261.5 (+23.1 %), axle-lug step 401.4 MPa (+60.4 %, h 0.104 -> 0.052 mm; SEAR-CAD's known singular step). They are registered
  as `not_converged` (reasons and keys in the manifest), the same way FE-TRIG registered its lock-pin step and fork-slot corners.
  Away from the steps the field is smooth at 130-150 MPa.
- Removed (TEMPORARY measures owned here): the Sear entry's `allow_cad_mismatch`, `cad_mismatch_note`, `accuracy`, `hold_mesh_set`,
  `hold_note`, `rotate_B`, `translate_B` (`data/fe_fields/manifest.d/FE-TRIG.json`); the `hold_mesh_set` skip in
  `tools/fe/twin.py` `export_all`; the sear-only lines in `tests/test_fe_trig.py` (the test is back to its pre-LIMB-TWIN form),
  `tests/test_fe_export.py`, `px2_twin/web/3d/test_view_mesh.py`; `tests/test_fe_pick.py` fresh count back to >= 91.
  FE-TEST-1219's deselect of `tools/fe/test_fe.py::test_fe_field_demo_export` is no longer needed (TESTS_LINE).

## Decisions
1. **Solved on the CAD STEP, both halves, not on SEAR-CAD's half model.** Alternatives: SEAR-CAD's extruded read-back outlines
   (one half, symmetry plane): its nodes never coincide with twin vertices (the field test needs >= 20 coinciding points) and
   it carries one half's outline for both, while the two halves differ by up to 1.4 mm; the twin STL (`geometry {"part": ...}`):
   the GLB holds the halves as two touching shells, not a closed solid. The STEP body sits on the twin within 1 um.
2. **Straight-sided C3D10 (`second_order_linear 1`, `high_order_optimize 0`).** The CAD has 0.2-2.5 um sliver edges at two layer
   steps (B(-198.56, y, 13.43), B(-195.72, -3.5, 19.34)); gmsh's curved-element optimiser aborted on them ("Failed to reach critical
   value ... ScaledJac"), and OCC healing either kept them or lost the solid. tools/fe offers exactly these two options for
   "complex STEP tangent fillets"; mid-edge nodes on straight edges change the fillet geometry by less than h^2/8R (0.005 mm at h 0.2, R1).
3. **Loads from the latch twin's own row for the CAD design**, not FE-TRIG's 1012.4 / 380.3 N (CAD-D2 geometry, other axle place).
   The field scales with N_ns_N in the twin, so its reference is the twin's own 600 N row; ratio check 417.5/1040.5 = 0.401, tol 15 %
   as before.
4. **Field id kept** (`L2_latched_600N_mu030_4140`) with `"material": "7075-T6 ..."` in the entry (the coordinator's 12-19 note allows
   it when the manifest says so plainly). Renaming would orphan p2_pick's variant on px2_2026-12-14 (paired by file stem, and
   `tests/test_fe_pick.py` expects one Sear field). The entry stays in `manifest.d/FE-TRIG.json`, where `tests/test_fe_trig.py`
   requires it.
5. **Two test lines changed beyond removing exemptions** (both consequences of the material and the tag removal the acceptance asks
   for, no tolerance or rule touched): `tests/test_fe_trig.py` EXPECTED_TRIG_PARTS Sear allowable 655.0 -> 460.0 (7075-T6, a lower,
   stricter limit); `tests/test_fe_pick.py` asserted that p2_sized's sear carries the TEMPORARY "earlier sear" tag, now asserts it
   carries none.
6. **Singular layer steps masked, not modelled rounded.** Alternative: fillet the steps R0.25 in the FE body (the drawing note):
   off Gabriel's CAD, and the twin would then show a geometry the CAD does not have. The step values are reported above with
   their keys; the design value at a step depends on the drawing-note radius.
7. **Lug-stop cases not re-solved or exported.** SEAR-CAD solved them on this same saved geometry (s20 read-back of the file
   byte-copied into Gabriel's folder; keys 6e9bd118a774058f, d71f86592d356b55, c4aeac22202afe5a, 6181aa05c48e66c9, fine
   b464a1eccd8ae697): governing nose-arm inside corner u 0.82 at secant stiff 600 N (375.6 MPa, converged +0.8 %), R1.5 foot
   u <= 0.74. A twin field for a stop event has no case group (`latched`, `shot_peak`, `dry_fire`) without changing the twin's rule.

## Tests (session 4)
TESTS_LINE (session 4, after merging main): `tests/test_line_endings.py tools/fe/test_fe.py tests/test_fe_trig.py` 66 passed
(test_fe.py whole, no deselect: FE-TEST-1219's deselect of `test_fe_field_demo_export` can end); `tests/test_fe_export.py tests/test_fe_pick.py`
99 passed; `px2_twin/web/3d/test_view_mesh.py` 5 passed; `px2_twin/web/3d/test_toy_fe.py` 5 passed (the cocked-step KeyError 'Sear#1' on main
is gone). The two browser files were run with PX2_TWIN_CACHE_DIR=C:/PX2work/run2_state/twin_build_cache, the coordinator's tip: two
earlier runs timed out in setup ("p2_sized did not warm" in 600 s on this worktree's cold cache, PC busy). No solve left: pass 6 is cached
(key f059a61ad6cdfcdf); never re-run latched.py.
FE-mesh overlay: session 3's `tools.fe.mesh_edges` note "no change" was wrong: `fe_mesh.json` still held FE-TRIG's old sear mesh
(f1ed4dde4b12, fe_key 5a4516362bb60960; `test_fe_mesh_counts_and_positions` failed, median 0.086 mm). Re-run in session 4: Sear#1 now
mesh 16af82bddc73 from f059a61ad6cdfcdf, 22284 edges, midpoint distance to the twin p95 0.023 / max 0.061 mm (limits 0.25 / 1.0, measured),
no other part changed.
Session 4 also merged main (55 commits; the generated `fe_mesh.json` conflict was resolved by taking main's index and putting in
the Sear#1 mesh, parts and check rows from this branch; every referenced fmesh file exists, no orphans). Sear#1 manifest entry after the
merge: fe_key f059a61ad6cdfcdf, no allow_cad_mismatch / cad_mismatch_note / accuracy tag / hold. Sear field file
`data/fe_fields/Sear/L2_latched_600N_mu030_4140.json`: mesh_set px2_2026-12-20 (glb e9db7c52...), the twin's current set, so the
cocked-step `KeyError 'Sear#1'` in `px2_twin/web/3d/test_toy_fe.py` on main (field stale on px2_2026-12-17) is fixed by this export.
Gabriel's `Components/Sear.SLDPRT` SHA-256 checked 2026-12-20 19:4x: still 65772b22c50f...
Known, not this task's: the whole-manifest `export-bc` stops on TopCylLimbRetainer#3 (not in px2_2026-12-20); per-manifest export-bc
of FE-TRIG.json is unchanged.
