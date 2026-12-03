# Audit AS-SIZE #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T12:06:50+01:00, branch `run2/AS-SIZE`.

I re-checked the one blocker from round 1, the LimbClamp slot-wall stress, and it is fixed. The new numbers hold up in my checks, and only `docs/` files changed on the branch.

**What I checked**
- **New method:** `docs/as_size/clamp_plate_fe.py` stops using the peak surface stress on the fully fixed edge, which keeps growing as the mesh is refined (0.68 → 0.80 → 0.90 MPa/N for the 2.0 wall). Instead it works out the bending moment each held edge carries from the support reactions, then turns it into the standard clamped-edge plate stress 6m/t².
- **Mesh convergence, read from `clamp_plate_fe.json`:**
  - Wall 2.0: 0.669 → 0.589 → 0.593 MPa per N of exit force. The last two meshes differ by 0.7 %.
  - Wall 3.0: 0.260 → 0.233 → 0.231. The last two differ by 0.9 %.
  - The reported value is the larger of the edge stress and the highest stress at least 0.5 mm inside the plate (0.44 / 0.20). The inside value does not drive it.
- **Force balance:** on every run the held edges take back exactly the 1 N applied (−1.0 N). The end wall carries only about 0.05 MPa/N, so almost all the load goes to the two side edges. That makes physical sense for a strip held on both sides with the load near its free edge.
- **Numbers recomputed by hand:**
  - 6061, wall 2.0, 154 gr: 0.5931 × 0.3062 × 1407.1 = 255.5 MPa. Margin 276/256 = 1.08.
  - 7075, wall 3.0, 154 gr: 0.2306 × 0.3062 × 1407.1 = 99.4 MPa.
  - 7075, wall 3.0, EA 1200: 0.2306 × 0.3062 × 3938 = 278 MPa. Margin 503/278 = 1.81.
  - 6061, wall 2.0 yields at about 1521 N of clamp load. That is between the 1407 N of a 154 gr shot and the 1775 N of dry fire at EA 300, so the claimed dry-fire limit of EA 210 kN fits.
  - These match `hand_checks.json` and the handoff table.
- **Wording:** the three recorded facts about the clamp and the "superseded" fact now give the converged values and are tagged "simulated, assumed model", and the handoff says so too. The old "yields at a normal shot" and "must be 7075" wording is gone.
- **The decision still holds:** 7075-T6 with a 3.0 wall is the smallest change that passes dry fire at EA 1200. This rework only lowered the clamp stresses, so no margin went down.
- **No forbidden files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Notes (none of them block)**
- The 6m/t² value is a nominal stress at a perfectly clamped edge. It includes no stress-concentration factor for the real boss and spacer corners, and the fatigue check uses it as unnotched. When CAD-B adds the root fillets, they should be at least as large as the model assumes.
- The real spacer and boss clamping (held by the two M4 screws) is less stiff than a fully fixed edge, which moves load around. A bench strain or deflection check on the as-built clamp would firm up the "simulated" tag.
- The 3.5 mm wall result rests on only two meshes that differ by 10 %. That is fine since 3.5 was rejected, and the handoff says so.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "LimbClamp slot-wall 6m/t^2 is a nominal clamped-edge stress with no root-fillet Kt; the fatigue check uses it as unnotched. CAD-B should give the boss/spacer roots at least the radius the model assumes.",
    "The fully clamped side edges idealise the M4-clamped spacer; a bench strain or deflection check on the as-built clamp would firm up the simulated tag.",
    "Wall 3.5 rests on two meshes only (10% apart); acceptable because the option was rejected and the handoff says so."
  ],
  "summary": "Round-1 blocker cleared: the slot wall now uses the clamped-edge bending stress from edge reaction moments, converged over 3 meshes (2.0: 0.589->0.593, 3.0: 0.233->0.231 MPa/N; reactions sum to -1 N). I recomputed 256/99/278 MPa, margins 1.08/1.81, the EA-210 limit and the reworded recorded facts by hand, and they match the json and the handoff; no forbidden paths changed. PASS-WITH-NOTES."
}
```
