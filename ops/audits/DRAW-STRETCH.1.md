# Audit DRAW-STRETCH #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T02:04:01+01:00, branch `run2/DRAW-STRETCH`.

DRAW-STRETCH passes. All three facts the builder wants recorded match `results.json`, and I found no blocker.

- **Option off:** I solved p2_sized at limb E 37 with main's `sim.py` and with the branch's. Output, checks and latch probe have the same SHA-256.
- **Energy check:** a hand estimate of the energy lost to stretch at a fixed latch position gives between 0.294 and 0.311 J. The study gives 0.302 J.
- **Shot start:** I worked through the changed starting tension and string energy by hand and they are correct. Held still at the latch, that model matches the draw model within 0.1 %.
- **Tests:** the draw_force tests showed no failure in the part of the output I kept, and the stage-cache tests passed. No existing test or limit was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Before string stretch becomes the twin's default, re-solve the trigger pull and the R6 self-hold with every tolerance at its worst, at the new low end of the latched band (about 323 N instead of 331 N). Scaled by hand, the worst pull at trigger rest -1.00 deg drops from 10.4 to about 10.1 N against Gabriel's 10 N hard minimum, and no simulation backs that yet."},
    {"severity": "follow_up", "text": "When the default is switched, change shot_energy, shot_dynamics and string_handover in the same task. With the option on, a point's U_J is the limbs' energy only (15.63 of 16.02 J at the latch), so shot_energy would under-count the stored energy, and the other two still solve with fixed-length strings."},
    {"severity": "info", "text": "The page's E 35 shot was run only at EA 170 with stretch (12.10 to 12.04 J). The EA 222.5 shot figures in the proposal are at E 37, and the README says so."},
    {"severity": "info", "text": "The README's 2e-6 N agreement at very large EA cannot be read from results.json, which rounds it to 0.0. The committed test checks it only to 1e-3 N."}
  ],
  "summary": "Verified: option off has the same SHA-256 as main's sim.py on p2_sized at E 37 (own run); all EA 145/170/195 values and the three facts match results.json; a hand energy estimate (0.294-0.311 J) brackets the computed 0.302 J loss; the shot-start derivation is correct and its static check agrees within 0.1 %.\nNo draw_force test failure seen, stage-cache tests passed, no check weakened, no real limit crossed, default proposal present: PASS with two follow-ups for the day the default is switched."
}
```
