# Audit KNOB-EDGE #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T17:07:46+01:00, branch `run2/KNOB-EDGE`.

The knob hole stays as drawn. I found nothing in the work that would change that decision or produce a wrong part or number.

**Geometry**
- The saved `Tensioner.SLDPRT` hashes to the d088c57d value stored in `knob_edge.json`, which the script matched to the 12-26 record.
- The hole faces read off the STEP give the 10.1 mm bore and the 0.5 x 45 deg edges.

**Main result, recomputed from the stored fields**
- On the three meshes the edge peak is 216 / 254 / 290 MPa.
- The band 0.2 to 0.3 mm from the edge reads 223 then 220 MPa on the two finer meshes.
- The peak stress is compressive (about -390 MPa vertical, -110 MPa sideways), so judging it as a contact edge is right. The spec allows that.

**Clamp and fatigue by hand**
- 10 N·m with a nut factor of 0.16 on M8 gives 7.8 kN, matching the clamp solved.
- My Goodman check gives u 0.51, as recorded.
- The unsettled edge peak would still stay under the 0.85 target in fatigue, at about u 0.7.

**The older 13 650 N pull:** it came from a stiffer one-piece nut and washer with a larger overlap. That is consistent with the earlier results file.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The 'metal beside it is settled' statement holds only from 0.2 mm out. The 0.1 to 0.2 mm band still rises, 216 / 245 / 262 MPa on the three meshes (u 0.57 at most), so 220 MPa is the value at 0.2 to 0.3 mm, not the edge's strength figure. The recorded facts say this correctly."},
    {"severity": "info", "text": "'Highest value read anywhere at this clamp: 353 MPa' is true for the arm only. The 200 HV washer reads 380 MPa at its contact with the same edge in dry_s15 and dry_s07, against an assumed first yield of 384. The solver warning in dry_s07 points at it and the handoff does not mention it. HOLDER-PINHOLE already covered the washer with plasticity at a higher pull."},
    {"severity": "info", "text": "The 25 000-shot u of 0.51 uses the 0.3 mm mesh, as the handoff says. With the 290 MPa edge peak as the mean and the bound amplitude, a hand Goodman check gives about 0.7, still under 0.85."},
    {"severity": "info", "text": "In knob_edge_slice.json the 'highest_deeper_than_MPa' key measures distance from the nominal corner, along the surface too. The 353 MPa listed at 0.1 for the 0.2 round is a surface node at z 0, not metal 0.1 mm deep."}
  ],
  "summary": "Checked the CAD hash and hole faces, recomputed the edge peak, stress tensor and 0.2 to 0.3 mm band from the three stored field files, and hand-checked the clamp (10 N.m, K 0.16, M8 = 7.8 kN) and the Goodman u 0.51.\nThe peak is a compressive contact edge, the metal beside it is converged at 220 MPa (u 0.48), no zone is over 391 or 460 MPa, and 'stays as drawn' is supported: pass."
}
```
