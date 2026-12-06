# Audit FE-CCX #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T12:10:45+01:00, branch `run2/FE-CCX`.

I'm passing FE-CCX with notes: nothing would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Protected files:** the branch changes nothing under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/`. The two pointer lines (one for DESIGN_LOCK, one for the worker CLAUDE.md) are written out in the handoff for the coordinator to add, which is right because the builder may not edit those files.
- **Recorded facts:** every number in the four facts is in `docs/fe/crosscheck/mid_br_pick_results.json`:
  - 76.8 / 78.1 MPa, converged at +4.3 % / +3.7 % between the last two meshes.
  - 102.7 MPa on the groove floor's sharp edge at mesh size 0.075 mm.
  - The untrimmed fin tip: 109.7 → 240.1 → 356.9 MPa with the front screws held in y, and 403.6 MPa with them free.
  - MID-BR's 147.9 MPa design value.
- **Re-read from the solver cache:** I reloaded the drawn-groove results myself and got the same peaks at the same points. The 163.8 MPa spot that the untrimmed groove has at (3.15, 6.2, 10.51) reads only 47 MPa with the groove as drawn. The support reactions match the applied load in every case.
- **Inputs:** the loads match MID-BR's `stroke_loads`, including its split of the pin forces between the two sides (÷2). The 2D reference values match MID-BR's metrics file. Untrimmed, the coarse 3D mesh gives 109.7 MPa against MID-BR's 105.0 (2D) and 95.7–113.8 (3D), at the same point. The material is 7075-T6 with 455 MPa allowable, as MID-BR's decision D1 says.
- **My own sanity check:** with the drawn groove, the peak sits where MID-BR's 2D "as drawn, tied" peak sits. It is about 2.4 times higher once scaled to the same load, which fits a 1.3 mm web left under the groove instead of the full 4 mm plate.
- **Closed-form checks:** the Hertz formula (combined modulus for two equal steels, peak pressure and contact width), the cantilever with shear, and the Kirsch tolerances (3 % on Kt 3.0 as accepted, plus 2 % on the finite-width 3.03) are all correct.
- **Winder delete guard:** it is a full-pattern match on `C:\PX2work\fe_jobs\<letters, digits, _, ->`, and it is the only remote delete. The test includes the path with `\f` in it.
- **Tests:** I re-ran the closed-form tests to make sure the Winder cases were not being skipped as "unreachable": 9 passed, none skipped.

**Notes (none blocks)**
1. The demo stress field for MidPlateV2 divides by 276 MPa (6061-T6), but the part is now 7075-T6 (MID-BR D1). It is also the ungrooved, single-plate, front-free case. The later stress-texture task should re-export it with the pick case and 455 MPa. The how-to's example also still says 6061-T6 for MidPlateV2.
2. The untrimmed fin tip grows 1.49 times per mesh halving, more than a crack tip would, so the mesh hasn't settled at that point yet. The numbers only show the stress has no limit there. The conclusion, that the fin trim must be machined, still holds.
3. "Pick holds" is shown for the L1 cocking case only. L3, and L4 (which governs at SF 1.54), were not re-run; the ≈205 MPa / SF 2.2 figure is an assumed estimate, and the handoff says so.
4. The Winder tests skip rather than fail when Winder doesn't answer. That is fine as built, but whoever reads the results should watch for skips.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Demo field data/fe_fields/SliderBody_MidPlateV2/...as_drawn.json computes u with allowable 276 MPa (6061-T6) and the ungrooved single-plate front-free case, while MidPlateV2 is now 7075-T6 (MID-BR D1): the stress-texture task should re-export with the pick case and 455 MPa. CALCULIX.md's example also uses 6061-T6 for MidPlateV2.",
    "Untrimmed fin-tip growth (x1.49 per halving) exceeds a crack-tip rate: the mesh has not settled there; the values only show the stress is unbounded. The conclusion (fin trim must be machined) is unaffected.",
    "Pick confirmed on L1 cocking only; L3/L4 (governing SF 1.54) not re-run in 3D, the ~205 MPa / SF 2.2 is an assumed estimate (stated in the handoff).",
    "Winder closed-form tests skip when Winder is unreachable; re-run here with -rs: 9 passed, none skipped."
  ],
  "summary": "Checked the recorded facts against mid_br_pick_results.json and reloaded the cached CalculiX fields (peaks and locations match; the other groove-floor corner reads 47 MPa when drawn). Loads match MID-BR's per-side split, the closed-form formulas are correct, the Winder delete guard is sound, the Winder tests ran with no skips, and no protected file changed.\nPASS-WITH-NOTES: the MID-BR pick holds on L1 with margin; the notes cover the demo field's superseded 6061 allowable and the cases not re-run."
}
```
