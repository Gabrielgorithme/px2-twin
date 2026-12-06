# Audit MID-BR #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T02:07:30+01:00, branch `run2/MID-BR`.

I'm passing MID-BR with notes. Nothing I checked would give a wrong part, a wrong number or an unsafe mechanism.

- **CAR-W's 279 MPa load case:** I re-ran the twin's carriage statics myself at all 284 stroke points, with friction both ways. The front pin's force N1 stays positive throughout (1.5–441 N), which means it presses on the slot's lower flank. The upward push on the top strip that CAR-W assumed (it took the force's magnitude and applied it upward) never happens. Replacing that case (D2) is justified.
- **Hand checks of the table, all matching:**
  - Cocking: 113.8 × 1.3 = 147.9 MPa, so SF 455 / 147.9 = 3.08.
  - Handling at 2 g: 2.6 kg × 2 × 9.81 / 2 = 25.5 N per side, times 3.84 MPa/N, times the 3D factor 1.084, times 1.3, gives 138 MPa.
  - Hand-stowing abuse, all on MidPlateV2: 50 N × 4.185 × 1.084 × 1.3 = 294.9 MPa, so SF 1.54.
  - Fatigue in 7075: √2 × 214.6 = 303.4 MPa allowed, against 156.9, so SWT 1.93.
  - Load share: the bridge stress moves only 105.0 to 106.3 MPa across shares 0.41–1.0.
- **Drawable outlines:** I rebuilt the design polygons from `docs/cad/MID-BR_design.md`. All are valid. Their areas and bounds match `groove_outline.json` once you allow for the parts that run in air (slot, MidPocket, above the body top).
- **CAD-CARW's swapped groove bounds:** the correction is right. Shapely gives bounds as (min x, min z, max x, max z) = (−24.31, 10.04, 4.61, 23.0), so CAD-CARW read min z and max x the wrong way round.
- **D1, MidPlateV2 in 7075-T6:** this adds margin and changes no drawn geometry, so it was the builder's call. 6061 would fail the abuse bound at SF 0.81.
- **Forbidden paths:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff section 2 and D2 cite '284 stroke points' for N1 > 0, but the committed bridge_study_metrics.json holds only the 18 sampled rows. The claim is true: the auditor re-ran carriage_statics._solve_point on all 284 rows of CAR-W draw_legs_kink 5.05 at E40, N1 1.52-441.4 N (cocking) and 1.24-361.7 N (let-down), front pin x -163.5..-22.3. A committed all-points check would let later tasks cite the 284 directly.",
    "The 3D peak is not converged (+19% from h 0.40 to 0.30 on a sharp re-entrant edge); the 1.3 notch allowance is an assumption. With 7075 the static SF is 3.08 and fatigue SWT 1.93, so even a much higher real peak passes. Suggest the design note recommend, not just allow, a corner-radius end mill (floor R0.3-0.5) for the groove pocket.",
    "The 'as drawn' 3D result (37.8 MPa) comes from the coarse level only and a scratch log. It is a comparison row, not a design input.",
    "The FrontSpacer notch walls to its M3 holes (1.10 / 1.32 mm, auditor's approximate recompute 1.09 / 1.27) and the outer-layer bridge (1.83 mm) are under 2.0 mm. They are flagged and argued (the spacer is clamped in compression; the bridge is in the FE model). CAD-STOW should re-measure them on the drawn parts.",
    "The 600 N row scales the governing point (F 140.7 N) by 600/517. That is a proxy, since the bridge peak is not at the nut-force maximum. The large margin makes it immaterial."
  ],
  "summary": "Re-derived N1 > 0 over all 284 stroke points from the twin statics, hand-checked the L1, L3, L4 and fatigue SFs, the share sensitivity, the corrected groove bounds and the drawable polygon areas, and checked that no protected paths changed. All match; the open items (unconverged 3D peak, sub-2 mm walls) are flagged and covered by the 7075 margins. Verdict: PASS-WITH-NOTES."
}
```
