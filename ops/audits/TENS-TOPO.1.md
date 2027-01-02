# Audit TENS-TOPO #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T08:16:46+01:00, branch `run2/TENS-TOPO`.

TENS-TOPO passes. I found no blocker, and every number I re-derived agrees with what the builder wants recorded.

- **Geometry:** `Tensioner_final.step` is one closed solid of about 18 360 mm³ (51.6 g). It matches the approved `bridge` shape within 0.02 mm everywhere except the two flared knob holes.
- **Strength:** I re-read the three saved solves and got the same 403 / 416 / 417 MPa at the knob hole's edge. That is 0.91 of yield, and scaling to the 5350 N band top gives 442 MPa, or 0.96.
- **Corner at the mount:** the ringing rows support 0.831 / 0.861, and 0.90 with frequencies 3 % off.
- **Gabriel's yes:** his acceptance of the 0.91 spot is recorded on `main` in `run2/lock/2_build.md`.
- **Scope:** the branch changes only files under `docs/`. No test, CAD file, twin file or protected file is touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Knob hole's upper edge on the final bar: solve `judge tip` once at 5350 N with the least favourable knob size and spigot play. Why: u 0.96 at the band top is scaled, not solved, and every tip solve uses one knob and one fit (K.case('P')), while knob_b/README.md shows more play shifts load (the knob itself goes from 0.80 to 0.91 between 0.02 and 0.03 play). Only about 4 % is left before yield, the real limit. Where: docs/tens_topo/judge.py tip, before the bar is milled."},
    {"severity": "follow_up", "text": "Knob screw on the new bar: redo its shot fatigue and nominal dry-fire check. In the same tip model its dry-fire stress is about a third higher than on today's bar (element average 531 against 397 MPa, highest node 788 against 588, limit 940). KNOB-B-MESH's screw figures (fatigue u 0.12, dry fire 0.42) were made on today's bar. Scaled by a third they still pass, so this is a confirmation."},
    {"severity": "info", "text": "The handoff's 'Screw 531 of 940 MPa' is an element average on the 0.3 mm mesh, and it does not say so. The highest node is 788 / 766 / 775 MPa on the three meshes, u 0.81 to 0.84, still under 0.85 at 5050 N. The figure is not stored in judge.json."},
    {"severity": "info", "text": "The three-mesh rows for the hole's edge are stored as 'bridge~r6h2.5@bridge', a flare drawn on the bridge solid, not as 'final'. I compared the two STEP files: within 0.02 mm away from the holes (99.9 % within 0.008), so the figure applies to the final file."},
    {"severity": "info", "text": "The bar is 14.99 mm tall, which leaves nothing to skim in 15 mm stock. The TENS-BAR-CAD spec on main already asks for the stock thickness to be named, with Gabriel's yes before buying."},
    {"severity": "info", "text": "gaps.json for bridge lists the bolt holder at -0.03 mm (today 0.00) where it sits on the bar, at (-211.4, 9.9, 23.0). This is below machining precision; check the seat is flat there during TENS-BAR-CAD."}
  ],
  "summary": "Checked the diff, acceptance lines and recorded facts; re-measured the final STEP (one closed solid, about 18 360 mm3, 51.6 g, equal to the approved shape outside the flares) and re-read the saved solves (403/416/417 MPa, u 0.91; 0.96 scaled to 5350 N; corner 0.831/0.861). Gabriel's acceptance is on main and only docs/ changed.\nVerdict: PASS-WITH-NOTES, no blocker; two follow-ups, on knob fit at 5350 N and on the screw's higher load."
}
```
