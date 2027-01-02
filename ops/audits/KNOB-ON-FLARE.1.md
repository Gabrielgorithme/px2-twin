# Audit KNOB-ON-FLARE #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T13:37:28+01:00, branch `run2/KNOB-ON-FLARE`.

Both round 1 blockers are fixed, so this passes.

- **Root radius at the tolerance's end:** the builder solved R0.5 and R0.55 in full on two meshes each. The handoff, both README files and the json now agree with those solves. `Root_R` is tightened to 0 / -0.05.
- **The `ring` cut-out:** the text now says it ranks shapes under one driver, and gives a strength figure only when the driver has the same round. That matches the rows I read.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "BAR-FLARE-CAD milling note: Root_R is now 0.55 to 0.60, and R0.5 is out (u 0.97, above the hole's 0.96). A cutter with a stock 0.5 mm corner radius run straight around the spigot leaves R0.5, which is out of tolerance. The note should tell him to step the round with a smaller corner radius or ball, and to check the round before the knob is used. docs/dryfire/knob_b/README.md gives the size but not how to cut it."},
    {"severity": "info", "text": "knobflare.json still holds the R0.5 cut-out rows driven by other rounds (421.5 / 422.3 from R0.6, 461.0 from R0.4) under `ring`. Their keys name the driver, and the handoff and docs/tens_topo/README.md say they are not strength figures."}
  ],
  "summary": "Checked the round 1 blockers and the diff since: new full-solve rows are in knobflare.json and topload.json (R0.5 444.5 / 443.4, R0.55 426.5 / 426.6 MPa, two densities, equilibrium error under 0.001 %), their job folders are in the FE cache, and the docs and recorded facts match. My power-law check through the R0.4 and R0.6 solves predicts 448 at R0.5 and 428 at R0.55, within 1 %.\nRoot_R is 0 / -0.05 in both the handoff and the knob README, worst of hole and knob stays u 0.96, and the ring cut-out's limits are stated correctly. No test, limit or protected file changed. Pass, with one follow-up on how the round is cut."
}
```
