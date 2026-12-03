# CAD-NUTDWG handoff (attempt 1, 2026-12-04): stopped, SolidWorks crashed

Status: **needs_human**. SolidWorks 2025 crashed during the first drawing edit, so DESIGN_LOCK section 6 applies: stop
and report. Nothing was saved. The drawing is still revision A.

## Done
- Revision A archived first: `Quotes\TriggerNut\_archive\rev_A\PX2_TriggerNut_D2-steel.SLDDRW` and `.pdf`. They are
  byte-identical copies (SHA-256 7388b8cd... and 53c80c04...). Nothing was deleted.
- `Quotes\TriggerNut\ORDER_SHEET.md` written: the form fields and texts from NUT-QUOTE section 2, the files to upload
  (STEP plus revision B PDF), quantities 3 and 5, and the arrival checks. Nothing was uploaded or sent.
- Hashes checked after the crash. The SLDDRW, PDF, STEP, DXF and `Components\NutV2.SLDPRT` are unchanged (SHA-256 the
  same before and after).

## Not done
- The revision B drawing, its PDF and the read-back table of section 4.2. `docs/cad/CAD-NUTDWG.md` was not written
  because no CAD was changed.

## What happened (for the next attempt)
1. The drawing opened with no errors (2 documents open: the drawing and NutV2). It is A3 (`a3 - iso.slddrt`) and has
   Drawing View1 (profile 5:1), Drawing View2 (edge 5:1), Drawing View3 (iso 3:1), Detail View A (10:1), and the
   note block DetailItem233.
2. `SelectByID2` + `DeleteSelection` removed Drawing View3 and Detail View A in memory. The part stayed clean.
3. `IAnnotation.Select3` on the remaining model dimensions and on the note returned False, and nothing was deleted.
4. The next script selected each dimension with `SelectByID2("D1@Sketch1@NutV2@Drawing View1", "DIMENSION")` and
   deleted it (fast=False). SolidWorks showed "None of the selected entities could be deleted", then "SOLIDWORKS 2025
   has encountered a problem and needs to close". The MCP reports the job still running.

What the inventory established for the redo:
- **Every dimension on revision A is a model dimension**. Their tolerances live in NutV2.SLDPRT: the bore D1 has
  +0.010/0, the driven D80/D81 have ±0.02 and Boss-Extrude1 D1 has ±0.025. Changing them to revision B's values
  would change the SLDPRT, which the acceptance forbids. The four revision B callouts must be **drawing reference
  dimensions**, with their tolerances stored in the drawing. Hide the model dimensions (or remove them through the
  UI) instead of deleting them by API.
- Two values differ from the model's nominal and need a display override on the drawing dimension: Ø3.02 (model
  3.000) and 6.62 (model 6.625). 2.04 (2.0403) and 7.62 (7.6217) round to the right value at 2 decimals.
- Title block fields are property links: `$PRPSHEET:"Material"` (reads blank), `$PRPSHEET:"Description"` (the title
  "PX2 trigger nut, tool steel"), `$PRP:"Revision"` (blank), `$PRP:"SW-File Name"`. Set the material and revision
  B through drawing properties or the format, never in the part. The format also carries "DEBURR AND BREAK SHARP
  EDGES" and "SURFACE FINISH:", which conflict with section 4.2 and must go.
- A safer route is probably a fresh A4 drawing sheet (or file) built from NutV2: two views and four reference
  dimensions, saved over the same file name. That avoids deleting about 20 model dimensions.

## Decisions
- **Stop instead of retrying.** DESIGN_LOCK section 6 says that if SolidWorks stops answering, you stop at once with
  `needs_human`. The alternative was to restart SolidWorks and retry, which the lock rules out.
- **ORDER_SHEET.md written anyway.** It needs no SolidWorks, and it is copied word for word from NUT-QUOTE section 2.
  The alternative was to leave it for the next attempt.
