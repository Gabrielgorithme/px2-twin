# Audit TENSIONER-FILLET-REJUDGE #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T23:41:06+01:00, branch `run2/TENSIONER-FILLET-REJUDGE`.

The five rows are right on Gabriel's current part, and nothing blocks the merge. One row, the stiffest-cord dry fire at its true peak, is above the 0.85 design target but under yield. The builder parked it for Gabriel, as the spec asks.

- **CAD read-back:** I re-ran the builder's probe on Winder's SolidWorks, read-only, on a copy with hash 05578259…. All 208 points on the computed R3.5 face lie within 0.00001 mm of the live `Fillet25`. An R3.0 face misses by up to 0.023 mm, so the probe does tell the two radii apart.
- **Built solid:** the STEP is one solid of 19 773.595 mm³, against 19 773.596 mm³ in SolidWorks. Its total surface area also agrees, 9024.55 against 9024.51 mm².
- **Main result:** I cut the solved stress field at y = 12.6 and compared the section forces with hand statics for 1 kN on the knob. They agree within 4 %:

| At the cut | From the FE field | By hand |
|---|---|---|
| Shear | 751 N | 753 N |
| Axial | 645 N | 658 N |
| In-plane moment | 6.95 N·m | 6.72 N·m |

- **Rows:** all ten rows recompute from the per-kN stresses. The shot is judged on 338 MPa and the dry fire on 460 MPa.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Tensioner root, dry fire at the true peak with EA 272 (Ts 3117 N): u 0.903 on the +y side, 0.911 on the -y side, on 460 MPa. That is under yield (ledger row 24, real limit, met) but over the 0.85 design target (ledger row 23). Once Gabriel settles the dry-fire load case (G3), DRYFIRE-REJUDGE should re-scale the root with 134.5 MPa/kN: 0.85 is reached at Ts 2907 N and yield at 3420 N. If the load stays above 2907 N, open a geometry task on the lower edge of the plate's R2 rear corner."},
    {"severity": "info", "text": "The governing -y side value (134.5 MPa/kN) comes from the unrefined mesh. The +y side rose 1.7 % from its first to its last pass, so the -y side could end near 137 MPa/kN (u about 0.93 in the worst row). No pass or fail changes."},
    {"severity": "info", "text": "The STEP is built from the 12-20 STEP plus the read-back fillet, not exported from SolidWorks, and it is labelled so in derived.json. It carries a few sliver faces under 0.001 mm2 near the fillet's front end, away from the peak. The next CAD-RESYNC can replace it with a normal export."},
    {"severity": "info", "text": "The clearances (0.36 mm to SliderBody_MidPlate2, 0.14 mm from the old scoop edge to HandleLeft) are mesh distances in the export pose only. I read them from clearance.json and did not recompute them."}
  ],
  "summary": "Verified: CAD hash and R3.5 face re-probed on Winder's SolidWorks read-only (208 points, 0.0000 mm; no feature errors in the read-back, no CAD saved), STEP volume and area against SolidWorks, FE keys and all ten rows recomputed, and FE section forces at the root within 4 % of hand statics.\nVerdict: pass with notes; the acceptance lines are met, and the one row over the 0.85 target is reported honestly and parked for Gabriel."
}
```
