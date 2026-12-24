# Audit SHOT-SEAM #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T12:44:33+01:00, branch `run2/SHOT-SEAM`.

SHOT-SEAM passes with notes: the spike is numerical, the cure holds, and the design loads do not move.

- **Design shot:** 190 gr cable moves 1376.1 → 1376.4 N and the dry fire 3584.9 → 3585.1 N.
- **Spike:** the 262 N kick at the spike follows from the slope of k times the stretch squared, and it does not shrink when the time step is halved. After the cure, my rerun puts the 250 gr clamp peak at 906.4 N at 8.096 ms.
- **Flagged test change (`test_effort.py`):** not a weakening. The string load in that case is now 657.4 N instead of 679.0 N, so 378/460 scales to 0.80, and the exact printed text is still required. The companion test still demands 0.82 and 378 MPa at AS-SIZE's own load.
- **Tests I could not confirm:** the `test_twin_honest.py` dry-fire test did not finish in my 290 s of pytest, so I have no result for it.
- **Soft cord:** the new EA 75 kN clamp peaks fall outside the model's computed geometry, so they should not be used for sizing.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "SHOT-CORD must not size or choose a cord on the new EA 75 kN loads (handoff table: clamp 1076 N at 154 gr, 875 N at 250 gr). My rerun puts those peaks at beta -9.05 and -7.27 mm, outside the stretch table, which ends at beta -6 mm. All of the energy error builds up there (0.071 J and 0.012 J, against under 0.0002 J inside the table). Inside the table the clamp maxima are 790 and 750 N. Either run soft cords on the solved past-brace poses, as the dry fire does, or flag the peak as extrapolated. The 222.5 kN (190 gr) and 300 kN (154, 250, 400 gr) pick runs I checked stay inside the table."},
    {"severity": "info", "text": "test_twin_honest.py::test_dry_fire_peak_is_not_under_the_timeline has no pass result from the builder (cut off at 300 s) or from me (stopped at 290 s, no result). The builder's handoff also lists web/3d/test_effort.py as cut off, and test_ringdown.py, test_free_tip.py and tests/test_twin_ring.py as not run. The merge suite and the nightly run must confirm them; the frozen acceptance names only test_build.py."},
    {"severity": "info", "text": "A small step remains at brace on the soft cord: the clamp load drops 69 and then 87 N in two consecutive 0.5 us steps at beta 0 (EA 75 kN, 154 gr). That is more than the handoff's 'about 2 % of the clamp load', but it is well below the run's peak. The new soft-cord test only looks above beta 0.05 mm, so it does not see it."},
    {"severity": "info", "text": "Guard flag on test_effort.py: not a weakening. The expected text is 378/460 scaled by 657.4/679.0 = 0.80, still an exact match, and the companion test still requires 0.82 and 378 MPa at 679.0 N. The scaling in test_twin_consistency.py is what the spec's step 5 asked for, with the same rounding and the same 0.05 / 0.5 N tolerances."}
  ],
  "summary": "Read the diff and test changes, checked the recorded facts against seam.json and after_shot_pick.json, and reran six BAL-04 pick shots: the 250 gr clamp peak is 906.4 N at 8.096 ms with energy error under 0.1 mJ, and the old spike matches a 262 N k-slope force that does not shrink with the time step.\nThe design loads move about 0.02 %, no tolerance was weakened and the temporary marks are out: pass, with a warning that the EA 75 kN peaks lie outside the computed stretch table."
}
```
