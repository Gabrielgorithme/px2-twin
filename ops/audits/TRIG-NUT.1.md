# Audit TRIG-NUT #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T18:52:24+01:00, branch `run2/TRIG-NUT`.

The branch passes with notes (PASS-WITH-NOTES); I found no C1 blocker.

**What checks out**
- **Branch boundaries:** the branch's own changes are 11 new files, all under `docs/trigger_nut/` plus the handoff. Nothing under `run2/`, `ops/`, `tests/`, `CLAUDE.md` or `.gitattributes` changed except through the merge from main, and no test or threshold was weakened.
- **Limits:** 1000 MPa at 600 N and 763.5 MPa at 517 N are TRIG-03's, reused unchanged. DESIGN_LOCK §3 records Gabriel's 17:05 choice of a 58–61 HRC tool-steel nut.
- **Stress numbers:** every figure I read back from `tn_final.json` matches the handoff, run by run:
  - riser fillet: L1 735.3 → L2 734.2; riser zoom 730.8 → 735.0 → 776.5 MPa at 600 N, and 669.1 MPa at 517 N;
  - blend: 284.8 → 341.0 MPa (≤ 341.8 on any mesh);
  - tip fillet: von Mises envelope 1246.5 MPa;
  - pin reaction: 1645 N; tolerance factors ×1.022 / ×1.018.
  - Margins of 21 % and 10.8 % recompute correctly.
- **Latch and closing (`tn_latch.json`):** capture, release and R1–R12 pass 12/12, with changes of at most 0.1 against TRIG-CHK1. R9a at 2.0 mrad stays 0/12, as before. Closing on both eyes is identical, with midarm gaps of 0.300 / 0.2995 mm. The sear clears the added steel by 0.8644 mm at the riser and 0.0478 mm at the tip fillet. The R9a correction holds: TRIG-CHK1 already used a 6.4 mm contact length.
- **Drawing rows (my own geometry check):** rows 5, 7 and 8 have the right radii (1.0000 / 1.0000 / 3.3268). The riser line is exactly perpendicular to the catch face. The blend is externally tangent to the boss arc (centre distance 4.3268 = R + r). The 1.773 mm bore wall recomputes as 3.2975 − 1.525.
- **Drawing checks:** closure is 0, area 122.367 vs 122.381 mm² from the FE, and the outline is within 0.0093 mm of the FE one. The remaining sharp internal corners turn at most 15.4° and are unchanged CAD-D facets.
- **Bore by hand:** bearing 1645.7 / (3 × 6.6) = 83 MPa, and net section 70 MPa. Even at Kt 5 that is 352 MPa, well under the limits.
- **Sanity check of my own:** scaling the riser peak from R0.4 (1104 MPa) to R1.0 (735 MPa) with (Kt − 1) ∝ r^−0.5 gives a nominal stress of about 100 MPa. That is the same order as a beam estimate of the nose (about 130 MPa), so the result is consistent.

**Notes (none blocks)**
1. **Convergence:** the riser peak is not converged in the strict sense. It rises 735 → 735 → 777 MPa from L1 to L3 on the zoom mesh, because the mesh steps along the curved edge. The verdict rests on the largest value from any mesh (Decision D12), and the 10.8 % fatigue margin is about twice the jump seen. One L4 zoom run, or a cross-check with a mesh that follows the fillet, would close this properly.
2. **Blend radius sensitivity:** the `blend_R0.90_L1` run is identical to nominal to every digit, including its node count (65 842). The mesh never saw the radius change, so "0.0 %, negligible, checked" is unresolved, not measured. The 6.1° joint makes the conclusion plausible.
3. **Rounding:** 669.1 × 1.0182 is 681.3, but the handoff writes 681.1. The margin is unchanged at 10.8 %.
4. **Mass:** the estimate uses 115.3 mm², while the drawing area is 122.367 mm². The mass should be about 6.2 g rather than 5.9 g (still `assumed`).
5. **Tip fillet clearance:** the sear dowel passes the R0.15 tip fillet at only 0.048 mm, and 0.042 mm at R0.20. The supplier note should stop the shop from leaving that notch over-sized or from adding an edge break that adds material there.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Riser peak not strictly mesh-converged (735 -> 735 -> 777 MPa, L1-L3 zoom, staircase boundary); verdict rests on the all-mesh envelope (D12) and the 10.8 % fatigue margin exceeds the observed scatter. A further L4 zoom or a body-fitted cross-check would close it.",
    "blend_R0.90_L1 is byte-identical to nominal (same 65842 nodes): the mesh did not resolve the blend radius change, so the 'checked, 0.0 %' sensitivity is unresolved rather than measured (plausibly negligible at a 6.1 deg joint).",
    "Tolerance envelope at 517 N: 669.1 x 1.0182 = 681.3 MPa, handoff writes 681.1; margin 10.8 % unchanged.",
    "Mass estimate uses 115.3 mm2; the drawing area is 122.367 mm2, so about 6.2 g, not 5.9 g (assumed, minor).",
    "Tip fillet clearance to the sear dowel is only 0.048 mm (0.042 at R0.20); the supplier note could state that the R0.15 notch fillet must not be oversize or edge-broken into extra material."
  ],
  "summary": "Re-read every stress, latch, closing, clearance and drawing number from tn_final.json, tn_latch.json and tn_drawing_table.json against the handoff and the TRIG-03 limits. Re-derived the drawing tangency, radii and bore wall, the bore bearing and net section, and a fillet-radius scaling sanity check; no test or protected file changed.\nOne-piece steel nut passes 1000/763.5 MPa with 21 %/10.8 % margins on the all-mesh envelope, latch and closing unchanged, sear clears; PASS-WITH-NOTES."
}
```
