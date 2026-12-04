# Audit CAD-FIX #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T05:48:42+01:00, branch `run2/CAD-FIX`.

The round-1 blocker is fixed. The verdict is **PASS-WITH-NOTES**.

**What I checked:**
- **The arithmetic.** I redid it by hand: 367 / 147.6 = 2.49 MPa, 367 / 136.5 = 2.69 MPa, and 367 / 100 = 3.67 MPa, which rounds to STR-08's 3.7 MPa. The area loss is −7.5 %, rounded to −7.6 % in the docs.
- **All three places now agree.** `docs/handoffs/CAD-FIX.md` lines 24 and 41 and `docs/cad/CAD-FIX.md` line 56 all say 2.49 → 2.69 MPa on 147.6 → 136.5 mm². They also say STR-08's 3.7 MPa on 100 mm² is unchanged and remains the more conservative figure.
- **Recorded facts.** The established and superseded entries match what the handoff says, and are labelled `simulated` load, hand geometry.
- **No leftovers.** A search of `docs/` finds no remaining "136.5 mm² / 4.0 MPa" claim. Every other "4.0 MPa" hit is the cam H1 boss bending check, which is unrelated.
- **Scope of the change.** The latest change only touches the two docs. Across the whole branch, nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

Round 2 only covers the previous blocker and the change since then, so I re-ran no tests and no SolidWorks checks. Bearing stress of about 2.7 MPa on 7075-T6 is far below any limit, so the fix changes no pass/fail result.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/handoffs/CAD-FIX.md line 24: 'margin about 100 to 276 MPa' is ambiguous. It presumably means a factor of about 100 against an allowable of about 276 MPa. Rewording it as 'factor ~100 against ~276 MPa allowable' would read clearly. Not material: the factor is about 100 either way.",
    "The area change is -7.52 %, written as -7.6 % in the docs. This is rounding only."
  ],
  "summary": "Round 2: the latest change only edits the two CAD-FIX docs. I recomputed 367/147.6 = 2.49, 367/136.5 = 2.69 and 367/100 = 3.67 MPa by hand; all three places and the recorded facts now agree, and no stale 4.0 MPa claim remains in docs/. No protected path changed. The previous blocker is resolved: PASS-WITH-NOTES."
}
```
