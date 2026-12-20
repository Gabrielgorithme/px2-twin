# FE-SEAR-1219: re-solve the twin's Sear stress map on SEAR-CAD's sear, remove its TEMPORARY flags (coordinator 12-19)

## Why
The twin's Sear field `data/fe_fields/Sear/L2_latched_600N_mu030_4140.json` is FE-TRIG's solve of the old CAD-D2
3-plate sear, placed on SEAR-BUSH's reshaped and moved sear by a best rigid fit. It has 0 matching points, so
`tools/fe/test_fe.py::test_fe_field_demo_export` fails on it. That test has been red on main since LIMB-TWIN, 12-17;
see `docs/handoffs/MAINRED-1219.md`, `run2/specs/FE-TEST-1219.md`. LIMB-TWIN (12-18, coordinator (b) under Gabriel's
12-16 temporary-measures rule) kept it as a TEMPORARY measure in `data/fe_fields/manifest.d/FE-TRIG.json`:
`allow_cad_mismatch`, `cad_mismatch_note`, an `accuracy` tag "TEMPORARY until SEAR-CAD re-solves it", and a skip
for the flagged sear in `tests/test_fe_trig.py::test_fe_fields_manifest_and_exported_v11`. The note says SEAR-CAD
re-solves the field, but SEAR-CAD's spec does not include the twin field. This task does it once SEAR-CAD is done.

## Job
1. Read SEAR-CAD's handoff: which sear geometry is final and in Gabriel's CAD (only the edits he approved), and whether
   the twin's mesh set already holds it (`data/cad_exports`, `data/meshes`). If SEAR-CAD already re-solved and
   re-exported the twin field, check it and do only what is left.
2. Re-solve the sear sub-model (FE-TRIG's `docs/fe/trig/sub_sear.py`, the same load case 600 N, mu 0.30, 4140) on
   that sear through `tools/fe`. Use Winder, one solve at a time, and never relaunch a cached solve. Keep the
   two-density convergence check, and re-derive the masked corners that are still on the new part.
   Then re-export it on the twin's current mesh set.
3. Remove the TEMPORARY measures: `allow_cad_mismatch`, `cad_mismatch_note`, the TEMPORARY `accuracy` tag (DESIGN_LOCK:
   removing an "approximate" tag once a field is solved is a correction), any `absent_on_cad` masks no longer needed,
   and the sear skip in `tests/test_fe_trig.py`. Take that skip out so the test asserts what it asserted before
   LIMB-TWIN; never add a new exemption.
4. `tools/fe/test_fe.py` must pass whole, with no deselect, together with `tests/test_fe_trig.py`. This ends
   FE-TEST-1219's temporary deselect of `test_fe_field_demo_export`.

If the twin's mesh set does not hold SEAR-CAD's sear yet, or SEAR-CAD's CAD edits are not approved and applied, park
needs_human, naming what is missing. Do not open SolidWorks: this task has `needs_sw: false`.

## Never
- Never lower a limit, change a tolerance or matching-point rule, or keep a field on a mesh it was not solved or mapped on.
- Report old -> new peak (simulated, MPa) and u against the allowable. If u rises, or a margin gets shorter, say so
  plainly first.

Handoff: `docs/handoffs/FE-SEAR-1219.md`, one plain line first and `## Decisions`.

## Coordinator note (12-19, after SEAR-CAD session 21)
- **The sear is 7075-T6, not 4140** (Gabriel 12-17, all-7075, and his 12-19 ~20:55 "Yes, apply all", `run2/lock/7_order_and_later.md`),
  two home-machined halves, now with the new **flat stop lug** (r 5.3-9.75, R1.0 lug fillets, R1.5 foot, sear 2.663 g).
  Re-solve with the 7075-T6 material and allowables (369.8 MPa at 408 N, 460 MPa at 600 N, as SEAR-CAD used), not 4140;
  the field's id may keep its old name only if the manifest says plainly that the material is 7075-T6, otherwise add the
  7075 field and retire the 4140 one to `_archive/`.
- Add the lug-root cases from SEAR-CAD's handoff (session 20 section 2 and the Part C row "Stop lug 3D FE"): Gent stiff
  111 MPa and secant stiff 200 MPa block, 408 / 600 N; governing spot the cheek's nose-arm inside corner (u 0.82 at
  secant 600 N, converged +0.8 %), the R1.5 foot (u <= 0.74). Your numbers beside SEAR-CAD's, old -> new.
- Runs after CAD-RESYNC-1219, so the twin's mesh set holds the new sear.
- **Temporary deselect owned here:** this task ends FE-TEST-1219's `--deselect=tools/fe/test_fe.py::test_fe_field_demo_export`
  (step 4 above): no deselect in this task's tests.

## Coordinator note (12-20, after CAD-RESYNC-1219)
- Runs after TWIN-MESH-1220 (FE-SEAR-1219's card, option (a)): the design build p2_sized is then drawn on
  `px2_2026-12-20`, which holds SEAR-CAD's sear; `tools/fe/twin.mesh_set_info()` returns that set. Solve and export there.
  TWIN-MESH-1220 keeps the sear's TEMPORARY flag (re-placed on the 12-20 sear, note naming this task); this task removes it
  as in step 3.

## Coordinator note (12-20 ~11:45, second audit: no duplicate solves on Winder)
- **The lug-root cases are already solved and converged on the saved sear: cite them, do not re-solve.** SEAR-CAD
  session 20 read-back FE (`docs/handoffs/SEAR-CAD.md`, "2. Read-back FE" and its convergence table): Gent stiff 408 N
  `6e9bd118a774058f`, Gent stiff 600 N `d71f86592d356b55`, secant stiff 408 N `c4aeac22202afe5a`, secant stiff 600 N
  `6181aa05c48e66c9`, convergence `b464a1eccd8ae697` (nose-arm corner 375.6 MPa, +0.8 %, u 0.817). Part C (session 21)
  confirms the saved Sear is byte-identical to that copy (SHA-256 `65772b22...`). Check the Sear's SHA-256 in the CAD
  today is still `65772b22...` (`python -m px2_twin.cad_stale` lists the Sear rows current); if it is, copy those rows
  beside the twin field with their keys. Re-ask a cached key only if an export needs its field file; never relaunch.
- **Solve only what is new:** the twin's Sear field (L2 latched, 600 N, mu 0.30) in 7075-T6 on the sear of mesh set
  `px2_2026-12-20`, two densities at its governing spot. If the Sear's hash differs from `65772b22...`, say so first and
  solve the lug cases too.
