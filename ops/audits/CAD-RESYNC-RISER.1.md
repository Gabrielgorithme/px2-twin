# Audit CAD-RESYNC-RISER #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T12:48:45+01:00, branch `run2/CAD-RESYNC-RISER`.

The task passes: I found no blocker. I checked the saved CAD, the new solves, the Effort rows and the edited tests, and made no change to the branch.

- **Geometry:** the SHA-256 of `RiserLeft`, `RiserRight`, `RiserStock` and `Tensioner` in Gabriel's CAD folder today match the branch's read. `cad_stale` reports no live file behind its CAD. The new mesh set has 212 parts, and only the Tensioner and the two riser halves have different triangles from 12-29.
- **Riser dry fire:** the loads are POST-SWING's pull alone. The picture's own vertices read 305 and 307 MPa at the two corners, against 307.6 and 308.9 MPa in the solve. RISER-CORNER-CAD's separate unit solves, added up, give 306.8 and 309.4 MPa.
- **Test guard flags:** neither is a weakened check.
  - `test_effort.py`: the riser pin goes from 0.91 to 0.67 because the corner went from R3 to R6 in his CAD.
  - `test_fe_pick.py`: only the mesh set's date changes.
- **The 0.0016 allowance on u:** it covers one solve at the nine-in-ten pushes (308.9 MPa) compared with nine in ten of 30 runs' stresses (309.4 MPa). That is 0.2 % at u 0.67.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The new riser dry-fire comparison in test_effort.py allows 0.0016 in u where its neighbours allow 0.0006. It is explained in the handoff (308.9 MPa from one solve at the nine-in-ten pushes, 309.4 MPa from nine in ten of 30 runs) and is immaterial at u 0.67."},
    {"severity": "info", "text": "riser_solve.json dry_d reads 293.8 MPa at the corner by the body, 4 % under dry_a and dry_b. That mesh is refined only at the neighbour window's corner, so the convergence claim correctly rests on a and b; the handoff does not mention it."},
    {"severity": "info", "text": "The 10 mm pin's hole reads u 0.77 (dry fire) with the pin as a smooth push. The 0.55 in contact quoted beside it is from the shape before the R6 corner; the row note and the handoff both say so."},
    {"severity": "info", "text": "The builder did not finish test_twin_honest.py and did not start test_toy_fe.py, test_fe_tex.py or test_limb_root_twin.py. I did not run them either: the merge suite is their first full run on the 12-30 mesh set."}
  ],
  "summary": "Checked: his CAD's SHA-256 today match the read, cad_stale has no live file behind, only 3 of 212 meshes differ, the dry fire uses POST-SWING's pull alone, and the 307.6 / 308.9 MPa agree with RISER-CORNER-CAD's separate unit solves and with the picture's own vertices; tensioner rows and notes match TENSIONER-EDGE-CAD's fe.json.\nBoth flagged test edits follow the approved R6 corner and the new mesh set, no check weakened; test_fe_riser, test_fe_pick, test_field_shape and test_fe_bow pass (28 tests). Verdict: pass with info notes, no commit made."
}
```
