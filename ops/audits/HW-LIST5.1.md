# Audit HW-LIST5 #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T01:50:49+01:00, branch `run2/HW-LIST5`.

**HW-LIST5 passes with notes.** Nothing I checked would produce a wrong part, a wrong number or an unsafe mechanism, and nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` was touched.

- **Spring jig band:** it comes straight from `docs/sear_cad/spring_s18.json`.
  - At the nominal installed angle of 192.4°, the spring torque is 63.67–70.08 N·mm for a latch closing of 39.2–43.1 N·mm.
  - Taking the 40.5 N·mm floor gives about 65.9 N·mm. Divided by 9.81 × 9.4 mm, that is 0.715–0.760 kg, so the sheet's 0.72–0.76 kg is right and rounds slightly on the safe side.
  - One degree is 12.85 / 92.2 ≈ 0.14 kg, as the sheet says.
  - The jig fixes the torque, not the rate, so it still works when the spring's rate is 10 % off.
  - The 192.0° in the spec is the file's S1 9.3 mm corner, as the builder says.
  - Free angles in the file run 186.1–188.1°, which fits "about 187°".
- **98A coupon:** E_c × 0.20 × 100 mm² gives 806–4 000 N at 0.8 mm. Items 7–10 match SEAR-CAD Part D.
- **Coil and spacers:** coil length 4 × 1.4 = 5.6 mm against 4.8 mm before, so the two spacers are 0.8 mm shorter together. The stack still adds up to 11 mm.
- **Totals:** order B adds to 92.96 € by hand. `make_xlsx.totals()` gives B 92.96, C 46.76 + 20.00 shipping, F 26.26, so 185.98 €. The OneDrive xlsx has the same rows: B lists P41, order F is there with its "NOT READ" shipping note, and P07 is out of the totals.
- **Acceptance lines:** no Amazon.de line added, the nut sleeve's 54.3–143.5 MPa window is unchanged, and the replaced text is struck through rather than deleted.

The six decisions in the handoff are reasonable and none lowers a margin. Buying 3 mm plate and facing it to 2.5 mm is a sensible way to get 2.5 mm 7075 when none is sold.

I could not check the web prices or the "not sold on Amazon.fr / AliExpress" claims myself; I accepted them as recorded with their dates.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "P02 jig: 0.72 kg at 9.4 mm is 66.4 N·mm, a latch closing of about 40.8, slightly above the 40.5 floor (65.9 N·mm = 0.715 kg). This rounding is on the safe side. But the sheet's '65.9-70.1 N·mm' is the unrounded band, not 0.72 × 9.81 × 9.4. Rounding, not material.",
    "Bench §5 item 8 copies SEAR-CAD's wording ('torque >= 1.5 x the latch closing, i.e. a latch closing of 40.5-43.1') but does not say how to read the torque at the nose with the kitchen scale in the crossbow: where to press and what kg reading passes. Worth one line of procedure (e.g. the kg at a stated radius on the sear) before the build.",
    "Worst-corner balance at a latch closing of 40.5 interpolates to 1.499 (L+0.1, rate x0.9). '>= 1.5 in every corner' holds only to rounding; SEAR-MARGIN is already open for this.",
    "Pre-existing stale text left in bench_sheet §2: step 1 still reams 'Ø2 H7 (sear stop, nut stop, spring pins C and D)' and step 5 says 'Pins C, D, sear stop and nut stop: Ø2' (Ø3 since STOPS-CAD; the sear stop has no dowel now). Step 5 also quotes PETG spacers of 6.05 / 1.15 mm, while CSV P34 has 5.675 / 0.525. Clean up in SEAR-ASM.",
    "Order F shipping (filament2print, under 99 EUR) not read, so 185.98 EUR understates. This is flagged in the md, CSV and xlsx."
  ],
  "summary": "Checked the diff against the acceptance lines: P02 jig band re-derived from spring_s18.json (T0 65.9-70.1 N·mm -> 0.715-0.760 kg at 9.4 mm; 192.4° nominal), 98A coupon force 806-4000 N, coil/spacer arithmetic, order B and grand totals by hand and via make_xlsx.totals(), OneDrive xlsx read back (B/C/F rows, P41 in B, P07 out), no Amazon.de, protected paths untouched.\nAll numbers consistent and correctly labelled; only wording, rounding and pre-existing stale-text notes: PASS-WITH-NOTES."
}
```
