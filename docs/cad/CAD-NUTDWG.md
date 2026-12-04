# CAD-NUTDWG change log: trigger nut drawing, revision B (2026-12-04)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-NUTDWG_run2_round2.zip`. Snapshot:
`data/cad_snapshots/2026-12-04_CAD-NUTDWG_drawing.json`. Contents: `docs/handoffs/NUT-QUOTE.md` section 4.2.
Read-back table and decisions: `docs/handoffs/CAD-NUTDWG.md`.

## Files
| file | change |
|---|---|
| `Quotes\TriggerNut\_archive\rev_A\PX2_TriggerNut_D2-steel.SLDDRW` and `.pdf` | revision A, copied in attempt 1 before any edit (SHA-256 7388b8cd..., 53c80c04...) |
| `Quotes\TriggerNut\PX2_TriggerNut_D2-steel.SLDDRW` | **replaced by a fresh revision B drawing**, same file name (SHA-256 f4baeb7a...) |
| `Quotes\TriggerNut\PX2_TriggerNut_D2-steel.pdf` | revision B export, one A4 page, black and white (SHA-256 4da39241...) |
| `Components\NutV2.SLDPRT`, the STEP, the DXF | unchanged (hashes identical before and after) |
| `Quotes\TriggerNut\ORDER_SHEET.md` | unchanged since attempt 1 |

## How revision B was built (coordinator option a)
1. `NewDocument` from the default drawing template, `SetupSheet5` with `a4 - iso.slddrt` (A4 portrait, the format's
   own orientation), sheet scale 5:1.
2. Profile view: `*Top` of NutV2 (the part's `*Front` shows the edge; Sketch1 is on the part's Front plane but the
   part's named views were redefined). Edge view: projected to the right of the profile.
3. Four **drawing reference dimensions** (RD...), none from the model: bore diameter on the bore edge; bore edge to
   the catch-face edge (`Line41`, a point-to-line distance, so square to the face: 2.0403); bore edge to the nose-end
   edge (`Line40`: 7.6217); the two face edges in the edge view (6.625). Edges were found by geometry in
   `GetVisibleEntities2`. Symmetric tolerance through `IDimension.SetToleranceValues`, 2 decimals.
   Value overrides: Ø3.02 (model 3.000) and 6.62 (model 6.625). 2.04 and 7.62 are the model values rounded.
4. One note with the five notes of section 4.2, 3 mm Century Gothic, wrapped by line breaks only.
5. Title block (sheet format, inside this drawing only): material field `$PRPSHEET:"Material"` replaced by the text
   `D2, 58-61 HRC`; the "unless otherwise specified" block now reads `DIMENSIONS ARE IN MILLIMETERS` /
   `TOLERANCES: ISO 2768-m` (the `SURFACE FINISH:`, `LINEAR:`, `ANGULAR:` lines removed); the `FINISH:` label and the
   `DEBURR AND BREAK SHARP EDGES` box text blanked; drawing custom property `Revision` = `B`. File-name text reduced
   from 6.35 to 4.5 mm so it no longer runs into the material field. Title (`PX2 trigger nut, tool steel`, from the
   part's Description) and file name unchanged.
6. PDF exported with "export in colour" off for the export only (the user setting was restored), so the overridden
   dimensions don't print magenta.
7. Saved after each step; two documents open at most (NutV2 and the drawing); `whats_wrong` empty; both closed at the
   end, the part without saving (its save flag was False).

## Known leftovers
- The notes are attached to the edge view (they were inserted while it was active). Moving that view moves the notes.
  Deleting and re-inserting them by API was not tried: annotation deletion by API is what crashed attempt 1.
- The PDF still carries the "SOLIDWORKS Educational Product" line (licence, not the drawing).
