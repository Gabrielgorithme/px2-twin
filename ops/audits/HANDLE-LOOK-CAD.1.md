# Audit HANDLE-LOOK-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T05:14:53+01:00, branch `run2/HANDLE-LOOK-CAD`.

The work passes. His saved files match the recorded hashes and rebuild with no errors. Nothing moved except the two outer screws, and no result goes over u 0.85.

- **Files:** all 8 saved files match the change record by SHA-256, `NutV2` still has its frozen hash, and the backup zip tests good.
- **CAD, opened read-only:** the five parts, A. Handles (Down and Folded) and PX2 (Preload and Load) show 0 errors. The volumes match the handoff.
- **Positions:** I compared every part with the places read before the task. Both cams read 0.0 in both configurations, and only the M6x20 to M6x18 swap differs.
- **Outer screws:** they sit 0.85 deeper, and 18 − 9.15 gives 8.85 mm of reach in 11 mm of thread.
- **Bow piece sketches:** `sketch_quality` says editable and agent standard, and `patch_audit` has no "yes" row.
- **Halves' stress:** I re-read the stored fields. The 360 MPa on the usual mesh is a spike of 7 nodes, dropping to 312 MPa at 0.3 mm. The finer mesh reads 307 MPa and the half before the bevels 310 MPa.
- **42 % equilibrium warning:** it is an old bookkeeping effect, already explained in HANDLE-MILL-PLAN.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "PX2, configuration Preload: the cams are still held by the old angle mates (AnglePreloadCam, AnglePreloadRightCam). In the builder's own push test the right cam came back 0.06 mm / 0.28 deg off after a 175 deg push. Give Preload the same plane and parallel mate as Load, or add a check of both cams' places in both configurations to sw2025's save helper: this task's first save flipped a cam in Load without a SolidWorks error."},
    {"severity": "info", "text": "Grip half, knock with the handle down: the recorded fact gives only u 0.67. The usual mesh of the same saved half reads 360 MPa, u 0.78, so the two meshes differ by 17 % and are not converged at the peak node. I re-read the stored fields: the excess is 7 nodes above 320 MPa, 312 MPa at 0.3 mm away, against 305 on the finer mesh and 308 on the half before its bevels. Both readings are under 0.85, and the handoff tells both."},
    {"severity": "info", "text": "The 312 MPa at 0.3 mm and the 0.32 mm element size of the usual mesh are not in saved_fe.json, which the handoff names as source; they are right in the FE cache (ce6347fd855479a1). Elements at the finer mesh's peak are about 0.21 to 0.28 mm, not 0.2."},
    {"severity": "info", "text": "saved_fe.json carries a 42 % equilibrium warning on tongue_down, and the tongue_with_bevels row leaves out its own (41 %). The handoff does not mention it. It is the known double count of nodes shared by two holds, explained in docs/handoffs/HANDLE-MILL-PLAN.md."},
    {"severity": "info", "text": "The 0.02 mm target is met outside the listed places only (bevel run-outs, slot's mouth, middle rim, up to 0.94 mm). These are cosmetic bevel ends on non-carrying edges, and the change log lists them. The bow piece is compared with the shape redrawn after the coordinator's changes, not with the old STEP."},
    {"severity": "info", "text": "The mouse drag of the lever and carriage was not tested; the handoff says so and gives matching constraint counts and push responses instead. The comparison solve tongue_without_bevels had no result in the FE cache at audit time."}
  ],
  "summary": "Checked his saved files read-only in SolidWorks: 8 hashes match, 0 errors in the 5 parts, A. Handles and PX2 in both configurations, cams at 0.0, nothing moved but the two outer M6 (0.85 deeper), backup good, sketches editable. Re-read the FE fields of the halves (307 MPa finer, 360 a local mesh spike, both under 0.85) and hand-checked the M6x18 reach at 8.85 mm: pass with notes."
}
```
