# Audit CUSHIONS-BACK #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T02:28:52+01:00, branch `run2/CUSHIONS-BACK`.

The sliders now lie along their slots in both modes, and a resync cannot silently lose them. All checks below were on this branch; I did not re-run the headless page check, only read its saved output and code.

- **Flank angle:** I took the wall normals straight from the CAD meshes of 12-14 and 12-22. The largest long flat is at 90.0° on the closer pair, 76.0° (= -104.0°) on the front and 0.0° on the rear. This confirms the new axis and the old 2.79° error.
- **Map changes:** comparing all nine maps with `main`, only the slider entries, the carriage's node list and the coverage counts moved.
- **Resync step:** the split runs inside `build_map`, which `cad_sync` uses, and `cad_sync` fails on any slider fault.
- **Tests:** `tests/test_twin_cushions.py` gives 13 passed. It includes the lost-map case, which it detects. No existing check was weakened.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "tests/test_twin_cushions.py (72 s here) is not in this task's targeted list, so the orchestrator's targeted run did not exercise the new test. I ran it on the branch: 13 passed."},
    {"severity": "info", "text": "The committed test checks the timeline poses through tools/twin_motion_check.cock. The Play result (0.113 deg worst, 531 poses) rests on the one-off docs/twin/cushions_back/page_check.py run, which I read but did not re-run. The same map and drawing code serve both modes."}
  ],
  "summary": "Verified the flank angles independently from the CAD mesh normals (closer 90.0, front 76.0 = -104.0, rear 0.0 deg), compared all nine maps with main (only slider entries, carriage node list and coverage counts changed), and read the resync path, the viewer change and the saved page check (worst 0.113 deg against the 1 deg limit).\nThe new test passes 13/13 and detects the lost map; build_map and cad_sync now carry the split. PASS with two info notes."
}
```
