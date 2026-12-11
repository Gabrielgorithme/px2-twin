# Audit LIMB-CROWN #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T20:40:33+01:00, branch `run2/LIMB-CROWN`.

I'm passing LIMB-CROWN with notes: nothing I found blocks it. The full-draw squeeze under the drawn rocker crown is −0.750 % against the 0.77 % limit, and the shear limit holds with a wide margin.

**Geometry**
- **The saved part matches the record.** I opened `CylLimbRetainerStock` read-only in SolidWorks. Sketch4 reads R 10, R 140, R 15 and R 0.6, with junctions at 2.0° and 176.3° (that is, 3.7°) and the 20° side lines unchanged.
- **I recomputed the arc chain by hand.** Every arc is tangent to the next, and the centres, the 2.0° / 3.7° / 5.938° junctions and the y ±5.610 side-line end all match `docs/cad/LIMB-CROWN.md`. The apex stays at 4.85 above the post axis, so the crown squeeze and the root preload are unchanged.
- **Rebuild and mates are clean.** Fillet2 is gone, there are 0 rebuild errors on all three parts, and none are unsaved. The masses (12.378 / 9.874 / 11.056 g) match the change log, and the PX2 assembly reports no errors. The assembly has unsaved changes, but not from me: I saved nothing.
- **Backup and exports are in place.** The backup zip is dated 18:35, before the 19:25 part saves, and the STEP files and the snapshot are there.

**Numbers**
- **Where the stated figures sit.** They match `summary.json` and `results.json`: −0.750 % at full draw, −0.777 % at the rear stop (WARN), and −0.7524 % on the doubled mesh, so the result is converged. The tangent is 3.08° against a smooth-crown end of 5.94°, which leaves 2.86° spare. The regenerated `root_*.json` files carry the drawn crown and the PASS / WARN verdicts.
- **Hand checks:**
  - The contact share of the squeeze, 0.0048 %/MPa × 16.1 MPa, gives 0.077 %, as stated.
  - The bending share (−0.674 %) mirrors the tension face (+0.685 %), which is consistent.
  - From the 18 MPa peak pressure on the 25 mm flat, the line contact width works out to about 1.56 mm, against 1.6 mm in the FE.
  - The cushion overlap is 2.85 − 2.00 = 0.85 mm, as claimed.
- **Nothing was weakened or touched that shouldn't be.** No test files changed. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. The `geo` change in `root2d.py` keeps the existing `"cad"` and `"r40"` callers working.

**Notes (none change a verdict)**
1. **The 10.2 MPa full-draw shear is not under the crown.** Its location is s ≈ −41, at the rear holder. The real crown-contact shear at full draw is lower, so the ≤ 15 MPa claim still holds and is conservative. The recorded fact should say "field maximum, at the rear holder".
2. **The machining note's "0.07 mm drop over ±4.5 mm" doesn't match the drawn arcs.** The R 140 runs from 4.844 to 4.637 above the axis, a 0.21 mm drop from the R 10 junction. The arc's own sag is about 0.015 mm.
3. **The margin is thin: 1.027 at full draw.** It holds across the material range, E 40, the finer mesh and the preloaded cushion, but the surface finish should be checked against the profile when it's made.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 'interlaminar shear under the rocker crown contact ... 10.2 MPa at full draw': summary.json tau_at for full/rear_stop (all crowns) is s ~ -41, the rear holder, not the crown; the crown-contact shear at full draw is lower, so the <= 15 MPa claim holds and is conservative. Reword as 'field maximum (rear holder) 10.2 MPa; crown contact max 11.6 MPa at brace on the R 10 nose'.",
    "docs/cad/LIMB-CROWN.md: 'R 140 face nearly flat (0.07 mm drop over +-4.5 mm)' does not match the drawn arcs: the drop from the R 10 junction to the R 140 end is 0.21 mm (x 4.844 -> 4.637); the arc's own sag is about 0.015 mm. Wording only; the toolpath follows the CAD anyway.",
    "The full-draw compression margin is 1.027 (-0.750 vs 0.77 %): converged and stable over material, E 40, mesh x2 and the cushion, but thin. Check the profile against the CAD after machining (no visible flat or ridge), as the handoff already asks."
  ],
  "summary": "Checked the SolidWorks parts read-only (Sketch4 dims R10/R140/R15/R0.6 and 2.0/176.3 deg, Fillet2 gone, 0 rebuild errors, masses match, assembly reports no errors), the backup and snapshot, and the diff. Recomputed the arc tangency and centres, the half-plane contact term (0.077 %), the Hertz contact width (~1.56 vs 1.6 mm) and the cushion overlap, and confirmed every stated figure in summary/results.json, including the mesh x2 convergence (-0.7524 %). Pass with notes: the 10.2 MPa full-draw shear is at the rear holder, not the crown (conservative), plus a doc wording slip."
}
```
