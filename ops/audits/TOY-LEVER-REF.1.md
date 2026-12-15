# Audit TOY-LEVER-REF #1 — PASS-WITH-NOTES
Run 2, 2026-12-15T14:04:08+01:00, branch `run2/TOY-LEVER-REF`.

**Verdict: PASS-WITH-NOTES.** None of the checks below found a wrong number, a weakened check or an unsafe mechanism.

**What I checked myself** (from the cached p2_sized lever pack, which was baked after the last code commit):

- **Converged:** from 134 deg and from the rear stop I halved the step from 50 to 25 µs. Catch time moved 0.04 % and catch energy 0.08 %, both toward the tight-tolerance solution. At 25 µs: 29.188 ms, 24.049 m/s, 12.228 J; reference 29.199 ms, 24.060 m/s, 12.238 J. The claimed 29.2 ms, 24.0 m/s and 12.2 J hold.
- **Energy adds up:** from the rear stop the string gives up 16.91 J. That equals 12.93 J at the catch, 0.015 J kept by the bow, 3.95 J lost to friction and 0.04 J lost to the step. So the handoff's "15.65 J" is the nock curve, and the hooks curve holds 1.18 J more. From 134 deg: lever inertia at the catch 1.987e-3 kg m² and grip radius 0.2168 m give 24.04 m/s, as claimed.
- **Inputs are plausible:** the lever's inertia about the pivot (1.68e6 g mm² for 93 g) matches a rod about 232 mm long, against a 217 mm grip radius.
- **Elastic check:** the energy compared is the bolt-like mass's own kinetic energy (½·0.197·12.572² = 15.55 J). That is the right quantity for the lever, because the hooks sit in front of the string exactly as a bolt does. The builder first compared the string's own speed and got 2.3–9.7 %, which is over 5 %. Switching to the mass speed is justified physically and is disclosed, so I don't count it as widening the tolerance.
- **No self-lock:** at mu 0.2 friction is at most 0.31 of the string torque anywhere, so no band where the lever stays is possible.
- **Tests:** the 14 test functions compare model against model in the test, nothing is pinned, and both step methods are run. The scheme-choice rule matches acceptance 6. No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.

**Notes (not blocking):**

1. The energy guard in step 6 adds a step that the spec's scheme does not have: when a step would create energy, its speed is scaled down. That is what makes "never creates energy" hold for the baseline step. It doesn't hide any inaccuracy: the step error still passes against the reference and shrinks when the step is halved. But the browser port (TOY-LEVER) must copy the guard exactly, or the step-for-step comparison will fail.
2. The "smallest net return torque 0.0028 N m at 32.1 deg" is simply the value at the first table node above the catch, where the string force goes to zero. Its size depends on the grid. The robust number is the ratio of friction to string torque (at most about 0.31 at mu 0.2). Against the planner's 0.05 N m at 32.6 deg, this model gives 0.016 N m at that same angle.
3. The handoff's "15.65 J above brace" reads as if it were the hooks curve; it is the nock curve.
4. Where the string leaves the hooks in the elastic model is only stated loosely ("in the last part of the stroke before brace"). An angle or draw would be better.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The step-6 energy guard (speed scaled down to the energy budget) is an addition to THE_SCHEME. It is in Decisions and doesn't affect accuracy (T-step passes, step halving converges toward the reference), but TOY-LEVER must port it exactly or the T-port comparison fails.",
    "The no-self-lock minimum (0.0028 N m at 32.1 deg, mu 0.2) is just the first table node above the catch, where the string force goes to zero, so its size depends on the grid. The robust figure is friction/string torque at most about 0.31 at mu 0.2 (0.016 N m at 32.6 deg, against the planner's 0.05). Consider recording the ratio in the established fact.",
    "Handoff elastic-check section: '15.65 J above brace' is the nock curve (U_above_brace_nock_J); the hooks curve holds 16.83 J at the rear stop. The wording reads as the hooks value.",
    "Where the string leaves the hooks in the elastic model is stated only as 'the last part of the stroke before brace'; an angle or draw in mm would make the statement checkable."
  ],
  "summary": "Independent re-runs from the cached pack: halving the step 50->25 us moves catch time/energy 0.04/0.08 % toward solve_ivp; the energy balance from the rear stop closes (16.91 J = 12.93 + 0.015 + 3.95 + 0.04); grip speed matches I_catch and grip radius; the elastic check uses the mass's own KE, which is correct; friction/string at most 0.31 at mu 0.2; the tests are model against model with no pins and both schemes run. No C1 defect: PASS-WITH-NOTES."
}
```
