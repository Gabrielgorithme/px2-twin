# Audit CAD-NUTDWG #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T01:39:14+01:00, branch `run2/CAD-NUTDWG`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks. The revision B drawing matches NUT-QUOTE section 4.2, and the part and shop files are unchanged.

- **Files unchanged or archived:** I recomputed the SHA-256 hashes of everything in `Quotes/TriggerNut`, the `_archive/rev_A` copies and `Components/NutV2.SLDPRT`. All match the snapshot and the handoff. NutV2 is also byte-identical to its copy in the backup taken before the first edit, so the part was not changed. Revision A's drawing and PDF are in `_archive/rev_A` and nothing was deleted.
- **PDF read back independently:** It is one A4 portrait page with exactly four `±` callouts (3.02 ±0.01, 2.04 ±0.05 with "CATCH FACE", 7.62 ±0.05, 6.62 ±0.05). The five notes match section 4.2 word for word. The title block reads ISO 2768-m, "D2, 58-61 HRC", revision B, and keeps the original title and file name. A render at 110 dpi shows a profile view and an edge view only: no detail view, GD&T or finish symbol.
- **Sanity check on the numbers:** the measured model values (2.0403, 7.6217, 6.625) round to the shown 2.04, 7.62 and 6.62. The Ø3.02 override against the model's 3.000 is what NUT-QUOTE asks for. The ORDER_SHEET checks on arrival use the same limits (3.01–3.03, 1.99–2.09, 7.57–7.67, 6.57–6.67). The three recorded facts hold.
- **Repo:** the branch changes four docs/data files and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. I did not re-run the tests, as instructed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Zero rebuild errors is taken from the builder's snapshot (whats_wrong empty); the auditor did not reopen the drawing in SolidWorks. Mates are not affected: a part drawing only, NutV2 is byte-identical to the backup taken before the first edit.",
    "Bore Ø3.02 and thickness 6.62 are shown by value override over model values 3.000 and 6.625. Note 4 ('GEOMETRY PER STEP FILE') plus a toleranced callout that differs from the STEP is what NUT-QUOTE 4.2 asks for, but a shop may ask which one governs. The handoff's decision covers it; worth a line in ORDER_SHEET's comment box if Gabriel wants to head off the question.",
    "The notes are attached to the edge view (recorded as a leftover); moving that view moves the notes. Doesn't change the PDF.",
    "Two backup zips of the same size (run2 and run2_round2) sit in _backups; the change log cites round2. Harmless."
  ],
  "summary": "Recomputed SHA-256 of the drawing, PDF, STEP, DXF, archived rev A and NutV2 (NutV2 also identical to its pre-edit backup copy), read the PDF text back and rendered it: 4 callouts, 5 notes word for word, title block per NUT-QUOTE 4.2, no extra dims, GD&T or detail view; ORDER_SHEET limits agree. Verdict PASS-WITH-NOTES."
}
```
