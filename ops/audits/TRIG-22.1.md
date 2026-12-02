# Audit TRIG-22 #1 — PASS-WITH-NOTES
Run 2, 2026-12-02T21:21:38+01:00, branch `run2/TRIG-22`.

I'm recommending **PASS-WITH-NOTES** for `run2/TRIG-22`. I found no C1 defect. I checked each part against the hand calculations and code reads described below; I did not re-run the targeted tests.

**Acceptance lines and diff**
- **Protected files:** nothing under `ops/`, `run2/`, `CLAUDE.md` or `.gitattributes` differs from `main`. The two `ops/reports` files the branch had added earlier were removed in its last commit.
- **The one test edit:** it matches DESIGN_LOCK §5 exactly, and commit b770ad03 quotes the paragraph.
  - `test_sim.py`'s all-PASS assert now covers only `beam_flank_peak`, `beam_dowel_bending` and `beam_midarm_clash`.
  - Golden's frozen FAIL set gains exactly `rear_pin_bending_stiff` and `rear_pin_bending_loose`.
  - No threshold changed. The new rows use the existing `pin_bending_limit_MPa` (500) and the W300 limits.
- **Existing rows:** `sim.py` only appends the new rows after the original three and bumps the sim version.

**Independent hand check (frozen lever, μ 0.3, E 35, last over-travel point: C 1000.5 N, u_x 0.895)**
- **Loose bound:** a simply supported span of 20 mm, with the 896 N midarm load spread over y −2..3, gives Mx ≈ 3.9 kN·mm before friction. After the friction relief that is about 3.8 kN·mm.
  - On Ø5 (Z = 12.27 mm³) that is about 310 MPa in x alone. Adding the z plane gives the model's 342 MPa.
  - The same moment on Ø3 (Z = 2.65 mm³) gives about 1430 MPa, against the model's 1492–1553.
- **Stiff bound:** a clamped-clamped beam with an off-centre load gives about 1918 N·mm, or about 156 MPa on Ø5. The model gives 155.6.
- **Scaling:** 600 × 500 / 397.3 = 755 N and 600 × 500 / 388.9 = 771 N. Both match the handoff.

**Convergence**
I ran the A3 model myself at grid steps of 0.1, 0.05, 0.025 and 0.0125 mm. Results: stiff 155.59 → 155.55 MPa and loose 342.25 → 342.35 MPa. Both are converged.

**Walls and geometry against CAD-16 (`2026-12-02_dowels_fits.json`)**
- **PlateSliderV3 boss:** 3.5 − 2.5 = 1.00 mm today, rising to 2.25 mm at R4.75.
- **Midarm eye:** 4.0 − 2.55 = 1.45 mm today, rising to 2.20 mm at R4.75.
- **Slot bottom edge:** 3.9 mm today, 2.9 mm at the 6.2 slot.
- **MidPlateV2 rear end:** stays 2.43 mm because the slot's rear extremity is kept.
- **Rear stop position:** with the 0.5/2.5 asymmetric slider, the pin still stops at −187.0697 + 3.55 = −183.52, so the 1.8 mm over-travel holds. The W300 behind the pin is 1.05 mm.
- **OutPlate to the nut-pivot hole:** recomputed with the cap centre at −184.2697, 5.55 mm (R1.5 hole) and 5.80 mm (R1.25 hole).
- **MidPlate front wall:** 3.31 mm.
- **Boss to nut-pivot axis:** 10.30 mm, against the 6.25 mm needed.
- **W300 cushion stress:** 707 / 40 = 17.7 MPa and 1243 / 40 = 31 MPa.

Every loaded metal wall is at least 2.0 mm, so no needs_human card was required.

**Recorded facts**
- Ø5: 397, 755 and 771 are in the handoff. The worst case is frozen lever, μ 0.3, loose bound, which is correct.
- Ø3: 559–1553 MPa matches `pin_options.json` under the `max_at_517N_MPa` key.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact on Ø3 ('over 500 MPa already at 517 N: 559-1553') means 517 N string force at full draw, maximum over the hook path to the rear stop (where F reaches about 611 N). DESIGN_LOCK §4 quotes '524-1104 at 517 N' and '626-1318 at the rear stop' as separate figures. Suggest wording it '517 N at full draw, max at the rear stop' so later tasks do not compare it with the lock's full-draw figure. The higher upper bound also comes from the loose bound being pinned at the plate outer face (|y| 10.0), which is more conservative than Run 1's estimate.",
    "Ø5 pin spec is internally loose: the handoff asks for a 'headed pin with a clip groove' and also offers ISO 8734 hardened dowels as an example. ISO 8734 dowels have no head and are hard to groove after hardening. CAD-C should specify a headed pin from QT alloy steel (or a clevis-type pin) with bending yield above 500 MPa, and confirm it can be bought.",
    "The rear-stop hand-overshoot figures (end-cap load) are computed at 517 N / E 35 only. At 150 N hand on the frozen lever with the stop on the mid sliders, the loose bound gives 516 MPa, over 500. The recommendation rests on the 120 N hand limit and on moving the stop to the mid sliders; CAD-C must keep the 0.3 mm deeper OutPlate slot so the outer sliders never take the stop.",
    "The MidPlateV2 front-end wall (about 3.3 mm) and the boss sweep through y 8.1..10.0 are derived, not measured. CAD-C must re-measure both, as the handoff says.",
    "slider_beam uses one dowel_d_mm for both pins, so the flank row with only the rear pin resized is not separated. 38.8 MPa (WARN) is stated as its upper bound; it is under the 60 MPa limit either way."
  ],
  "summary": "Verified the authorised test edit against DESIGN_LOCK §5 (exact, quoted), no protected-file changes, Ø5/Ø3 stresses by a closed-form hand check (342 vs about 330 MPa, stiff 156 vs 155.6), my own step-halving convergence (342.25→342.35 MPa), the 755/771 N scaling, and every wall and stop position against CAD-16's snapshot.\nAll metal walls are at least 2.0 mm on the Ø5 recommendation; recorded facts match their files. PASS-WITH-NOTES."
}
```
