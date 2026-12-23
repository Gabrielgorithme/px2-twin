# Audit SHOT-REGISTRY-REAUDIT #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T21:52:43+01:00, branch `run2/SHOT-REGISTRY-REAUDIT`.

The previous blocker is fixed. The nose lift was re-run on the current guide, and the roll-out margin is no longer claimed.

- **Guide inputs:** the trough floor is 23.614 + 0.003196 x, matching the CAD-E read-back. The builder's script gives its front end as x -12.81, from the STEP of `BoltGuide` with SHA-256 4c4dbd6b..., the hash BOLTGUIDE-WALLS recorded as current.
- **Lift table:** every "current guide" lift and exit angle in the handoff matches the builder's saved output (hold and rest, mu 0.1 to 0.3, half step). The worst case is B154 at 0.412 mm and +0.74 deg, against 0.413 mm and +0.74 deg in my round 1 run.
- **Wall subtraction:** 1.78 - 0.368 = 1.41 mm at x -20.1, and 1.78 - 0.413 = 1.37 mm at the greatest lift. The handoff states both, with where each is taken.
- **190 gr shot:** 12.31 g at 45.3 m/s gives 12.6 J, which agrees with the recorded fact.
- **Scope of the diff:** only the register, the handoff and an archived picture changed. No sim code, test or limit was touched, and both register entries name this task.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "BOLT-GUIDE-REAL (spec on coord/run4-resume-queue, not yet on main): make sure it is queued and run. With the nose lifted, the guide wall left is 1.37 to 1.41 mm against the 1.35 mm of BOLT-G's static roll-out check, a gap about the size of his machining tolerance, and the check has not been run with the bolt lifted and pitched. The bolt sim also still reads the 11-30 guide."},
    {"severity": "info", "text": "mu 0.1 gives B154 0.413 mm against 0.412 at mu 0.2, so 'worst case' holds to 0.001 mm. The handoff already states the mu sensitivity."},
    {"severity": "info", "text": "The archived picture nose_lift.png still carries the title 'still just enough'. The handoff says this claim is not accepted and that the picture is archived for that reason."}
  ],
  "summary": "Round 1 blocker resolved: checked the lift script's guide inputs against the CAD-E read-back and BOLTGUIDE-WALLS hash, its saved output against the handoff table (0.412 mm, +0.74 deg; my round 1 run 0.413), the wall subtractions and the 190 gr energy by hand.\nThe recorded facts are correct and labelled simulated, no roll-out margin is claimed, and no sim code, test or protected file changed: pass with notes."
}
```
