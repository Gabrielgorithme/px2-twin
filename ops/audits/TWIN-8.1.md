# Audit TWIN-8 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T11:37:03+01:00, branch `run2/TWIN-8`.

I'm passing TWIN-8 with notes: I found no blockers. The handoff's numbers match the sims, the test checks AS-SIZE's table for real, and no existing check was weakened.

**Diff and scope**
- The branch changes six files: the new `px2_twin/twin/effort_timeline.py`, an opt-in `effort` flag in `service.py` and `server.py`, two new test files, and the handoff.
- Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed, and no existing test was edited.
- No stress, allowable or factor is set in the new code. It only maps names onto the effort rows and calls `utilisation`.
- The effort block is added after the TWIN-6 answer is built. `test_effort_is_opt_in_and_changes_nothing_else` checks that the rest of the answer is unchanged.

**The test is real**
- (a) checks every `sim`-basis scalar, force and contact against the sim's own rows: exact at native samples, linear in between to 1e-9. Any value it cannot place fails the test.
- (b, c) read AS-SIZE.md table 2 directly, match all 27 rows in all 5 cases to printed precision (`checked == 27`), and check that the peak loads equal `hand_checks.json`.
- (d) rebuilds each sample's loads from the answer's own `name_map` and checks the row, phase, value and peaks.

**Hand check on `p2_pick` at 154 gr**
- Tp peak is 668.44 N. Cam post root: 0.6031104 × 668.44 = 403.14 MPa, and 403.14 / 503 gives u 0.8015, as the handoff says.
- Axle load is 1740.65 N. Axle pin: 0.1532706 × 1740.65 = 266.8 MPa, u 0.430, as stated.
- The limbs govern at u 0.991: strain is 0.7631 % against 0.77 % in the latch pull-away, sourced from `draw_force`. The lever crank pin comes next at 444.6 MPa, u 0.717. Both match the handoff.

**Convergence**
I re-ran on every native sample (1649–1757 samples per case) instead of 241:
- Limbs go from u 0.991 to 0.9915.
- The cam peak moves by less than 0.001 in every case: u 0.8015 at 154 gr, 0.525 at 250 gr, H1 boss root 0.319 at 400 gr, and 1.0334 in dry fire at EA 300.
- The lever stays at 0.7173.

So the 241-sample result is converged. The shot peaks come from the ShotRow run maxima, so they don't depend on how finely the timeline is sampled.

**Decisions**
All six are the least disruptive options and none lowers a margin or limit. Decision 3 is the only one that departs from TWIN-PLAN: it runs the AS-SIZE check on `p2_pick_strbal` instead of `p2_pick`. That's justified, because cam D moved the loads by up to 4.7 %, and `strbal`'s loads are shown to equal AS-SIZE's to within 0.05 N.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 'Over the whole p2_pick cycle the limbs govern bolt shots at u 0.991' means the twin timeline cycle: the rear-stop overtravel is not sampled, and there STR-08 gives 0.7834 % (u 1.02, the limb_strain row's own note). The handoff's Limits section says so; the fact text should add 'on the timeline (to the latch, rear stop not sampled)'. DESIGN_LOCK judges 0.77 % at full draw, so no verdict changes.",
    "The lever's governing row is crank_pin_bending_alloy_steel (620 MPa, u 0.717). DESIGN_LOCK (12-04) says the twin's allowables use the hardened ISO 8734 dowel. Both rows are active and the max takes the more conservative one. That comes from TWIN-12's rows, not from this branch, but the viewer will show the generic-steel figure as the lever's colour.",
    "SERVICE_VERSION is left at 1.0.0 although the answer can now carry an effort block. This is harmless because the flag defaults off; a minor bump or an effort version in the cache key would be cleaner. effort_block already carries its own version, 1.0.0.",
    "Draw-phase limb strain peaks at 0.52 % while latch close reaches 0.76 %: at 241 uniform samples the draw segment ends well before full draw, and the latch segment covers the rest. This comes from TWIN-6's segmentation, not this branch, and is worth checking for the viewer's colours (TWIN-10)."
  ],
  "summary": "Verified the diff (opt-in effort block, name map only, no protected files, no existing test edited). Read the consistency test (checks against the sims, AS-SIZE table 2 parsed from the doc, 27 rows x 5 cases) and hand-reproduced p2_pick at 154 gr (cam post root 403.14 MPa u 0.8015, axle pin 266.8 MPa, limbs u 0.991, lever 0.717). Re-ran on every native sample (converged within 0.001). PASS-WITH-NOTES."
}
```
