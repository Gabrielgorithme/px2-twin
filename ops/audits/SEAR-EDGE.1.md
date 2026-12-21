# Audit SEAR-EDGE #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T03:15:31+01:00, branch `run2/SEAR-EDGE`.

I'm passing SEAR-EDGE with notes: no C1 blockers. The rounded Sear is in Gabriel's CAD as claimed, and the FE numbers check out by hand.

**CAD (checked in SolidWorks myself, read-only, closed without saving)**
- `Components/Sear.SLDPRT` hashes to `adea466f…`, the same as the inventory diff, so my check changed nothing.
- After a forced rebuild, "What's Wrong" is empty and the last four features are the four R0.75 layer-step fillets, all with error code 0.
- Volume reads 952.420 mm3, the builder's figure.
- The backup zip hashes to `88d5f88b…`, the value in `backup.json`, and the inventory shows only the Sear changed.
- Hand check on the volume: 28 rounds at R0.75 each add about 0.121 mm2 of cross-section, so the +4.89 mm3 means about 1.45 mm of edge per step. That fits a small part with narrow ledges.

**The decision to skip the outline merge (Decision 1)**
- The geometry holds: a concave round on a ledge narrower than its radius runs out onto the next wall at an open angle and only adds material. Nothing gets thinner and no bearing face is cut back.
- No margin is lowered, so it is a valid section 0 rethink of the coordinator's option (a), and less disruptive than (a).
- The S1 spring leg (Ø1.4 wire centred at y 4.375, round topping out at y 4.25) clears the round by about 0.011 mm by my estimate. The CAD boolean also shows 0 mm3.

**FE (`latched.json`)**
- The loads and model are the ones FE-SEAR-1219 already passed (N_ns 1040.5 N, N_st 417.5 N, cosine bearings). Equilibrium error is 0.00003 % and there are no warnings.
- All 22 spots change by -0.32 % to +1.20 % from the h 0.1 mesh to the h 0.05 mesh, well inside the 5 % rule.
- The whole-body peak is 275.2 MPa on the h 0.1 mesh and 275.0 on the h 0.05 mesh, so it has converged. None of the top 10 local peaks is still rising.
- The ratings recompute correctly: 275/460 = 0.598 static and 275 × 0.68 / 369.8 = 0.506 fatigue.
- The builder's Peterson hand check on the nose-dowel lug (83 MPa net section, Kt 3–3.3, so 248–273 MPa) brackets the FE's 270 MPa.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "swing_interference.json holds only empty per-pose dicts (no 0-deg/latched pose, no list of bodies checked), and neither the boolean script nor the 0.411 mm3 SearSpring validation run is committed. The 0 mm3 claim is plausible but cannot be reproduced from the branch; commit the script next time.",
    "Stage C needed 10.65 GB on Winder. That is acceptable on Winder, but such a run must never fall back to the local PC (3 GB per-script cap).",
    "The 'former steps 62.6-229.1 MPa' fact leaves out the step spot B(-190.22, 15.83) at 267.8 MPa; the handoff explains its peak sits on the nose-dowel bore, so it is a wording gap only.",
    "SEAR-CAD's F3 estimate (u 0.87) was computed with a different method and load (25k cycles, roughly 517 N in nearby rows), so 'superseded' by the FE u_f 0.497 / 0.745 with fretting compares different bases. Both sit below 0.85, so this changes nothing.",
    "The S1 wire clears the +y lug-flank round by about 0.01 mm in my hand section (wire tangent to the wall at y 4.375, round top at y 4.25). That is below shop tolerance; CAD-RESYNC-1220 should confirm the spring seat on the rounded mesh.",
    "Twelve flat_mill_check FAILs after the edit: 11 are the R0.75 rounds themselves; the twelfth is a kink under 0.05 mm where the cheek and centre outlines already cross. The handoff notes both, and neither needs work."
  ],
  "summary": "Verified in SolidWorks (read-only): the Sear SHA matches, 0 rebuild errors, 4 fillet features, 952.420 mm3; the backup zip SHA, the inventory diff and the cad_sync refusal files are all present. FE: same load case as FE-SEAR-1219, all 22 spots and the 275 MPa whole-body peak converged (<= 1.2 %), u 0.598 / 0.506 recomputed, nose-dowel bore within the Peterson hand band; Decision 1 is backed by geometry and lowers no margin. PASS-WITH-NOTES."
}
```
