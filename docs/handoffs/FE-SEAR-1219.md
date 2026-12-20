Not finished (handed over): the new sear's stress map is set up and solved four times on Gabriel's 12-20 CAD, but the final masked pass could not get a Winder slot before the session ended. Interim numbers: no u rises, the margin grows (old twin u 0.70 on the old steel sear -> about 0.32 smooth on the 7075 sear, simulated, not yet converged at the final peak).

# FE-SEAR-1219 handoff (2026-12-20, session 2)

Session 1 stopped at needs_human (the twin build was not on the 12-20 CAD); the coordinator chose option (a): TWIN-MESH-1220
moved p2_sized to px2_2026-12-20, merged here first (`git merge main`).

## Old -> new (simulated, latched 600 N mu 0.30)
Interim (simulated; the final converged pass is step 1 of Next steps). u = vM / allowable.

| field | FE peak (MPa) | allowable (MPa) | u | where |
|---|---|---|---|---|
| old: FE-TRIG, CAD-D2 three-plate 4140 sear (key 5a4516362bb60960), N_ns 1012.4 N | 469.2 (converged +4.6 %) | 655 (4140) | 0.716 FE / 0.698 twin (457.2 MPa, held on 12-17) | upper cheek |
| new pass 5 (key 398b2fe71be6925e), 7075-T6 two-half sear, N_ns 1040.5 N, outside the sharp steps and hole edges | 148.9 (not checked: tools/fe's fake-convergence guard, the spot was not refined) | 460 (7075-T6) | 0.324 | axle-hole edge, outer face B(-203.36, 5.25, 2.13): a load-application edge 0.2 mm outside its mask, widened to 1.9 mm after this pass |
| new, next smooth spot (pass 5) | 148.6 | 460 | 0.323 | centre-layer face by the nose-arm root B(-194.16, -1.66, 13.25) |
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

## Next steps
State: everything above is committed; the latched case with its final mask list is **not solved yet**. Passes 1-5 are in the
FE cache (keys 9c81bc2993f52d34, e0f013d70e3d5fc8, 76078da19bdab8ef, bd002f0adcf8ade5, 398b2fe71be6925e; pass 5 is what
`docs/fe/sear_1219/latched.json` holds now). After pass 5 the axle-hole balls went 1.6 -> 1.9 mm (its peak was that hole's
outer-face edge); that pass 6 sat in the Winder queue behind other tasks' long solves (hssfat_slot..., 217k nodes) at the
session's end, and its request was withdrawn at hand-over so nothing runs without a client (a solve whose client is gone leaves
no result.json). The manifest, the field files and fe_mesh.json are NOT updated yet: until steps 1-3 run, `tests/test_fe_trig.py`,
`tests/test_fe_pick.py` and `tests/test_fe_export.py` fail on this branch (the old field and entry are still in place while the
TEMPORARY exemptions are already removed).
1. `python -u docs/fe/sear_1219/latched.py` (Winder; one request, 3 solves with the convergence pass, about 5 min of CalculiX).
   Expected peak: the smooth centre-layer face at B(-194.16, -1.66, 13.25), 148.6 MPa at h 0.72 in pass 5 (u 0.32). If tools/fe
   reports "fake convergence guard" again, add a refine ball at that spot (h 0.2, r 1.0) so the halving pass refines it. If the
   convergence check lands on another sharp layer step (a spot on y = +-3.5 that rises > 5 % when refined), add it to `STEPS`
   (radius reaching a twin vertex: check with the snippet in this handoff's history, nearest-vertex distance < radius) and rerun.
2. `python docs/fe/sear_1219/register.py` (rewrites the Sear entry of `manifest.d/FE-TRIG.json`: new fe_key, 7075-T6, 460 MPa,
   loads, scaling ref 1040.5 N / ratio 0.401, not_converged; drops every TEMPORARY key and rotate_B / translate_B).
3. `python -m tools.fe export-all --manifest data/fe_fields/manifest.d/FE-TRIG.json` (only the sear re-maps), then
   `python -m tools.fe export-bc`, `python -m tools.fe.mesh_edges`.
   Dry export of pass 4 with the final masks (`docs/fe/sear_1219/check_export.py bd002f0adcf8ade5 0`): 332 coinciding points, max 0.01 %
   difference; the smooth peak lies 1.28 mm from the nearest twin vertex, so the check needs the converged pass's finer h at the
   peak (then the exporter samples the peak on the twin surface; at h 0.72 it read the vertex, -17.5 %). Display mesh is not
   possible (area -12.2 %: the GLB keeps both halves' split faces).
4. Tests: `tests/test_line_endings.py tools/fe/test_fe.py tests/test_fe_trig.py`, plus `tests/test_fe_export.py`,
   `tests/test_fe_pick.py`, `px2_twin/web/3d/test_view_mesh.py` (edited here).
5. Replace the interim plain line, table and TESTS_LINE at the top of this file with the converged numbers.
