# Audit HANDLE-DESIGN-3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T12:00:12+01:00, branch `run2/HANDLE-DESIGN-3`.

Both round 1 blockers are fixed, and I found no new ones.

- **Neck corner redrawn:** the wheel's pocket now has an R3 floor round and the wheel's edge is R2. By hand, the two rounds clear each other by 0.18 mm. My own check of the committed solids gives 0.2 mm clearance and no overlap at 75 degrees, and no overlap lowered. My run timed out before the 150 degree pose, so that pose rests on the builder's 58-pose check.
- **Lowered knock on the final shape:** I recomputed the cache keys from the committed `half_left.step`, and all four final-shape solves match. The window under the wood is at 233 MPa (u 0.51, +0.4 % between meshes).
- **Neck, lowered:** the 210 MPa row was written by hand, so I read the raw result files. They give 206.1 and 209.9 MPa at the same spot as the node spacing goes from about 0.41 to 0.23 mm. That confirms +2 %.
- **Neck, folded:** 132 and 136 MPa, both converged with the neck refined.
- **Corrected claims:** the old 182 / 284 MPa and 567 MPa values are replaced, and "strong in both positions" is now qualified. One half carrying everything alone is stated openly as at yield (458 / 467 of 460 MPa).

No test, `run2/` or `ops/` file was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "If option 3 is picked: blend the square end of the cover's R3 foot (docs/handles/fold/option3/build.py, hub_foot) and re-solve the cover on the final shape with the R2 wheel edge, back face held and screws only, to 5 % between meshes. Today's cover values (u 0.40 held, 0.86 screws only) are unconverged and come from the R0.8 wheel edge, and the screws-only case is already over the 0.85 target."},
    {"severity": "follow_up", "text": "If option 3 is picked: make sure both halves share the load (dowels between the halves, both tails finished in one clamping, bar fitted to both slots) or thicken the window under the wood. One half carrying the assumed 400 N knock alone is at yield (458 folded / 467 MPa lowered of 460, scaled), so the u 0.51 holds only with equal sharing."},
    {"severity": "info", "text": "The half_rear_corner row was written by hand because its third mesh was stopped. The raw .frd files confirm it: 206.1 MPa (b381d03a5928ab4e) and 209.9 MPa (b582d061a5239181) at the same spot, node spacing about 0.41 to 0.23 mm."},
    {"severity": "info", "text": "The auditor's own overlap check covered the lowered and 75 degree poses only; the 150 degree pose timed out and rests on the builder's 58-pose check in checks.json."}
  ],
  "summary": "Round 2: recomputed the FE cache keys from the committed half_left.step (all four final-shape solves match), read the neck corner from the raw result files (206 to 210 MPa, +2 %; window 233 MPa, +0.4 %), and checked the R3/R2 round clearance by hand and on the solids at two poses.\nBoth round 1 blockers are fixed and the wrong facts corrected: PASS-WITH-NOTES, with two follow-ups that matter only if Gabriel picks this option."
}
```
