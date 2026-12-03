# Audit NUT-QUOTE #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T23:39:37+01:00, branch `run2/NUT-QUOTE`.

I found no blockers. Verdict: **PASS-WITH-NOTES**.

**What I checked**
- **Diff:** the branch changes one file, `docs/handoffs/NUT-QUOTE.md`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.
- **Acceptance lines:**
  - Section 2 gives every PCBWay form field with a value and a reason.
  - Section 3 is the tolerance table: what each feature needs, why, what ISO 2768-m gives, and keep or drop.
  - Section 4 says a drawing is needed and lists exactly what it shows: two views, four toleranced dimensions, five notes and the title block.
  - Section 6 and the URL list say the web session was read-only.
- **Numbers against the source handoffs:**
  - R9a contact stress (TRIG-NUT/TRIG-CHK1/TRIG-FIX): 2883 / 2901 MPa at a contact length of 6.40 and 1.3 mrad of tilt, against the 3000 MPa limit.
  - Engagement R3: 0.879 nominal (window 0.8–1.0); contact-to-edge distance R1: 1.172.
  - Lower trigger pull: 14.99 N against 15 N with the catch face at −0.08 (TRIG-CHK1).
  - Bore wall 1.773 mm (minimum 1.5); riser fillet 669 MPa against 763.5.
  - TRIG-CHK1's tolerance bands are as quoted: D12, wide (outline ±0.05) and drawn (catch face ±0.04).
- **Bore (D1):** a 3.01–3.03 bore on a 2.996–3.000 pin gives at most 0.017 mm radial offset, inside TRIG-CHK1's ±0.02 band. The 1.5–4.5 mrad self-alignment figure (0.01–0.03 clearance over 6.62 mm) checks out.
- **Hand check on thickness (D3):** the minimum contact length is 6.57 − 2 × 0.2 = 6.17. Scaling stress with 1/√L gives 2901 × √(6.40/6.17) ≈ 2955 MPa, which matches the handoff. I also ran a tilted-line model calibrated on TRIG-FIX: (2883/1994)² = 2.09 > 2. The contact is therefore already partial (about 6.12 mm loaded), so the peak stays about the same (≈ 2883–2901) at L 6.17. Either way it stays under 3000, so no limit is lowered.
- **Design lock §3:** the old 6.60–6.65 width band existed only so the insert would not stand proud of the nut. The insert is gone, so relaxing the band is a recorded section 0 choice and does not override a hard limit. Hardness 58–61 HRC is kept, and the 600 N case is untouched.

**Notes (none block)**
1. **R9a at 2955 MPa is conservative.** Because the contact is partial at 1.3 mrad, the peak stays about 2883–2901 MPa at L 6.17. The handoff could say so.
2. **Bore wall:** the "1.773 − 0.2 = 1.57" check leaves out the bore's +0.01 growth (0.01–0.015 per side). The real figure is about 1.56, still ≥ 1.5.
3. **Drawing note 3** gives only a minimum internal radius (R0.13). Add a maximum for the tip-end fillet (R0.25, the largest shown to clear the sear dowel) so a milled corner can't be accepted.
4. **Catch face ±0.05:** combined with the bore offset in its clearance, the stack is about 0.067, against 0.06 in TRIG-CHK1's drawn Monte Carlo. The one-at-a-time checks pass and the difference is below what the shop can hold, but no combined run proves it.
5. **Lock text:** design lock §3 still reads "nut plate 6.60–6.65". The coordinator should record D3's 6.57–6.67 there so later CAD tasks don't fight it.
6. **PCBWay/JLCCNC terms forbid weapon-related parts (section 0).** Choosing between routes (a), (b) and (c) is Gabriel's call. Put it to him before the drawing task is queued.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "D3 R9a ≈ 2955 MPa (1/√L from 2901 at L 6.40 to L 6.17) is conservative: at 1.3 mrad the TRIG-FIX calibration ((2883/1994)^2 = 2.09 > 2) already implies partial line contact (~6.12 mm), so shortening L to 6.17 leaves the peak ≈ 2883–2901 MPa; worth stating.",
    "Bore-wall check '1.773 − 0.2 = 1.57' omits the Ø3.02 ±0.01 bore growth (0.01–0.015 per side); true worst ≈ 1.56, still ≥ 1.5.",
    "Simple drawing note 3 gives only a minimum internal radius (R0.13); add a maximum for the tip-end fillet (R0.25, largest shown to clear the sear dowel) so a milled corner cannot be accepted.",
    "Catch face ±0.05 from a bore that may sit 0.017 off the pin stacks to ≈0.067 vs CHK1 drawn ±0.04 + part bore ±0.02; one-at-a-time ±0.08 only moves R8 lower to 14.99 N, so very likely fine, but not proven by a combined Monte Carlo.",
    "DESIGN_LOCK §3 still reads 'nut plate 6.60–6.65' (an insert-driven band); the coordinator should record D3's 6.57–6.67 there so later CAD tasks do not conflict.",
    "Section 0 (PCBWay/JLCCNC terms forbid weapon-related parts) makes the order route Gabriel's call: put options a/b/c to him before the SolidWorks drawing task is queued."
  ],
  "summary": "Verified the one-file diff (no protected paths), the three content acceptance lines, every quoted number against TRIG-NUT/TRIG-CHK1/TRIG-FIX/DESIGN_LOCK §3, the bore offset/alignment arithmetic, and D3's R9a by hand (1/√L scaling and a partial-contact tilted-line model, both < 3000 MPa).\nNo limit or hardness lowered, the relaxed bands sit inside tested ones, and the terms issue is flagged, not worked around: PASS-WITH-NOTES."
}
```
