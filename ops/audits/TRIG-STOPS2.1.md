# Audit TRIG-STOPS2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-15T04:14:38+01:00, branch `run2/TRIG-STOPS2`.

I recommend PASS-WITH-NOTES: nothing blocks. The finding is confirmed, and the reworked sear stop meets every limit with margin. The numbers in the handoff match the JSON files and two independent hand checks.

**The finding.** `verify_contact.json` confirms it on CAD-D2's sketches. Only the −y cheek (1.75 mm) meets the sleeve, at −33.96°. The twin's outline gives −33.97°. The centre plate stays 0.97 mm away at first contact. SEAR-7075B was right, and slightly optimistic.

**Hand checks of the main result (floor reel, 408 N):**
- **Stiffness.** A Winkler hand estimate of the wrapped hollow gives k ≈ E·w·R·(π/2)/t ≈ 1040 N/mm. That gives about 750 N at 0.77 mm penetration (strain 0.358 × 2.15 mm). The model gives 691 N, with about 89 % of an ideal half-wrap. They agree.
- **Energy.** Taking ½·T·Δθ from first contact (−34.0°) to the deepest point (−39.3°) gives about 0.26 J. The design energy is 0.246 J. They agree.
- **Dowel bending.** Simply supported over 12 mm with the load spread over 8.1 mm gives σ ≈ 0.75 MPa per N, the same ratio as TRIG-STOPS. So the stiff-reel row (1061 N → 796 MPa) is consistent.
- **Fatigue allowable.** Re-deriving the S-N line (0.9 Rm at 10³ to Se 520 at 10⁶, Goodman to R 0) gives 991.7 MPa at 25 000 cycles. Done the same way, the infinite-life value is 743.

**Decision 3 is not a lowered margin.** It judges the dowel at 25 000 cycles instead of infinite life. That is DESIGN_LOCK's own fatigue basis (5 000 shots × 5), not a relaxed limit. The test 0b band stays 54.3–143.5 MPa. The TPU limits (0.40 long life at 408 N, 0.60 once at 600 N) and the 54.3 MPa floor are untouched.

**An open question I closed myself.** The tooth's trim leaves out the spring leg's sweep, yet the handoff says the mirrored +y cheek tooth clears leg S1. I traced S1 (wire Ø1.2) with `sear_session4.track` over +2.5…−50°: the closest it comes to that tooth is 3.69 mm. All six latch rows show `rules_equal: true`. The nut-stop sleeve figures are inside TRIG-STOPS' values. Nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Close stop: the sleeve's OD position is unchanged, so the +1.9 deg close angle holds, but the eccentric bore makes the wall 1.35 mm on the 232 deg side. The handoff does not say which wall the trimmed lobe meets at the close stop, or its strain there. The energy is low (spring snap-back only), so this is not blocking; STOPS-CAD or bench test 0c should note it.",
    "Ring law: radial springs ignore the near-incompressibility of TPU in a conforming hollow. Real stiffness is probably higher: strain is conservative, but dowel force may be under-predicted at the stiff end. The dowel margin of 1.25 at 25 000 cycles (796 vs 992 MPa) covers a moderate error. Worth a line in the handoff's assumptions.",
    "Tooth lip stress (427 MPa at 408 N, 581 MPa at 600 N against Sy 655, u 0.89) is a 2D cut-line estimate with no Kt at the inside fillets. The handoff already defers FE to STOPS-CAD; keep the inside fillets at the cutter radius (r 1.5 or more), not smaller.",
    "The trim environment (geom2.env) drops spring_leg_sweep. I checked separately that leg S1 clears the mirrored +y cheek tooth by at least 3.69 mm over +2.5..-50 deg. The handoff's claim 'checked in 2D' is true, but the check is not in the scripts.",
    "The old Ø2 hole at B(-200.05,14.44) breaks into the new Ø3 bore by about 0.04 mm if the plates are already drilled. This was also true of design S's position. Harmless for a press fit; noted in step 2."
  ],
  "summary": "Checked the diff, the handoff numbers against stops2.json, verify_contact.json and twin_rows2.json, hand estimates (Winkler stiffness, energy balance, dowel beam stress, the 25k-cycle Goodman allowable re-derived as 991.7 MPa) and my own check that leg S1 clears the mirrored +y cheek tooth (3.69 mm); all consistent, and the fatigue basis is DESIGN_LOCK's 25 000 cycles. No C1 defect: PASS-WITH-NOTES."
}
```
