# Audit STR-03 #1 — PASS-WITH-NOTES
Run 2, 2026-12-02T22:01:09+01:00, branch `run2/STR-03`.

**Verdict: PASS-WITH-NOTES.** I found no C1 defect on `run2/STR-03`, and I didn't change the branch.

- **Going under the 11 J floor was authorised.** Gabriel's answer "c" is in the orchestrator inbox (21:14), and the builder log shows the card's option (c) word for word: keep cam D at 30 × 5 mm and accept 9.9 J at the bolt. Strain stays at 0.77 %.
- **The main result reproduces.** I solved the pick preset again on my own and got the handoff's numbers to the last digit: 333.9 N peak, 15.237 J, 0.7700 % strain, 388.0 N at the rear stop, 92.36 N hand force, cable 560.1 N (640.1 N at E 40).
- **It is converged.** Halving the cam polyline step and the draw step, and doubling the RK4 steps, moves every output by less than 0.002 %.
- **The hand checks hold:**
  - The fallback/pick ratio is 0.821 for both energy and force, which matches the ratio of the two stadium cross-sections. Strain is the same for both widths, as it should be.
  - Bolt energy: 0.65 × 15.237 = 9.90 J.
  - Eye loops: 37.91 mm on R4 and 54.70 mm on R8.
  - One frame-B point: the cam fixed point at brace comes out at (−70.64, 136.43).
  - The two string sensitivities (0.021 %/mm cable, 0.0075 %/mm primary) and the "0.77 % held at the rear stop" figures match the metrics file.
- **All four recorded facts are in the files they name, and the hard limits pass:** the nut at 443.5 N against 600 at E 40, the hand force at 105.6 N against 120.
- **Nothing protected was touched:** no file under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes`, frozen or baseline changed, and no test was weakened (the new test only skips if the committed metrics file is missing).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Cam axle and bores: section 6 says 'not checked here' with no load number, although Ts rises from about 356 N to 501 N at E 35 (640 N at the E 40 rear stop). State the resultant on the axle so STR-08 or CAD has a number to size against.",
    "With the cable 2 mm short the hand force reaches 116.9 N at E 40 (3.1 N margin) and strain 0.811 %. The 'cut long, take up at the Tensioner' rule is the only thing protecting both limits; it should carry over to the CAD and assembly notes.",
    "The cable post-to-throat length 168.87 is a straight subtraction (160.87 + 19.998 - 12.0), which assumes the throat lies on the lead line. That is fine as the nominal, but say it is approximate at the eye.",
    "Run time is given as 'about 2 min' in the handoff and 'about 6 min' in the build_pick.py docstring.",
    "The 400 gr bolt has no BAL-06 eta band. The handoff says so; the chronograph test it proposes is the real closure for the 11 J question."
  ],
  "summary": "Re-solved the pick preset on my own (identical to the handoff), halved the cam and draw steps and doubled the RK4 steps (all outputs move < 0.002 %), hand-checked width scaling, bolt energy, eye loops, a frame-B transform and every recorded fact against the metrics, and confirmed Gabriel's answer (c) in the run2_state inbox and card. No protected file touched and no test weakened; PASS-WITH-NOTES."
}
```
