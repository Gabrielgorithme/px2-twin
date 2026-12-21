# KNOB-M6X20-CAD: both CableKnob screws are M6x20 countersunk in his CAD, as bought

## Why
DRY-FIX (12-13) moved the washer and nut 2.5 mm down with the knob face, so the screw becomes M6x20; the CAD still has M6x16. A follow-on of a change he approved, so no new question (12-21 proposal, item 2).

## Inputs to use, not re-derive
- `docs/handoffs/DRY-FIX.md:24-25,133,142`: M6x20 gives 5.0 mm in the nut, tip 1.4 mm below it, nothing within 3 mm.
- Shopping list K17: M6 x 20 countersunk, 10.9 or 12.9. Stress rows for M6x16: `docs/as_size/hand_checks.json:211`.

## Lock lines
`run2/lock/6_solidworks.md` (backup, save, read-back); `docs/cad/toolbox/CAD_TOOLBOX.md`.

## Files
- Read: above
- Change: the two knob screw instances in his assembly (screw size only), `docs/cad/KNOB-M6X20/`, `docs/handoffs/KNOB-M6X20-CAD.md`
- Must not change: CableKnob, Tensioner (he edited it on 12-21), washers, nuts, mates other than the screws'; `cad_sync` accepts

## Numeric rules
- Ledger #19, guideline: 0.2 mm between moving outlines

## Steps
1. Note the orchestrator's CAD backup path and the hashes of the files to be saved.
2. Change both screws; rebuild; What's Wrong empty. Output: before and after screw length, thread engagement, tip position.
3. Interference and smallest gap over the knob's whole slot, both sides, against carriage, risers, cables. Output: table, mm.
4. Save, close, reopen, read back. Output: hashes before and after; only the intended files changed.

## Done when
Both screws read back as M6x20, no interference over the knob's range, no other file changed.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 5 min.
- Memory class: sw
- needs_sw: edit (saves his CAD; this PC only, the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
His assembly is open with unsaved work, an interference appears, or a mate must be rebuilt: restore the backup, stop and park with a picture.
