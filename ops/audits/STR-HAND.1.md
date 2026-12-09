# Audit STR-HAND #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T02:06:39+01:00, branch `run2/STR-HAND`.

I'm passing this with notes; nothing blocks. The model's main numbers check out by hand.

**What I checked myself**
- **Teeth release point:** I took the cord angle from the latched state (328.33 N on the nut at Tp 177.34 N) and found where the teeth's arc touches the straight line from the nut. That gives d = 5.774 mm, the same as the builder's 5.774.
- **Latched end:** 328.33 N on the nut matches STR-SEAT's established 328.3 N. The nut torque checks against the pivot lever arms: 330.6 N.mm from my hand calculation at d 0.31 against 330.8 in the table.
- **Steadiness:** the nut's horizontal force rises steadily from 0 to 328.3 N and never goes above the latched load. The teeth's force falls from 358.5 N at the rear stop, so the nut and latch margins hold.
- **Convergence:** each pose is solved exactly, and halving the table step from 0.5 to 0.25 mm changes the support forces by at most 3.3 N (1 %). That is converged.
- **No weakened checks:** the only change to the motion checker is a name alias (`teeth` → `sliders`); its thresholds are unchanged. No protected files (`run2/`, `ops/`, `CLAUDE.md`, `.gitattributes`) were changed by this branch. `tests/test_string_handover.py` and `tests/test_string_seat.py` pass.
- **The 8 decisions:** each is the least-disruptive option, and none lowers a margin.

**Notes (not blockers)**
- **Nut vertical load is understated in the handoff.** It peaks at 87.3 N just after the nut takes the cord (d → 0+), not 78.3 N; I re-derived this by hand. It comes from the cord climbing 0.42 mm over a 1.69 mm straight. This round's fix did not change it. It doesn't block: no check uses it, it pushes the nut shut, and the total force stays well below 328 N.
- **Steps when the nut takes the cord:** because the cord is held at the groove bottom (Decision 8), the nut's vertical force jumps from 0 to about 87 N at d = 0, and the drawn cord steps 0.42 mm, still under the 0.5 mm limit. "No step at any contact change" is true for the horizontal forces only.
- **Draw phase still conservative:** the build keeps the draw on the old |y| 10 seat, which overstates the rear-stop force by 8 %. That was recorded as a decision.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff top lines and section 6 still say the nut's vertical load is 'up to 78 N' / '78.3 N at d 0.31'. It peaks at 87.3 N as the nut takes the cord (d -> 0+): 2 x 182.07 x slope of a 0.417 mm climb over the 1.6875 mm tangent between the nut (y 2.8125, r 1.836) and teeth (y 4.5, r 2.836) circles. No check uses it and it acts to close the nut, so it is a wording fix, not a blocker.",
    "Decision 8 (cord held at the groove bottom) makes the nut's vertical force step from 0 to 87 N at d = 0, and the drawn cord step 0.42 mm (under the checker's 0.5 mm). 'No step at any contact change' holds for the x forces only; the handoff could say so.",
    "Nut torque at the latched pose: the hand lever-arm product gives about 2978-2982 N.mm against the table's 2980.2. Rounding only."
  ],
  "summary": "Hand-derived the teeth release (d 5.7738 mm from the latched cord angle and the nut/teeth kink circles, matching 5.774), the latched 328.33 N, the d 0.31 nut torque (330.6 vs 330.8 N.mm) and the d->0+ vertical load (87 N). Checked convergence (exact poses, 0.5->0.25 mm within 1 %), the checker diff (alias only), protected paths untouched, new tests pass. The understated vertical-load peak is not checked against anything: PASS-WITH-NOTES."
}
```
