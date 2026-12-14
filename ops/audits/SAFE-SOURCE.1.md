# Audit SAFE-SOURCE #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T16:31:53+01:00, branch `run2/SAFE-SOURCE`.

I've finished the review. I re-ran the builder's script, checked the yank load by hand, and opened Gabriel's SolidWorks part read-only. My verdict is **PASS-WITH-NOTES**: nothing blocks.

**Numbers reproduced**
- Running `docs/safe_source/safe_source.py` again produced `safe_source.json` exactly as committed.
- Safe-stop margin to the trigger break: 0.853° at sleeve OD 4.000, 0.645° at 3.980.
- At the 150 N yank the bolt force is 735 N. Stresses: sleeve S2 302 MPa, neck 133 MPa, TriggerLeft bearing 73.5 MPa, MidPlateV2 bearing 134 MPa.
- Detent push 9.0 N, wire at 0.60 of its tensile strength.

**Hand check of the yank**
- With the load centred at y 4.0 and the first support at 6.5, the bending moment is 735 × 2.5 ≈ 1840 N·mm. That gives 324 MPa on S2 with the rod inside, and the beam model gives 1837 N·mm.
- The plates stack continuously from y 5.5 to 12.5: MidPlateV2 2 mm, MidPlate2 3 mm, OutPlateV2 2 mm. In Safe, the joint between sleeves S1 and S2 sits at y 9.1, inside MidPlate2's hole. So S2 is held by its own length in the hole (about 207 MPa). The joint itself carries almost no moment, and blocking the trigger never depends on the rod.
- The beam model treats the stack as one continuous section across that joint. That would be wrong if the joint were outside a hole. Here it isn't, so 302 MPa is a conservative figure.

**Safe margin against the limits**
- The real requirement is TRIG-HW's ≥ 0.64° (F2 in the SAFE-NEW handoff). SAFE-NEW's 0.89° was a result above that limit, and the spec allows a different value with a reason. The handoff gives one: a tube has a diameter tolerance, a ground pin did not.
- So the limit is not lowered: any S1 or S2 sleeve under OD 3.98 is rejected.

**CAD, backup, twin and shopping list**
- **Backup zip:** intact (220 files). It was written at 15:29, before the 15:41 save. Its copies of SafetyBolt and `A. Slider` match the pre-edit hashes.
- **Assembly:** `A. Slider` on disk is unchanged since 12-12.
- **SafetyBolt part:** 0 rebuild errors, What's Wrong empty, neck radius 0.75 (Ø2.5), shoulder angles D10/D11 at 90°, volume 310.61 mm³.
- **Twin reference:** `reference.json` shows the new material, mass and neck radius for SafetyBolt.
- **Shopping list:** P25 is gone from the CSV, P05 is back in order B, and the totals add up: 119.49 € and 196.74 €.

**Notes (none block)**
1. **Thin safe margin.** At OD 3.98 the margin is 0.645° against the 0.64° limit, and it drops about 0.10° per 0.01 mm of undersize. The 3.98–4.00 check on S1 and S2 must stay mandatory and be measured with a micrometer, not calipers. The tube's ±0.08 standard tolerance means a bought tube may have no sleeve that qualifies. The handoff should name a fallback, for example sorting several pieces, or E355+C or bright rod bought on measured OD.
2. **Sleeve joint location.** The S1/S2 joint is safe only because it sits inside MidPlate2's hole (y 7.5–10.5). The handoff should say so in one line, since the beam model assumes a continuous section there.
3. **Backup path.** The backup went to `OneDrive/PX2/_backups/PX2_backup_2026-12-14_SAFE-SOURCE_run2.zip`, not the `C:/PX2work/_archive/...` path the spec named. It checks out.
4. **Twin mesh.** The mesh still draws the old Ø2.6 neck, because the rebuild waits on the pending LeftCam acceptance. No simulation reads the bolt.
5. **Prices.** P28 (tube) and P29 (M2.5 rod) have no prices read, and the A2 yield of 210 MPa is the annealed value, which is conservative.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Safe margin at OD 3.98 is 0.645 deg vs TRIG-HW's 0.64 deg rule (SAFE-NEW F2) and drops about 0.10 deg per 0.01 mm: the S1/S2 3.98-4.00 check must stay mandatory and be measured with a micrometer. EN 10305-1 Ø4 tube is ±0.08, so a bought tube may contain no good sleeve: say in the handoff what to do then (sort several pieces, or E355+C / bright rod bought on measured OD).",
    "The beam model treats the S1/S2 joint as continuous (tube + rod). It is fine only because the joint (y 9.1 in Safe) sits inside MidPlate2's Ø4 hole (y 7.5-10.5; plates continuous 5.5-12.5), so S2 is held by its own length in the hole (~207 MPa tube alone) and the rod carries almost no moment there. Worth one line in the handoff.",
    "Backup went to OneDrive/PX2/_backups/PX2_backup_2026-12-14_SAFE-SOURCE_run2.zip rather than the spec's C:/PX2work/_archive path. Checked: testzip clean, 220 files, written 15:29 before the 15:41 save, SafetyBolt and A. Slider hashes match the pre-edit files, A. Slider on disk unchanged.",
    "Twin mesh still draws the old Ø2.6 neck (blocked by the pending LeftCam acceptance). No sim reads the bolt.",
    "P28/P29 prices not read and out of the totals. The A2 Rp0.2 of 210 MPa is the annealed value (conservative)."
  ],
  "summary": "Re-ran safe_source.py (output identical to the committed JSON), hand-checked the yank moment (735 N x 2.5 mm = 1840 N·mm, 302-324 MPa vs Re 384) and found the sleeve joint inside a plate hole; margin 0.645-0.853 deg meets the actual 0.64 deg rule. SolidWorks read-only: 0 rebuild errors, Ø2.5 neck, 90 deg ends, 310.61 mm3; backup zip, unchanged assembly, reference.json and shopping list checked. PASS-WITH-NOTES."
}
```
