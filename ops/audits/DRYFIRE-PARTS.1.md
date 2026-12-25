# Audit DRYFIRE-PARTS #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T01:13:34+01:00, branch `run2/DRYFIRE-PARTS`.

I found no blocking defects. The s9 shape meets the 0.85 target at the settled load on every spot I checked, so this passes with notes.

- **Peaks re-read from cache:** the s9 solve gives 363, 363, 361, 348 and 326 MPa for the arm's root, rim, slot, pocket corner and rear corner. No unlisted spot on the Tensioner is above those. The applied load reads 5168 N, 2.3 % high, so the stresses are slightly on the safe side.
- **Arm's front edge at the root:** this ties for the worst spot and has only one contact density. The contact solve reads 363 MPa against 270 in the linear model.
    - The contact field there is smooth, with neighbouring nodes at 361, 359, 355 and 349 MPa.
    - The same geometry moves only 2.3 % in the linear model from 0.8 to 0.25 mm mesh. Adding that 2.3 % gives about 371 MPa, still under 391.
- **Shape files:** the mesh volume of the solved s9 is 31,140 mm³, against 31,084 mm³ in `export.json`. The STEP's box also matches the shape.
- **Hand checks:** the button gap, eye strengths, break-test loads and cable lengthening (half of pi x 2.5 = 3.9 mm) all work out.
- **Empty 1.6 mm hole:** the bracket's three screws sit elsewhere, at (-221.15, 0) and (-212.49, ±5), so they don't use it.
- **Protected files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "DRYFIRE-PARTS-CAD: before leaving out the Tensioner's 1.6 mm hole at B(-205.49, 0), find out what it was for (Sketch14 D1 = 1.6; the docstring in tens.py calls it an M2 hole). The BoltHoldBracket's three screws are elsewhere, at (-221.15, 0) and (-212.49, +-5). If the hole must stay, its edge reads u 0.89 at 5050 N and 0.97 at 5350 N, over the 0.85 target, so the shape would need another change there."},
    {"severity": "follow_up", "text": "DRYFIRE-PARTS-CAD: when the drawn part is re-solved from its CAD export, mesh the arm's front edge at the root (-190.9, 22.2, 18.1) at about 0.25 mm in the contact model. It ties for the worst spot (363 MPa, u 0.79) but has one contact density only (0.45 mm in s8, s8_5350 and s9), and the linear model used as its mesh check reads 26 % lower (270 MPa). The audit found the contact field smooth there and the linear mesh change 2.3 %, so a pass is expected."},
    {"severity": "info", "text": "The established fact for s9 says 'two densities'. s9 itself is solved once: the second meshes are s8 (same shape plus the hole) and s7_fine (older root edge and pocket corner), and the arm's root edge has one contact density. The handoff's table says this correctly; the recorded fact should say 'two densities except the arm's root edge'."},
    {"severity": "info", "text": "README 6, knob that gives at 4000 N: the 4030 N and eye u 0.84 are at the knob end. slip.json gives 4208 N at the cam end, which is u 0.88 on the same 4777 N strength. This matters only if the idea is taken up."},
    {"severity": "info", "text": "5350 N was solved on s8 at one density, not on two meshes as the spec's 'Done when' asks. The frozen acceptance covers the settled load only, and the 5350 N result (u 0.84 away from the hole) is labelled one density."}
  ],
  "summary": "Re-read the cached s9, s8 and linear fields (peaks, smoothness and mesh trend at the arm's root, load balance), compared solved and exported volumes, and hand-checked button gap, eye strengths, break-test loads and cable length; clamp and 5350 N claims match their files.\nTensioner 0.79, knob 0.78 and screw 0.37 hold the 0.85 target at 5050 N, the clamp cap's easy ways are shown not to reach 0.1 %, no protected file or test changed: pass with two follow-ups for the CAD task."
}
```
