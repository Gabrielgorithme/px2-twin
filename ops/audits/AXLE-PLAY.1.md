# Audit AXLE-PLAY #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T14:31:08+01:00, branch `run2/AXLE-PLAY`.

AXLE-PLAY passes with notes. I found no blocker: the axle at 26.3 ±0.1 and the 0.10 pocket opening both hold up on the checks I ran.

- **Rerun:** the final case came back exactly, at 1459.5 MPa and 0.25 mm in a dry fire. The handoff's 0.44 mm worst pair at 26.2 and 4750 N also came back.
- **Joint direction:** I turned the pocket's turn curve round to test for a sign error. It moves the distance by 0.01 mm at most and the stress by about 3 %.
- **Bore depth:** both one-piece clamp solids still have the 8.5 mm bore, so the 26.2 mm room between the floors is right.
- **Hand estimate:** static bending comes to about 385 MPa for the shot (415 in the model) and 1210 MPa for the dry fire (1460 with the dynamics). Both are plausible.
- **Lighter clamp:** its mass, balance point and inertia are consistent with the metal removed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "BOW-EDITS-CAD / bench sheet: with the 26.3 axle, keep the axle-to-bore radial clearance near 0.025 mm and avoid 0.04, and cut towards 26.3-26.4 rather than 26.2. Auditor's rerun with a loose bore (0.04) and a bed half as stiff: on AXLE-BEND's dry-fire load the clamp reaches 0.41 of 0.40 mm at the nominal 26.3, so it just touches (1631 MPa). The handoff quotes 0.38 for that pair, on the lighter load only. At 26.2 and 4750 N, clearance 0.04 alone gives 0.36, so 0.04 is left. One accidental dry fire only; the shot keeps a wide margin."},
    {"severity": "follow_up", "text": "The strength row 'Axle pin / bending between the limbs' in px2_twin/effort/rows.json still uses 1696.2 MPa (limb held without play). With the limb's real play, today's bow gives 1902 MPa (u 0.60) on the same load; the one-piece clamp with the opened pocket and a 26.3 axle gives 1652 (u 0.52). Update the row's value and source to docs/axle_play/results.json when BOW-EDITS-CAD draws the new clamp and axle. Still well under 0.85."},
    {"severity": "info", "text": "The Status line calls 63.9 (shot) and 96.8 MPa (dry fire) 'the pocket stresses'. In press.json these are the isotropic 37 GPa, friction 0.15 reference cases made for the CalculiX comparison. The values judged against the limb's limits are LIMB-PRESS's 48.0 and 76.5 MPa (fine grid, no friction)."},
    {"severity": "info", "text": "The worst-pair figure at 26.2 and 4750 N (0.44) is not stored in results.json; the auditor's rerun gives 0.44, so the claim is right."},
    {"severity": "info", "text": "The CalculiX cross-check (spec step 4) is not done. It is split off as AXLE-PRESS-CHECK, which is in main's queue and is a dependency of BOW-EDITS-CAD. Making the pocket turn 25 % more moves the clamp's distance by only 0.01 mm, so the axle length does not depend on it."}
  ],
  "summary": "Checked the diff, load and sign conventions, results.json against the handoff table and the 8.5 mm bore depth in the new clamp solids; reran the final case (1459.5 MPa, 0.25 mm, exact), the worst pairs and a reversed pocket curve (0.01 mm, about 3 %), and hand-checked bending (static about 385 MPa shot, 1210 dry fire) and the lighter clamp's inertia.\nAxle 26.3 +-0.1 and opening 0.10 are supported: shot u 0.44-0.64, dry fire u 0.46-0.52, limb strain 0.753 % of 0.77 %. Pass with notes."
}
```
