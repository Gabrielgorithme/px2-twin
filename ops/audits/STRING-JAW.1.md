# Audit STRING-JAW #1 — PASS
Run 2, 2027-01-01T04:38:57+01:00, branch `run2/STRING-JAW`.

The drawn string now clears the nut from the trigger break on, and my own recomputation matches the builder's numbers. The branch passes with two information notes and no blockers.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The 0.06 mm clearance holds for the string drawn bare at 1.895 mm, as the recorded fact says. With the served cord's 1.336 mm centreline offset as radius, the same drawing would read 0.33 mm inside the nut in launch. It already reads 0.24 mm inside at the break, before the nut turns, so this comes mostly from the existing seat drawing and not from this change. Do not read the 0.06 mm as a physical clearance of the served string."},
    {"severity": "info", "text": "The fastest leg in Play up to 3 ms rises from 11.7 to 17.9 mm/ms at 250 gr because of the 3 mm ease (assumed, display only). It stays well under the whole launch's 40.7 mm/ms, and the handoff reports it."}
  ],
  "summary": "Rebuilt the p2_sized timeline with and without the change for 190, 250, 400 gr and dry fire: only the two string shapes of 17 to 19 samples differ, the largest leg step is unchanged (14.7 / 13.7 / 13.6 / 18.1 mm), and nut depth at 250 gr goes from 1.69 mm to 0.06 mm clear (also every 0.025 ms up to 2 ms; 0.22 mm ahead of the horn at 1.0 ms confirmed).\nThe string clears every other part in the samples around release at 250 gr, test_play_shot (Play against the timeline, point by point) passes, and no check was weakened or protected file touched: PASS."
}
```
