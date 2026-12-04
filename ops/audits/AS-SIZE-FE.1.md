# Audit AS-SIZE-FE #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T08:13:08+01:00, branch `run2/AS-SIZE-FE`.

I've finished the audit of AS-SIZE-FE. The verdict is **PASS-WITH-NOTES**: nothing found would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked myself:**
- **Diff scope:** the branch only adds files under `docs/as_size_fe/` and `docs/handoffs/AS-SIZE-FE.md`. Nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/` is touched, and no check was weakened.
- **CableKnob geometry:** the profile in the CAD STL matches the FE model: R7.5 × 4, groove R1.5 about (7.5, 2.0), countersink from R3.2 at z 0.9 to R6.3 at z 4.0. I computed the thin lip by hand: (7.5 − 2.0 − 2.3)/√2 − 1.5 = 0.763 mm, at (6.44, 3.06), inside the groove arc. That confirms the 0.76 mm.
- **Knob physics:** the model is a half model, symmetric about y = 0. The force balance closes: 500 N in x, and the wing reaction matches the head's push down. A rough hoop estimate under preload gives about 46 MPa per kN against the FE's 33, so the same order. Convergence is as claimed: 97.1 → 111.7 → 115.3 (+3.2 %); preload 33.0 → 33.2 → 33.1.
- **Recorded facts against `report.json`:** they match. The 8 kN combination is 357.6 MPa (margin 0.77). The 7075 margins are 2.23 / 1.75 / 1.41. The clamp corner is 347.5 MPa (1.45, or 1.11 with the load on the upper half), the plate 176.8 and the tab root 258.0. The 358 MPa is the von Mises of the combined stresses, not 211 + 265 added, which is correct.
- **Clamp load split:** each LimbClamp takes half of the both-limb load. AS-SIZE's own formula gives 0.231 × 0.306 × 1985 = 140.3 MPa, as quoted.
- **M6 hand row:** I re-derived it. Z = 10.68 mm³, A = 17.89 mm², preload stress 249 MPa, bending 428 MPa, shear 136 MPa, von Mises 717 MPa, margin 1.31. It matches.
- **Cam roots:** 541 / 1.8298 ≈ 296 and 512 / 0.8485 ≈ 603 MPa per kN agree with the CAD-A R0.2 FE coefficients, so the scaling holds. The part failures (6061 knob at normal tightening, cam H1 boss 0.93, cam post 0.98) are stated plainly at the top, with fix directions and a follow-up list.

None of the notes below changes a verdict or what gets built:

1. **Memory limit:** the clamp L2 run peaked at 4.42 GB, above the acceptance line's "about 3 GB". The handoff says so openly; the result is unaffected.
2. **M6 screw wedge load:** the knob FE shows the cone pushing about 1.15 kN up per kN of side load. The hand check leaves out the extra screw tension this causes. Only a fraction reaches the screw (roughly 0.3 × 2.1 kN), so the 5 kN margins drop about 3–4 %; the follow-up should look at it.
3. **"Joint slips at any reachable preload" is slightly overstated:** an M6 10.9 can reach about 14 kN. What actually limits the preload is the knob lip (276/33 ≈ 8.4 kN for 6061). This doesn't change the 3–5 kN recommendation.
4. **Fatigue was not revisited.** AS-SIZE's 10⁵-shot clamp margin of 4.41 was based on 99 MPa. Rescaled to the FE corner it is about 1.8, so it still passes. The 7075 knob lip under preload plus cable (my rough Goodman estimate: about 1.2–1.45 at 3–5 kN) should go into the KNOB-7075 follow-up's checks.
5. **Points left out of the margins:** the knob's countersink lower contact edge (426–465 MPa at 5 kN, not converged, mainly compressive) and the clamp's sharp blind-end corner (+4.6 to +6.3 % per halving) are model artefacts. Excluding them is reasonable for static yield; the ≥ 0.2 mm corner radius suggested for the clamp is worth doing.
6. **Reproducibility:** `clamp_fe.py` reads the STEP from `scratch/` (copied from OneDrive, not committed). Naming the source path and export date is fine, but a re-run needs that copy step.
7. **Labels:** the knob combination is labelled "dry fire EA 271" (Ts 1701 N) while the table says EA 266 (Ts 1699.6 N). The difference is negligible.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance 'no FE run above about 3 GB' is not met: clamp L2 peaked at 4.42 GB. Disclosed in the handoff; the result is unaffected, so not blocking.",
    "M6 hand check leaves out the wedge tension from the countersunk cone (knob FE: head pushes ~1.15 kN in z per kN of side load). Only a joint-stiffness fraction (~0.3) reaches the screw, so the margins drop ~3-4 % (1.31 -> ~1.27 at 5 kN); KNOB-7075 should include it.",
    "'Joint slips at any reachable preload' is overstated: an M6 10.9 can reach ~14 kN. What limits it is the knob lip (276/33 ~ 8.4 kN in 6061). The 3-5 kN recommendation and the slip-based check stand.",
    "Fatigue was not revisited: AS-SIZE's clamp 10^5-shot margin 4.41 used 99 MPa. Rescaled to the FE corner it is ~1.8 (still passes). The 7075 knob lip under preload + cable (rough Goodman ~1.2-1.45 at 3-5 kN) should be added to the KNOB-7075 checks.",
    "The knob's countersink lower contact edge (426-465 MPa at 5 kN, grows with refinement) and the clamp's sharp blind-end corner (+4.6/+6.3 % per halving) are treated as artefacts or near-singular. Fine for static yield; the >= R0.2 corner advice for CAD-B is worth acting on.",
    "clamp_fe.py reads scratch/as_size_fe/LimbClamp.step, copied from OneDrive and not committed; a re-run needs that copy step.",
    "Knob combinations are labelled 'dry fire EA 271' (Ts 1701 N) while the table says EA 266 (1699.6 N); negligible."
  ],
  "summary": "Re-derived the CableKnob lip (0.763 mm) from the CAD STL, checked the FE force balance, convergence and combinations in report.json, re-derived the M6 and clamp/AS-SIZE values by hand, and confirmed the cam R0.2 scaling. Every recorded fact matches its file and no protected path or test was touched. PASS-WITH-NOTES (memory overrun disclosed; M6 wedge tension and fatigue left for the follow-up)."
}
```
