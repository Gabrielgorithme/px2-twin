The twin's main build still shows the old sear, so the new sear's stress map has nowhere to go: stopped for Gabriel (needs_human). Nothing solved, nothing changed, no peak or u moved.

# FE-SEAR-1219 handoff (2026-12-20, session 1)

## What is missing
- SEAR-CAD's sear (the 12-19 flat stop lug, R1.5 foot and lug-zone contour, 7075-T6, Sear.SLDPRT SHA-256 `65772b22...`)
  **is applied in Gabriel's CAD** (SEAR-CAD session 21, approved "Yes, apply all", 12-19 ~20:55) and **is in the mesh set
  px2_2026-12-20** (CAD-RESYNC-1219).
- **The twin's current mesh set is not that one.** `px2_twin/web/3d/meshes/index.json` builds: p2_sized -> px2_2026-12-17,
  p2_pick -> px2_2026-12-14. CAD-RESYNC-1219 (Decision 3) registered px2_2026-12-20 but kept the builds where they were,
  because every other FE field and `tests/test_fe_pick.py` / `tests/test_fe_export.py` are tied to the 12-17 set; it named the
  re-bake on the new set as a follow-up, and no task has done it.
- Measured on the two Sear#1 meshes (200 000 surface samples each, nearest-sample distance): 12-20 sear surface off the 12-17
  sear surface median 0.037 mm, p99 1.73 mm, max 2.33 mm, **19.9 % of the surface > 0.1 mm**, all in the box
  x -201.7..-192.7, z 2.5..19.5 (stop lug, nose arm, pivot boss). The 12-17 Sear#1 is SEAR-BUSH's sear, before SEAR-CAD.
- So the acceptance branch "if that sear is not in the twin's mesh set: needs_human naming what is missing" applies.
  Missing: **a twin build (p2_sized) on px2_2026-12-20, with the FE fields re-baked on that set.**

Card picture: `docs/cards/FE-SEAR-1219_mesh.png` (old sear grey, where the new one differs red).

## Decisions
1. **Stopped as needs_human, no solve.** The acceptance names this exact case. Alternatives: (i) solve the new sear and export
   it on px2_2026-12-17: a field on a mesh it was not solved on, so it would need `allow_cad_mismatch` again, which is the flag
   this task must remove (and the spec's "Never" line forbids it); (ii) export it on px2_2026-12-20 only: p2_sized would then
   show no sear field, or the stale one, until it moves; (iii) re-point p2_sized to px2_2026-12-20 myself: that re-bakes every
   field and touches test pins, outside this task (CAD-RESYNC Decision 3). The solve itself costs about one Winder slot and can run
   as soon as the build moves. So I did not spend it before the target mesh exists.
2. **Temporary flags left as they are** (`allow_cad_mismatch`, `cad_mismatch_note`, the TEMPORARY `accuracy` tag in
   `data/fe_fields/manifest.d/FE-TRIG.json`, the sear skip in `tests/test_fe_trig.py`). Removing them without the new field
   would turn `tests/test_fe_trig.py` red. FE-TEST-1219's deselect of `test_fe_field_demo_export` is still needed until then.

## Question for Gabriel
See the card in the result block. Recommended order: a task that moves p2_sized to px2_2026-12-20 and re-bakes the FE fields on it,
then this task again (the solve on the new sear with 7075-T6 allowables 369.8 / 460 MPa, the latched 600 N mu 0.30 case
plus SEAR-CAD's lug cases).

## Next steps (for the re-run)
- Geometry: SEAR-CAD's read-back pipeline (`docs/sear_cad/flatface_fe_s19.py`, faces `sear_rb_faces_s20.json`) already
  meshes the saved sear. Lug cases are cached on Winder (keys 6e9bd118a774058f, d71f86592d356b55, c4aeac22202afe5a,
  6181aa05c48e66c9, fine b464a1eccd8ae697): re-ask, do not relaunch.
- The latched case: FE-TRIG's `docs/fe/trig/sub_sear.py` loads (N_ns 1012.4 N, T_ns -64.0 N, N_st 380.3 N, pivot held
  |y| >= 5.5) on that geometry, two densities, export on px2_2026-12-20 Sear#1, then remove the flags and the skip.
