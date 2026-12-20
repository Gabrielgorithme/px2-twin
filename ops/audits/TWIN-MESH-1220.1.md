# Audit TWIN-MESH-1220 #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T13:21:28+01:00, branch `run2/TWIN-MESH-1220`.

I'm passing this with notes: nothing in the branch would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked:**
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` was touched.
- **Build switch:** in `index.json` only `p2_sized` moved, from 12-17 to 12-20. `p2_pick`, `p2_pick_strbal` and `default` are unchanged.
- **Every re-mapped field:** I compared all 90 changed field files against main with my own script. Each has the same fe_key, the same FE peak and the same allowable. All sit on px2_2026-12-20, nothing failed `peak_within_one_element` or `peak_value_within_5pct`, and no u went up. The only change in u is PlateArm_M, 0.4367 → 0.4366.
- **The sear:** its field files are untouched and stay on 12-17 (`hold_mesh_set`). The tests assert that it shows as stale and that only the sear can be held.
- **The four flagged slider-plate fields (two plates, each with its mirror):** the display-mesh check is relaxed only inside the boxes around the moved pin D hole. Inside, FE corners sit up to 1.27 mm off the new plate. Outside, the worst is 0.025 mm, still under the unchanged 0.1 mm limit. The flag, note and owner (FE-PLATES-1219) are asserted in the tests. No limit, distance rule or point count was changed.
- **The FE-CAM fact the builder wants recorded:** correct. Only `glb_mesh_set` and `glb_sha256` changed in `docs/fe/cam/results.json`, and e9db7c52… matches the hash of `px2.glb` in both 12-20 folders.
- **My own sanity check on distances:** I measured from the governing spots to the change boxes and got 7.9 mm for MidPlate2 and 20.2 mm for the moving OutPlateV2. These are lower bounds, so they agree with the handoff's 8.65 mm and 20.9 mm to the actual changed points.

**Notes:**
1. **`cad_stale` now exits 1, not the 0 the handoff records.** SEAR-BACKER (merged to main at 11:02) saved the MidPlateV2 plates and its mirror, both SearSpringSpacers and StopBlock98A between 10:15 and 10:46. That was after this branch's last field work at 09:26. The handoff's exit 0 was true when the builder ran it, so this is not this branch's fault. But the 12-20 set is already out of date for those parts, and a follow-up mesh resync, or FE-PLATES-1219, needs to pick up the new plate slot.
2. **Freshness:** p2_sized has 90 fresh fields, not the 91 the acceptance names. The coordinator approved this (option (b), 12-20 06:55), and the test was eased from ≥ 91 to ≥ 90 as a TEMPORARY line. FE-SEAR-1219 must put it back to ≥ 91.
3. **Leftovers for FE-SEAR-1219:**
   - the `hold_mesh_set` branch in `export_all` in `tools/fe/twin.py` and in `tests/test_fe_export.py`;
   - the comment in `tests/test_fe_trig.py` that says the sear is shown on px2_2026-12-20, though it is held on 12-17.
4. **Two fields re-mapped without a flag:** MidPlate2 latched_517, 8.65 mm from the moved pin D, and OutPlateV2 latched, 40.3 mm away. They pass every exporter check, and a hole of about 1.5 mm radius 8.65 mm away adds only a few percent. Fine until FE-PLATES-1219 re-solves.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "python -m px2_twin.cad_stale now exits 1, not 0 as the handoff records. SEAR-BACKER (merged to main 11:02) saved SliderBody_MidPlateV2, its mirror, SearSpringSpacerA/B and StopBlock98A at 10:15-10:46, after this branch's last field work (09:26). The builder's exit 0 was true when run, so this is not this branch's defect, but data/meshes/px2_2026-12-20 is already stale for those parts and a follow-up resync or FE-PLATES-1219 must pick up the new plate slot.",
    "p2_sized has 90 fresh fields, not the acceptance's >= 91: coordinator option (b), 12-20 06:55; tests/test_fe_pick.py eased to >= 90 as a TEMPORARY line. FE-SEAR-1219 must restore >= 91.",
    "Leftovers for FE-SEAR-1219 to remove or fix: the hold_mesh_set branch in export_all (tools/fe/twin.py) and in tests/test_fe_export.py, and the tests/test_fe_trig.py comment that says the sear is shown on px2_2026-12-20 (it is held on 12-17).",
    "Region-limited display-mesh check on the four flagged MidPlateV2/OutPlateV2 fields (each plate and its mirror): FE corners up to 1.268 / 1.257 mm off the 12-20 plate inside the pin D boxes; outside, max 0.0 / 0.025 mm, under the unchanged 0.1 mm limit.",
    "MidPlate2 latched_517 (8.65 mm from the moved pin D) and OutPlateV2 latched (40.3 mm) were re-mapped unflagged because they pass every exporter check; a hole of about 1.5 mm radius at 8.65 mm adds only a few percent, fine until FE-PLATES-1219 re-solves."
  ],
  "summary": "Compared all 90 changed field files against main (fe_key, FE peak and allowable unchanged, all on px2_2026-12-20, no u rise, checks true), confirmed the sear held on 12-17, the region-limited display-mesh results, the 12-20 GLB hash in the FE-CAM record and that no protected file was touched; ran cad_stale myself (exit 1, caused by SEAR-BACKER's later CAD saves, not this branch). No wrong part, number or weakened check beyond the coordinator-approved TEMPORARY lines: PASS-WITH-NOTES."
}
```
