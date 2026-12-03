# Spec for CAD-NUTDWG: a simple drawing for the steel trigger nut (revision B)

Added 2026-12-03 22:10 by the coordinator. Gabriel's words: "if a drawing is necessary add a solidworks task top of queue to make a simpler drawing with only what's needed, the current one is insane they're going to quote me 10x what their normal tolerances are after manual review."

NUT-QUOTE found that a drawing is needed: any tolerance tighter than the shop's ISO 2768-m needs one, and four dimensions do. It also found that PCBWay's and JLCPCB's terms forbid weapon-related parts. Gabriel decides the shop (ask PCBWay, or a local wire-EDM shop). This drawing serves either route. **Do not rename the part or reword anything to hide what it is.** Keep the current title and file names; Gabriel decides those.

## Input
- `docs/handoffs/NUT-QUOTE.md`, **section 4.2: the exact contents** (views, the four toleranced dimensions, the five notes, the title block). Follow it literally; section 3 gives the reasons.
- The current drawing: `C:\Users\gabri\OneDrive\PX2\Quotes\TriggerNut\PX2_TriggerNut_D2-steel.SLDDRW` (revision A) and its PDF.
- `docs/cad/CAD-D1.md` for how it was made; DESIGN_LOCK section 6.

## Work
1. Copy revision A's SLDDRW and PDF to `C:\Users\gabri\OneDrive\PX2\Quotes\TriggerNut\_archive\rev_A\` first (never delete).
2. Edit the drawing to revision B per NUT-QUOTE section 4.2:
   - one A4 sheet;
   - a 5:1 profile view and an edge view;
   - only the four toleranced dimensions (Ø3.02 ±0.01, 2.04 ±0.05 to the catch face, 7.62 ±0.05 to the nose end, thickness 6.62 ±0.05);
   - optionally the reference dimensions it names;
   - the five notes, word for word;
   - the title block filled as it says, revision B.
   Remove every other dimension, GD&T, finish symbol, the detail view and the process notes.
3. **Don't change the part (SLDPRT) or the STEP.** If a dimension can't be shown without changing the model, stop with needs_human.
4. Export the PDF (same file name, revision B) and check it page by page (read it back): every value matches section 4.2, and nothing else is dimensioned.
5. If the STEP or DXF would change, it doesn't: leave them.

## Rules
SolidWorks one job at a time; close documents you open (keep five or fewer open); save after each change. Touch nothing outside `C:\PX2work` and the OneDrive PX2 folder.

## Output
- The revision B SLDDRW and PDF in `Quotes\TriggerNut\`.
- `docs/cad/CAD-NUTDWG.md` (change log).
- `docs/handoffs/CAD-NUTDWG.md` with a table: each item of section 4.2, how it appears on the drawing, and a check that it does.

## Update (Gabriel, 12-03 22:30): the quote pack is ready to send
Gabriel emailed PCBWay support about their policy. Meanwhile he wants the quote ready in case they agree. He does any upload and quote request himself; **nobody else contacts, uploads to or requests anything from any shop.**
- Also write `C:\Users\gabri\OneDrive\PX2\Quotes\TriggerNut\ORDER_SHEET.md`, one page:
  - each PCBWay CNC form field and the value to pick, copied from `docs/handoffs/NUT-QUOTE.md` (the how-to-order table), including the hardening text for "Surface finish > Others" and the comment-box text (wire EDM with skim cuts);
  - the files to upload (STEP plus the revision B PDF) and the quantities to ask for (3 and 5);
  - the check list for when the parts arrive (hardness, the four dimensions).
- The pack is complete when `Quotes\TriggerNut\` holds the STEP, the revision B PDF and ORDER_SHEET.md, and revision A sits in `_archive\rev_A\`.
- SolidWorks: the coordinator saved copies of 7 documents that were open with unsaved flags at 23:00 (incl. this drawing) in `C:\PX2work\cad_scratch\unsaved_2026-12-03\`, then restarted SolidWorks. Start from the saved file on disk, not those copies.
