# Audit STRETCH-ON #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T19:45:49+01:00, branch `run2/STRETCH-ON`.

The branch passes: no blockers, and I made no commit on it.

- **Changes since audit #1:** four files, and no sim code moved.
- **Trigger break fix:** I tested it directly, without the 2-minute bake. The sim's own search at 361 N breaks at grid step 15307. The old rounding of a crossing at 15307.0005 gave step 15308; the new exact-pose check gives 15307.
- **Preset:** `asbuilt_2026_12_01_gabriel_limits` gains one null line, meaning fixed-length strings. Its 5 tests pass.
- **Audit register:** the two `shot_energy` hashes match the files, and those files are unchanged since the audited commit. `test_real_registry_names_passed_audits` fails here only because `ops/audits/STRETCH-ON.1.md` doesn't exist until the merge.
- **Recorded facts:** they match the files they name.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "tests/test_validation.py::test_real_registry_names_passed_audits fails on the branch only because ops/audits/STRETCH-ON.1.md is written at the merge (same order problem as SHOT-REAUDIT). The register's two shot_energy hashes equal the current files, unchanged since the audited commit b22d70cb. My run of the rest of that file was cut off by a time limit, so it has no verdict from me."},
    {"severity": "info", "text": "test_breaks_reproduce_the_sims_lattice_and_the_build was not run (cold trigger bake). I checked the fix at 361 N without the bake: sim break at step 15307, old rounding 15308, new lattice_break 15307. The merge suite must still run the test on the baked pack, at all four forces."},
    {"severity": "info", "text": "The slow tests the handoff lists without a verdict (toy latch, toy and shot packs, test_twin_api.py, web/3d/test_ranges.py, test_past_brace.py, the rest of shot_dynamics) still need the merge or nightly run."},
    {"severity": "info", "text": "322.6 N is 331 N scaled by the E 37 ratio, and the recorded fact now says so. The 0.2 N left at rest -1.00 deg and the 9.82 N at -0.90 deg are already queued as STRETCH-TIDY."}
  ],
  "summary": "Checked the diff since audit #1 (preset null line, register hashes, break-table fix), solved the 361 N break directly (sim 15307, old rounding 15308, new 15307), and matched the recorded facts to trigger_low.json, compare.json and output_ranges.json; by hand, 190 gr at 45.0 m/s gives 12.47 J and 331 x 379.8/389.7 = 322.6 N. test_gabriel_limits.py passed (5).\nNo sim code moved since audit #1, no test or limit was weakened and no protected file was touched; the red strain test is already fixed on main. Pass with notes, no auditor commit."
}
```
