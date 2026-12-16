# Audit TOY-TRIG-REF #1 — PASS-WITH-NOTES
Run 2, 2026-12-15T17:47:34+01:00, branch `run2/TOY-TRIG-REF`.

I recommend **PASS-WITH-NOTES**. Nothing I checked gives a wrong number, a weakened test or an unsafe mechanism.

- **Diff:** it only adds things (8 files) and touches nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The model and tests live in `px2_twin/toy`, and the paths the acceptance names re-export them so pytest still collects all 25 tests. Every test checks the model against the latch sim or against itself, with no pinned reference numbers. None was skipped or loosened, so I did not rerun the suite.
- **Own check:** I loaded the baked pack and worked out the return time by hand from the energy balance on its return-sense table. From 1 deg it gives 1.11461 ms against the model's 1.11460 ms. From 2 deg it gives 1.97927 ms against 1.97922 ms. The baseline step is about 0.45 % short at 1 deg and 0.25 % at 2 deg, matching the handoff's step sweep.
- **Values read off the tables:**
  - The trigger returns below 2.981 deg.
  - The pull force goes negative at 3.551 deg, the build's break exactly.
  - The finger force at rest is 11.93 N, the `statics_flat` value. It is 9.49 N in the returning sense.
  - The finger's maximum torque is 1.71 N·m, which is 45 N at 38 mm.
  - The inertia is 9.40e-6 kg·m² for 19.3 g of trigger, a turning radius of about 22 mm. That is plausible for a 38 mm finger radius.
- **Inputs:** they are the real ones: the build's 363.4 N latched force, its 0 deg rest and the friction values from `design.latch`. The inertia comes from the CAD export and is labelled assumed, as acceptance asks.
- **Decisions:** using `statics_flat` (the model the hold test uses), cutting the tables at the slip flip, shipping the half-step and keeping the code in `px2_twin/toy` each fit the acceptance and lower no margin.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "TRIG-HOLD cross-check: all 7 comparable rest-0 cases have held < 0, so only the 'returns' outcome is exercised; agreement is real but cannot discriminate a 'held' case. The 42 rest != 0 rows and 54 MC rows are listed as not compared with a reason (latch sim has no rest/tolerance input) - justified.",
    "Cross-check runs the p2_sized geometry with each case's F/mu/springs, not TRIG-HOLD's trigfix spec; breaks agree to the lattice, held differs by up to 0.11 deg (stated in handoff, no outcome change).",
    "Handoff 'Against R6' line quotes the limit range 2.89-3.30 deg 'in every row' - that spans both 363.4 N and 328 N rows; at 363.4 N alone it is 2.89-3.17 deg. Wording only.",
    "test_affine_law_and_poses_against_fresh_sim_solves_off_node has a dangling comment ('the affine law itself: the sim at F against a + b F from two other forces') with no code under it; the affine law is still checked via table vs fresh _finger_torque at 3 forces off-node, so acceptance is met.",
    "Model/tests live in px2_twin/toy and are re-exported from px2_twin/sims/toy_dynamics (decision 5, avoids re-keying build caches); acceptable."
  ],
  "summary": "Read the diff (additive only, no protected paths), the tests (fresh latch-sim solves off-node at 3 forces, breaks from the sim's own search, nothing weakened) and the handoff; independently checked the return time by energy-quadrature on the pack tables (1.11461 vs 1.11460 ms, 1.97927 vs 1.97922 ms), limit 2.981 deg, break 3.551 deg, 11.93 N at rest, 45 N x 38 mm = 1.71 N m, inertia plausible (k about 22 mm). PASS-WITH-NOTES: wording-level notes only."
}
```
