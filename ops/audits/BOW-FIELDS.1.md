# Audit BOW-FIELDS #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T23:57:33+01:00, branch `run2/BOW-FIELDS`.

No processes of mine are left running, and the worktree is clean. The branch passes. The red cam test described below is already red on `main`, and this branch didn't cause it.

- **Pictures:** the field table has 91 rows and none is marked "older shape". The field tests pass: `test_field_shape`, `test_fe_cock`, `test_fe_cam`, `test_fe_trig`, `test_fe_pick` and `test_view_mesh`.
- **Lever pivot:** I read the stored solves myself. The old 402 MPa node sat about 75° away from the loaded side, on a coarse part of the mesh. Within 0.7 mm of that spot, both finer meshes read 68 to 69 MPa. The loaded side reads 301 / 316 MPa, so u 0.69 holds.
- **Removed asserts:** the two in `test_fe_cock.py` belonged to a temporary exemption for mismatched shapes. All five entries now face the stricter check. The `test_fe_pick.py` assert flipped because the sear's "older shape" mark is gone.
- **Geometry:** the solves use the 12-29 CAD exports. The mirrored right-side parts match the CAD volume within 0.08 % and the twin's surface within 0.001 mm.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "px2_twin/twin/test_build.py::test_bolt190_cad_cam_fatigue_factor is red on this branch. The test and the files it reads are the same on main, so it comes from CAD-RESYNC-BOW, not from this task. It ties the cam's fatigue check to the CAD by hash: the current LeftCam is abcaf9cf (with Gabriel's dot), the test still expects 89c32f10 from the 12-24 snapshot and reads the cf1 solves. The file is on the slow list, so quick merge suites skip it. Move the test to docs/fe/bow_fields/fe.json and the 12-29 export record. It takes the shot at two densities and only dot_shot_mid exists, so solve dot_shot_fine first. No strength problem expected: 172.2 MPa scaled to 1520 N gives u about 0.547 on 338 (pin 0.546 +/- 0.001, so the pin may need the coordinator's update)."},
    {"severity": "info", "text": "The handoff does not say that the cam's post lug is also over yield in a dry fire. With the new factor 0.18317 MPa/N it reads about 568 MPa elastic at rule 28's 3100 N string, u 1.23 (about 1.19 before). Same cam, same family as the accepted small permanent mark, and the change is 3.3 %. The new value comes from one density (118.3 MPa; 114.4 / 112.5 on the cam before the dot)."},
    {"severity": "info", "text": "The cable boss hole wall in a dry fire reads 452 / 458 MPa on the two densities, u 0.99 on 460. That is closer to yield than the mesh scatter, so 'under yield' should not be leaned on."},
    {"severity": "info", "text": "Pivot: the finer meshes are refined only on the loaded side of the bore mouth; at the old 402 MPa node the elements are still 0.28 to 0.36 mm. The conclusion holds: that spot reads 68 to 69 MPa on both finer meshes. The u 0.69 is for the rear stop only; the lever snap-back upper bound at the same edge (1122 MPa elastic, BOW-EDITS-CAD) is a separate known result and was not re-judged here."},
    {"severity": "info", "text": "Test guard flags checked. The two asserts removed from test_fe_cock.py were inside the temporary shape-mismatch exemption, and all five entries now face the stricter normal check. The test_fe_pick.py assert flipped from 'older shape' to no accuracy mark because the sear was solved again. No threshold was lowered."},
    {"severity": "info", "text": "My runs of px2_twin/twin/test_build.py timed out on the busy PC after a first run with 1 failure in 16. I found the red test by calling two of its functions directly, so I did not confirm that it was the failure in that first run. My batch also stopped before test_twin_honest, test_cad_stale, test_fe_bow and test_twin_consistency; the merge suite has to cover those. test_effort and test_rows_hand pass with the changed cam rows."}
  ],
  "summary": "Checked the diff, the geometry sources, results.json / fe.json / pivot.json against the handoff and facts, and re-read the four stored pivot solves: 402 MPa was a coarse-mesh artefact (68 to 69 MPa there on both finer meshes), loaded side 301 / 316 MPa, u 0.69. 91 pictures, none marked older shape, field tests green, no check weakened.\nPASS-WITH-NOTES: one follow-up, a cam fatigue test already red on main that needs these new solves and one more density."
}
```
