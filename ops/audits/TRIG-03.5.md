# Audit TRIG-03 #5 — PASS-WITH-NOTES
Run 2, 2026-12-02T23:04:16+01:00, branch `run2/TRIG-03`.

Round 1 verdict on TRIG-03: **PASS-WITH-NOTES**. I found no blockers. The branch changes nothing under `ops/`, `run2/`, `CLAUDE.md` or `.gitattributes` compared with `main`. The latest commit deletes some `ops/reports` files, but those were added earlier on this same branch and never existed on `main`.

**Acceptance lines:**
- **Bond length (R9c):** passes. The bond needs 303.45 / (10 × 6.4) = 4.741 mm at the 600 N envelope load (1011.5 N, μ 0.30). The design has 4.9186 mm on the segment rule, 4.8686 mm at the worst chamfer and 4.9865 mm on the station rule. My hand calculation gives 9.64 and 9.74 MPa, matching the tables. The 517 N cases and Run 1's TRIG-12 reference loads also pass.
- **Shoulder bearing (R9b):** passes. The worst stack (0.44 − 0.08 − 0.13 − 0.02) leaves a 0.21 mm flat, so 303.45 / (6.4 × 0.21) = 225.8 MPa against the 250 MPa limit. A7n's F1 and F2 manufacturing fixes are kept.
- **Pivot bore:** stays at z 16.0. R11 is stated as old 1.703 / 1.559 mm and new 1.127 mm. The design lock allows relaxing R11 for this task.
- **Insert:** ground from pre-hardened stock, no heat treatment, epoxy-only retention as Gabriel decided.
- **Handoff:** the nut, sear, trigger halves and insert are given as lines and arcs in frame B, with materials. The insert's thickness, tip and length agree with the coordinates.

**My own checks:**
- **FE convergence:** the deciding number is the tip stress at 517 N: 758.3 MPa against a 763.5 MPa limit. It sits on the catch face, where the mesh size is fixed at 0.02 mm whatever the "converged 0.001 mm" root mesh is. I halved the face mesh to 0.01 mm on the worst case: the stress dropped from 843.2 to 836.9 MPa/kN (and from 840.3 to 833.9 with the stiff shoulder). The reported figure is therefore converged and slightly on the safe side.
- **Bore ligament:** I ran a beam cut through the committed nut outlines. The thin 1.127 mm ligament does carry bending from the sear load, in compression: about −152 MPa nominal at the 600 N envelope, against −124 MPa for the baseline and A7n. That stays well under 7075's 503 MPa yield even with a stress raiser at the hole of 2 to 3.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "R11 ligament hand check (trig03_final.py geometry_and_r11) loads the 1.127 mm wall with the 303 N drag only. That wall is on the sear-load bending path. Auditor beam cut through the committed nut outlines: about -152 MPa nominal (compression) at 600 N env, vs -124 MPa for v3b16 and A7n. It is safe against Sy 503, but 'sear bore loads are carried by the thick lug, not this corner' overstates it. TRIG-CHK2 (thin sections) should check this ligament by FE.",
    "'Converged h=0.001' is the root mesh. The governing tip_away_intact stress sits on the catch face, where the mesh is capped at 0.02. Auditor halved the face mesh to 0.01 on the governing combos: 843.2->836.9 and 840.3->833.9 MPa/kN, falling, so 758.3 MPa is conservative. Worth recording, since the margin is 0.7%.",
    "R9c margin over the required 4.741 mm is 0.128 mm (2.7%) at the worst chamfer (4.8686). It is stated only as 'exceed 4.86 mm'. Write it out explicitly.",
    "In the bond-intact no_wedge FE the shoulder reaction reaches 349 N/kN, while R9b uses drag (mu*N = 300 N/kN). R9b follows the audited A7n method, but TRIG-CHK1 may want to look at it.",
    "Handoff section 4.3 omits the insert's inboard top edge-break segment, from (-188.1719, 13.8623) to (-188.2718, 13.8579). The spec arrays are complete; add that segment to the table.",
    "Insert stock is described as 'pre-hardened' at HRC 56-58 with Sut >= 2000 MPa (assumed). Common pre-hardened stock is much softer, and the 763.5 MPa tip-fatigue limit depends on that Sut. Confirm when the stock is sourced.",
    "The claim that the dry mu 0.30 interference of 0.038 mm is a simplify artifact was not independently reproduced. It affects only a case that already fails release on v3b16.",
    "The R11 nut-body distance is now 1.127 mm, below the former 1.5 mm rule. The handoff shows the change, but its table also lists the 1.573 mm pocket-wall figure as '>= 1.5'. Say plainly that the 1.5 mm rule is relaxed for the nut body."
  ],
  "summary": "Checked the diff (no protected paths changed vs main), recomputed R9c, R9b and the insert geometry by hand, halved the face mesh on the governing FE combo (stress falls, so the result is conservative), and ran a beam cut on the bore ligament (compression, about 150 MPa, below yield). Acceptance met; ligament reasoning and documentation gaps are recorded as notes."
}
```
