# Audit SEAR-MARGIN #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T09:45:00+01:00, branch `run2/SEAR-MARGIN`.

I'm passing this with notes. Every governing number I checked matches its file and my own hand check. No protected files were touched, and no CAD was opened. Gabriel already accepted the result (option a).

**What I checked:**
- **Backer stress (the main result).** I treated the 2 × 4 mm steel bar as a simple beam over about 13 mm, with the 1140.9 N load spread over y −5.5 to +2.6 at 35° to its thin face. That puts the peak bending at y ≈ −0.55, the same spot as the FE peak (−0.554). The stress comes to about 1000 MPa with the support at the wall centres, and about 900 MPa if the span is taken to the slot edges. The FE gives 923.6 MPa against 1300, so u 0.71.
- **FE quality.** The three mesh passes agree within 0.1 %, and the reactions balance the applied load. The bar geometry in the model is the 2.0 × 4.0 × 14.8 mm flat.
- **Other numbers.** The 408 N case (u about 0.94) and the Gent-111 cases (u about 0.53 / 0.70) are the 600 N solve scaled by force, and are labelled estimates. The stop floor (39.9 vs 40.3 MPa) matches `block_b20.json`. The cocking balance (1.628 nominal, 1.483 worst corner) is reproduced in `spring_leg.json`. The bar-room clearances match `bar_room.json`.
- **Gaps against the acceptance.** The backer misses 0.85 at the 408 N shot and the two original margins are not reached. The handoff states this openly as "how far it gets", which the acceptance allows. The 1300 / 743 MPa steel limits come from the hardened ISO 8734 dowel values in `run2/lock/4_carriage.md` (Rm about 1300), so no limit was lowered.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Gent-111 block at 600/408 N and secant 408 N are scaled from the 600 N solve (estimates), not FE as the amendment asked. Linear scaling is near-exact in this frictionless model with the same load faces, and the secant 600 N case governs. SEAR-BACKER must run the queued keys 29c80034f662362b / ae70b5653d1e934c / d29269c0baaea2d4.",
    "spring_grid.json: the coil-to-trigger-sweep filter (>= 0.2) rejects every row at today's approved pin D (0.172), so 'no point >= 1.5' is partly the pre-existing coil shortfall. Pin (-210.25, 12.25) with leg 9.2 gives worst 1.501, reach -50.0, coil 0.19 (better than today's on both), but moving pin D +0.25 in x would eat the 0.343 mm coil-to-backer clearance. The conclusion holds; the handoff should say why.",
    "S1 leg sweep to backer is 0.294 mm with the HSS flat (today 0.295) against the 0.3 rule: already short today, a rounding-level miss far below what the CNC holds, and taken conservatively through the bar's whole length.",
    "MidPlateV2 slot-edge bearing 1378 / 1186 MPa (not converged, sharp contact edge) against 7075's 460 is reported as asked and is about today's level (1210 / 912). SEAR-BACKER should re-run plate_stop_case on the new slot as the handoff plans.",
    "The handoff's wall row (slot to pin D hole 1.52, to outline 3.19) names no file; add the source in SEAR-BACKER.",
    "The HSS 2 x 4 strip's existence and fatigue strength are assumed (search result page not opened). SEAR-BACKER should source the part and its sigma_max (>= 825 MPa clears 0.85 at 408 N).",
    "SolidWorks checks are not applicable: no CAD opened or saved, no CAD files in the diff. The CAD edits move to SEAR-BACKER."
  ],
  "summary": "Verified the branch diff (no run2/ops/CLAUDE.md files touched), the HSS backer FE (923.6 MPa, 3-pass converged -0.1 %, equilibrium OK; hand beam estimate ~900-1000 MPa at the same y -0.55), the stop floor, cocking and clearance rows against their JSON files, and the steel allowables against lock section 4. Partial pass reported honestly as how far it gets and accepted by Gabriel (option a): PASS-WITH-NOTES."
}
```
