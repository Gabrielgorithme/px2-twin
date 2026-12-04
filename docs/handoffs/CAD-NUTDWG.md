# CAD-NUTDWG handoff: trigger nut drawing, revision B (2026-12-04)

Status: **ready**. Attempt 2 built a fresh A4 drawing from NutV2 (coordinator decision 00:20, option a) and saved it
over `Quotes\TriggerNut\PX2_TriggerNut_D2-steel.SLDDRW`. Change log: `docs/cad/CAD-NUTDWG.md`.

## Acceptance check
| line | result |
|---|---|
| Revision A SLDDRW and PDF in `_archive\rev_A\` before any edit; nothing deleted | done in attempt 1; hashes 7388b8cd... / 53c80c04... still identical to the original revision A files |
| Drawing shows exactly section 4.2 | see the read-back table below |
| SLDPRT, STEP, DXF unchanged; title and file names unchanged | SHA-256 before = after: NutV2 9614f194..., STEP 26183262..., DXF 0a1f3fe6...; title "PX2 trigger nut, tool steel", file `PX2_TriggerNut_D2-steel` |
| PDF read back and checked | below (pypdf text extraction, PyMuPDF span colours and a 110 dpi render) |
| ≤ 5 documents open; zero rebuild errors | 2 open at most (NutV2, the drawing); `whats_wrong` empty after the last rebuild |
| `ORDER_SHEET.md` exists; nothing sent | written in attempt 1 (form fields from NUT-QUOTE section 2, STEP + revision B PDF, quantities 3 and 5, arrival checks); nothing uploaded or sent |

## Read-back of the exported PDF against NUT-QUOTE section 4.2
`PX2_TriggerNut_D2-steel.pdf`, 1 page, 595 × 842 pt (A4 portrait), all text and lines black.

| section 4.2 item | on the drawing | read back in the PDF | check |
|---|---|---|---|
| one A4 sheet | A4 portrait, `a4 - iso` format, 1 sheet | 1 page, 595.3 × 841.9 pt, "A4" in the title block | OK |
| profile view 5:1 | Drawing View6, `*Top`, sheet scale 5:1 | profile drawn; "SCALE:5:1" | OK |
| one edge view for the thickness | Drawing View7, projected, 5:1 | edge view drawn right of the profile | OK |
| no detail view, no section | none | none in the render | OK |
| 1. bore Ø3.02 ±0.01 | RD1 on the bore edge, override 3.02 (model 3.000) | `3.02 ±0.01` with the Ø glyph (render) | OK |
| 2. bore centre to catch face 2.04 ±0.05, square to the face, label "CATCH FACE" | RD2, point-to-line, measures 2.0403 | `2.04 ±0.05` / `CATCH FACE` | OK |
| 3. bore centre to nose end 7.62 ±0.05 | RD3, point-to-line, measures 7.6217 | `7.62 ±0.05` | OK |
| 4. thickness 6.62 ±0.05 (edge view) | RD1 in View7, override 6.62 (model 6.625) | `6.62 ±0.05` | OK |
| no other dimension, GD&T, finish symbol | only these four (optional 8.00, 17.77, R1.50 dropped) | the only `±` strings are the four above; no other numbers in the views | OK |
| note 1 | text | `1. MATERIAL: TOOL STEEL D2 (1.2379 / SKD11). O1 OR A2 ACCEPTED.` | word for word |
| note 2 | text | `2. HARDNESS 58-61 HRC. VACUUM HARDEN + DOUBLE TEMPER (NO DECARBURISED SURFACE). STATE GRADE AND MEASURED HRC.` | word for word (one line break) |
| note 3 | text | `3. OUTER PROFILE AND D3 BORE: WIRE EDM THROUGH THE THICKNESS, FINISHED WITH SKIM CUTS (NO RECAST LAYER). INTERNAL CORNERS AS STEP (MIN R0.13).` | word for word (two line breaks) |
| note 4 | text | `4. GEOMETRY PER STEP FILE. UNTOLERANCED DIMENSIONS: ISO 2768-m. EDGES: DEBURR MAX C0.2 / R0.2.` | word for word, lowercase m kept |
| note 5 | text | `5. NO COATING. LIGHT OIL.` | word for word |
| no process notes | none besides the five | none | OK |
| title block: tolerance "ISO 2768-m" | general block | `TOLERANCES: ISO 2768-m` | OK |
| title block: material "D2, 58-61 HRC" | material field | `D2, 58-61 HRC` | OK |
| title block: quantity blank | no quantity field in the format | none | OK |
| title and file name unchanged | title from the part's Description; DWG NO. = file name | `PX2 trigger nut, tool steel`; `PX2_TriggerNut_D2-steel` | OK |
| empty fields cleared; revision B | DRAWN/CHK'D/dates blank; `FINISH:` and `DEBURR AND BREAK SHARP EDGES` blanked | `REVISION B`; empty fields empty | OK |

Remaining fixed text from the format: the grid labels (NAME, SIGNATURE, DATE, DRAWN...), "DO NOT SCALE DRAWING",
"WEIGHT:" (blank) and the licence line "SOLIDWORKS Educational Product. For Instructional Use Only." (printed by the
licence; section 4.1 item 10 already notes it).

## Decisions
- **New drawing file saved over the old name, not a new sheet in the old file** (coordinator option a). Alternatives:
  delete model dimensions from the old sheet (crashed attempt 1), or add an A4 sheet to the old file (leaves the A3
  sheet and its model dimensions in the file, two sheets in the PDF). Revision A is kept in `_archive\rev_A\`.
- **A4 portrait**, the `a4 - iso` format's own orientation. Section 4.2 asks for one A4 sheet without an orientation;
  the views, dimensions and notes fit with room left.
- **Optional reference dimensions (8.00, 17.77, R1.50) dropped.** Section 4.2 allows either; fewer numbers mean less
  for the shop to inspect, which is Gabriel's goal for this drawing.
- **Values shown by override, tolerances stored in the drawing.** Ø3.02 and 6.62 differ from the model (3.000, 6.625);
  section 4.2 sets the callout, the model stays unchanged as the acceptance requires. The STEP bore is 3.000: the shop
  cuts to the drawing's 3.01-3.03 (NUT-QUOTE section 3), and the drawing's note 4 says untoleranced geometry follows
  the STEP, toleranced geometry follows the callout.
- **Title-block text edited in this drawing's sheet format, not in the part** (material, tolerance, blanked labels),
  and `Revision` as a drawing property, so the part file stays byte-identical.
- **Notes left attached to the edge view** rather than deleted and re-inserted by API (that deletion path crashed
  attempt 1). It changes nothing on paper.

## Attempt 1 (for the record)
SolidWorks crashed on the first API delete of a model dimension in the old A3 sheet; nothing was saved. Revision A had
been archived and `ORDER_SHEET.md` written before the crash; both are kept as they were.
