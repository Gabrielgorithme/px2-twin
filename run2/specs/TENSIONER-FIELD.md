# TENSIONER-FIELD: the twin shows the Tensioner's stress on his current part, at the build's knob setting

## Why
MARGIN-SWEEP lists the twin's Tensioner rows as stale (old 15 747 mm3 shape, knob (c), 154 gr). TENSIONER-RESOLVE left its solves unexported on purpose.

## Inputs to use, not re-derive
- **Solves of his current part only: TENSIONER-SLOT-NOSE** (`docs/fe/inputs/Tensioner_2026-12-22_nose.step`, 21310.4 mm3, `docs/tens_resolve/slot_nose/results.json`), on CAD-RESYNC-NEXT's mesh. FILLET-REJUDGE's and TENSIONER-CORNER's solves are older shapes (coordinator 12-22).
- Delete the temporary Tensioner lines in `tests/test_fe_export.py::test_tensioner_and_limbclamp_sit_on_the_final_cad` (coordinator 12-22) and the 2.65 mm Tensioner exemption in `tests/test_fe_bow.py`: the 0.5 mm limit applies again.
- `docs/margin_sweep/REPORT.md` "Stale rows"; `data/fe_fields/manifest.d/TENSIONER-RESOLVE.json` (`solved_not_exported`).

## Lock lines
`run2/lock/1_core.md` (search "approximate"); the look is locked at `twin-look-2026-12-09`.

## Files
- Read: above; `tools/fe` export code
- Change: `data/fe_fields/Tensioner/`, `data/fe_fields/manifest.d/TENSIONER-FIELD.json`, `docs/margin_sweep/REPORT.md` (Tensioner rows), `docs/handoffs/TENSIONER-FIELD.md`
- Must not change: `manifest.json`; the colour scale; other parts' fields; any test value the new field does not explain

## Numeric rules
- Ledger #24, real limit: 7075-T6 yield 460 MPa (one-off loads), fatigue 338 MPa (25 000 cycles)

## Steps
1. Export the shot field (190 gr, E37, knob (b)) and the dry-fire field at 3481 N if solved, else at the highest load TENSIONER-SLOT-NOSE solved, naming it. Output: files and manifest.d entry with allowables 338 / 460.
2. Move the superseded fields to `_archive/`, or mark them superseded if a test reads them. Output: list.
3. Update MARGIN-SWEEP's Tensioner rows. Output: old against new.

## Done when
The twin's Tensioner fields come from the current part; no stale Tensioner row is left in MARGIN-SWEEP; peaks shown equal the solve within 0.1 %.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 20 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- TENSIONER-FILLET-REJUDGE: exports that task's solve.
- ALLOWABLE-7075: both write the 7075 allowables of the twin's fields and rows.

## Out of scope; stop and park if
A field needs a look change, or a pinned test value moves for a reason the new part does not explain: park.
