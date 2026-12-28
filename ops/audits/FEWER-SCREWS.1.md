# Audit FEWER-SCREWS #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T19:28:56+01:00, branch `run2/FEWER-SCREWS`.

The front limb holder work holds up, and nothing I found blocks the merge. Three results depend on assumed cushion stiffness or stay over yield, so I list them as follow-ups.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Bolt hold bracket, ear corner (5052, yield 193): in the worst dry fire (280 N) it stays over yield with two screws, 224 MPa (u 1.16) off the corner and 563 MPa in the corner that is modelled sharp. Today it is 238 / 607 MPa. Real limit row 28 is one dry fire with no yield. BOW-EDITS-CAD or a small task should fix the ear by geometry (real bend radius in the model, wider or thicker ear) before the bracket is cut again. The change to two screws does not cause this and helps slightly."},
    {"severity": "follow_up", "text": "Lever's middle arm, neck beside the rear pin at (-38.8, 8.0): 592 MPa against 460 (u 1.29) when the lever snaps back at 2708 N (upper bound), the same with one or two tie screws, one mesh density. Try widening the neck in the same CAD pass that removes the front screw, then solve it at two densities. LEVER-RING listed only the hole edges as over yield."},
    {"severity": "follow_up", "text": "Measure the cushion's push at a known squeeze on one printed cushion before cutting the new front holder. The result depends on it: today's holder is u 0.81 away from corners and 1.32 at the hole edge at about 320 N, and 1.08 / 1.63 at 416 N. The new holder's u 0.82 to 0.84 holds only up to about 765 N per cushion."},
    {"severity": "info", "text": "Handoff, 'Holder in the shot and dry fire': '5 of 67 instants, bound 1.37 mm (medium)' is mislabelled. In cushion_gap.json those figures belong to the 26 MPa strip cushion, which is the soft one. At the medium one (50 MPa), 10 of 67 dry-fire instants are unsolved with a bound of 0.97 mm. At 100 MPa, loads.json has 26 of 67 dry-fire instants, 11 of 67 shot instants and full draw itself unsolved, with a force bound of 448 N, below the 617 N at rest. The correction makes the medium case milder and changes no verdict."},
    {"severity": "info", "text": "The cushion in front.py is stiffer than the strip model it is matched to. From the cached solves I get 414 to 486 N/mm at E 26 against about 355 N/mm for the strip's 50 MPa, and 774 to 870 N/mm at E 52. The docstring's comparison value 'stiff_N' is not in front_results.json. The pushes are therefore on the high side, which is conservative for the new holder. Today's holder stays over yield at the hole edge either way."},
    {"severity": "info", "text": "New holder fatigue u 0.50 is Goodman with the mean stress held fixed. With mean and swing growing together, the same 288 to 379 MPa gives about 0.82, still under 0.85. State the convention if the number is reused."},
    {"severity": "info", "text": "The one-screw front holder was solved with 3.0 mm arms and the present cushion, not the final 2.7 mm arms and taller cushion, so u 1.04 against 0.82 is not like for like. The 'keep two' verdict rests on the missing second hold, which is enough under the spec."}
  ],
  "summary": "Checked the result files against the handoff and facts. The holder drawn in the model equals the CAD export (2340.043 mm3, common volume identical). Hand bending gives about 390 MPa today and 285 MPa in the new arms before stress concentration, in line with the FE 440 and 345; the edit script's 2816 mm3 and the pin's shear also check. Cushion stiffness was re-derived from the cached solves.\nToday's holder is solved in contact at two densities (424 / 440 MPa, over yield), all four joints have a yes or no with numbers, a picture and a script, and no CAD, test or protected file was changed. Pass with notes."
}
```
