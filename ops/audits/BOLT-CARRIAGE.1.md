# Audit BOLT-CARRIAGE #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T09:55:20+01:00, branch `run2/BOLT-CARRIAGE`.

I found no blockers. I re-ran the new page test and checked the contact angle by hand, and both support the builder's result.

- **Guard flags:** neither one weakens a check.
  - The `skipif` only skips when no browser is installed. It did not skip here: 3 passed.
  - The old 1e-9 bound worked because the old quantity was linear between samples. The new clearance isn't linear, so it is held to the pack's existing 0.02 mm floor, against 0.0014 mm as the handoff reports.
- **Bench sheet:** the spec said not to write a new order without Gabriel. The coordinator's notes record Gabriel's OK on 12-24 at 09:27, before that commit.
- **`tests/test_twin_consistency.py`:** I reproduced the first of the 7 failures, a cam stress of 366 MPa against the pinned 378. That 3 % drop matches the lower shot load since DRYFIRE-SIGN, and this branch changes no simulation or data file.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "tests/test_twin_consistency.py fails (7 per the handoff). I ran it with -x and reproduced the first: cam_post_root_r025 at 154 gr gives 365.9 MPa against the pinned 378. The 3 % drop matches string pull 656 N against 679 N after DRYFIRE-SIGN, and this branch changes no sim or data file. Not run on the base commit. Action for the coordinator: confirm it on main, then regenerate the AS-SIZE pins by their own path, old shown against new, so the merge suite can catch real regressions again."},
    {"severity": "follow_up", "text": "docs/trigger_hw/bench_sheet.md has no order for unloading a cocked bow with a bolt on, and section 7 and the card do not say the bolt only fits with the lever home (10.4 deg or less). The carriage meets the bolt if the lever is pulled, so add both before the first live shot."},
    {"severity": "info", "text": "docs/bolt/carriage/HANG.md cites docs/established/DRYFIRE-SETTLE.md, which is not on main yet. The numbers (5050 N, band 4620-5350, simulated) match the handoff on branch run2/DRYFIRE-SETTLE. The link resolves once that task merges."},
    {"severity": "info", "text": "The carriage outline comes from mesh px2_2026-12-22 (STEP export, SHA-256 recorded) and is not a new SolidWorks read-back; the handoff says so. test_bolt_carriage.py rebuilds it from the served mesh and compares within 0.002 mm, so a new mesh will flag a stale outline."},
    {"severity": "info", "text": "Both guard flags are justified. The skipif only covers a PC with no browser, and it did not skip here. The 1e-9 bound applied to a quantity linear between samples; the new clearance is not linear and is held to the pack's existing 0.02 mm floor (0.0014 mm per the handoff)."},
    {"severity": "info", "text": "The spec forbade a new bench-sheet order without Gabriel. Gabriel's OK for the order with a bolt on is recorded in run2_state/PILOT_NOTES.md, 12-24 09:27, before the commit that wrote it."}
  ],
  "summary": "Checked the rule by hand at 10.41 deg (carriage top z 23.602 against shaft underside 23.602 mm; 4.89 mm clear at the 7.0 deg stop, -0.12 mm at 10.5 deg) and re-ran test_bolt_carriage.py: 3 passed, with the overlap measured on CAD sections from the drawn matrices; the bolt appears at 10.2 deg in the timeline and the lever stops at 10.41 deg in Play.\nThe recorded facts match stroke.json, the hanging-bow order has Gabriel's OK, and no check was weakened: PASS-WITH-NOTES."
}
```
