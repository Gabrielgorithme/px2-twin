# Audit PLATE-ROUNDS-CAD #1 — PASS
Run 2, 2026-12-22T10:29:55+01:00, branch `run2/PLATE-ROUNDS-CAD`.

Both round 1 blockers are fixed, and I found no new blocker.

- **Edge break:** I recomputed the head's lift on the R0.30 round, which starts at r 2.10. A full D4.5 head rises 0.017 mm with a 0.05 mm break, 0.004 mm with 0.10 mm, and 0 with 0.15 mm. This matches the corrected `MACHINING_NOTES.md` and handoff. The 0.1 mm off-centre cases also check out.
- **D4.18 as a minimum:** Both files now treat it that way. The screw must have a bearing ring of D4.1 to D4.2 or have its edge broken, with centring and an ink check Gabriel can do. The 0.30 over 0.35 decision is restated on that basis.
- **Head pressure:** Scaling 248.8 MPa from D4.18 to D4.1, with the D3.1 inner diameter, gives 272 MPa as stated.
- **CAD and backup:** The three CAD files on disk still match the snapshot hashes, and the backup zip matches its recorded hash. The new commit changes only text.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The ISO 4762 values (dw min 4.18, dk max 4.5) come from secondary sources, and the handoff says so. The D4.1 to D4.2 ring rule follows from the CAD recess flat and the pressure estimate, so it does not depend on the standard's exact wording."}
  ],
  "summary": "Round 2: both screw-seat blockers are fixed. Recomputed head lift on the R0.30 round (0.017 / 0.004 / 0 mm at 0.05 / 0.10 / 0.15 mm break) and 272 MPa at D4.1; the notes now treat dw 4.18 as a minimum, with ring selection, centring and an ink check.\nThe diff since round 1 is text only; the three CAD files and the backup zip match their recorded SHA-256, and fe_rounds.json 'saved' reads u 0.846 / 0.836. PASS."
}
```
