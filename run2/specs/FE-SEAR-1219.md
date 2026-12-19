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
