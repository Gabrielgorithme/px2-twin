# Audit TRIG-NOBLOCK #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T04:06:39+01:00, branch `run2/TRIG-NOBLOCK`.

I've finished the hand checks and I'm writing the verdict.

**Contact pressure check.** I recomputed the governing number by hand.
- The combined stiffness of the steel roller on 7075 comes out at 59,660 MPa.
- For the Ø6 roller on the R6 face, the effective radius is 2.0 mm.
- At 600 N the load is 86.4 N/mm along the 4.4 mm contact line.
- That gives p0 = 906 MPa, which matches the handoff.

**Limits.**
- No-dent limit: 1.67 × 503 = 840 MPa.
- Stable-dent (shakedown) limit: 4 × 503/√3 = 1162 MPa.
- Both are set before any number is computed, as the spec asks.

**Reproducibility.**
- I re-ran `noblock.py`; it rewrites `noblock.json` byte for byte.
- Every row of `tshift_table.json` matches the handoff tables: the slide sweep, the sunk-face runs, and the failures listed at a +0.10 mm slide.

**Hole sizes.** The Ø1.20 hole gives up to 0.10 + 0.03 = 0.13 mm of slide, which fails the hold angle. For the Ø1.10 hole, 0.05 + 0.03 = 0.08 mm is consistent.

**Scope.** The branch only adds files under `docs/`. Nothing under `run2/` or `ops/` and no CAD was touched. The nut and the sear pivot are untouched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "§4.2 'if not pushed, slide 0.08 -> R8 upper ~29.7 N, passes on a nominal part': at TRIG-CHK1's D12 worst corner (29.93 N) the same slide gives ~31.9 N, outside the 15-30 window. The push against the end wall is therefore required, not optional; the CAD follow-up's assembly note should say so (it does) and the fact line could add 'required'.",
    "§5 engagement arithmetic: 9.25 − 6.98 − 1.25 = 1.02 uses the thinnest block, but a thicker block is the worst case: 9.25 − 7.00 − 1.25 = 1.00. The claim '≥ 1.00 per side' still holds; only the worked example is wrong.",
    "Pushing the block onto the end wall needs the Ø1.10 hole's radial play (≈0.046 with an m6 dowel) to exceed the hole position error (±0.03) plus any end-wall/hole position error in the halves (same set-up, small). The margin is about 0.016 mm. If the dowel binds first, the block sits ≤0.03 off the wall (R8 about +0.75 N) and the dowel carries ≤57.5 N (bearing about 8 MPa), which is harmless. Worth one line in the follow-up.",
    "D4: run-in under the fixed 1.3 mrad tilt (1184 MPa elastic, 1.9 % over shakedown) is physically sound for a tilt that doesn't change from shot to shot. The 2.0 mrad row (1309 MPa, 13 % over) relies on the same argument; a 4.4 µm dent is still inside the 0.010 sunk-face run.",
    "Pitting life estimate (~1e4 shots at 517 N, ~1e5 at 375 N, assumed order of magnitude) is the real limit of option 1. It is stated plainly with a 'make 3 blocks' remedy, which fits the hobby brief."
  ],
  "summary": "Hand-recomputed the 7075 Hertz pressure (906 MPa at 600 N) and both limits (840 / 1162 MPa). Re-ran noblock.py (output byte-identical), cross-checked tshift_table.json against every handoff table, and checked the hole-play arithmetic and the diff scope (docs only, no CAD/run2/ops). All acceptance lines are met and the numbers are right; PASS-WITH-NOTES."
}
```
