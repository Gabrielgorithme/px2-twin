# Audit CLOSER-IN-SIM #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T17:28:33+01:00, branch `run2/CLOSER-IN-SIM`.

I found no blockers. My own code, working from the raw export mesh, reproduces the builder's stop pose and midarm gap, and the re-solved latch margin matches.

- **Stop pose:** the closer bushing leaves the nut at -8.11 deg, with 0.0149 mm to the midarm.
- **Closer pin:** it sits at (5.3226, 10.9995) in the carriage frame, against the twin's (5.32, 11.0).
- **Flagged test edit:** it is stricter, not weaker. The old line pinned a known 0.49 mm error; the new one requires pin and bushing within 0.01 mm of the CAD.
- **Not re-run:** I read Play's 0.45 mm margin from the stored `clash.json` and did not bake it again.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "test_toy_accuracy.py::test_play_accuracy was never completed on the drawn closer (the builder stopped it at about 15 min), and the other browser tests of Play and test_twin_consistency.py were not run. The merge suite has to cover them."},
    {"severity": "info", "text": "Play's 0.450 / 0.475 mm margin was checked from the stored docs/latch_margin/clash.json and by reading the code (Play builds its latch through the sim's own _build_latch_cfg). I did not bake Play's table again."},
    {"severity": "info", "text": "The handoff table puts the midarm limit at about -8.5 deg. On the raw outlines at the rear stop I get -8.29 deg, so the nut has about 0.18 deg of room, not 0.4 (the test comment says 0.4 too). The recorded 0.015 mm gap is right, but it is below machining tolerance: read it as just clear at nominal."},
    {"severity": "info", "text": "With a spec that carries the drawn closer, the sim takes the pin from the spec, so a what-if edit of carriage.closer_rod_C no longer moves it, and a lever.midarm_length_mm more than 0.05 mm from the drawn 125.4 raises an error. p2_sized matches the drawing on both."}
  ],
  "summary": "Read the diff, the flagged test edit (stricter: 0.49 mm off became under 0.01 mm) and the stored studies; recomputed the stop pose from the raw export latch_2026-12-25 with my own code: nut -8.11 deg, 0.0149 mm clear of the midarm, closer pin (5.323, 10.999) in the carriage frame, all matching the builder.\ntests/test_latch_margin.py passes 6 of 6 including the slow 0.450 / 0.475 mm re-solve, cad_stale.merge_problems is empty and no protected file changed. PASS-WITH-NOTES, info notes only."
}
```
