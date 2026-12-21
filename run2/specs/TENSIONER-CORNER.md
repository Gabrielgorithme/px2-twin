# TENSIONER-CORNER: the Tensioner's rear corner is reshaped so that a dry fire stays under the design target

## Why
Same standing rule (Gabriel 12-21: "we should do geometric improvement to part strength whenever it's possible, not much harder to machine and buys some margin"). With his 3.5 mm fillet the peak moved to the lower edge of the plate's R2 rear corner: u 0.88 / 0.95 / 1.02 on 460 MPa at DRYFIRE-EA-LOAD's peaks 3005 / 3245 / 3481 N (134.5 MPa/kN; coordinator's arithmetic). A normal shot is fine (u 0.54).

## Inputs to use, not re-derive
- `docs/handoffs/TENSIONER-FILLET-REJUDGE.md` ("Next steps" b) and `docs/tens_resolve/fillet/` (`cases.py`, `build_step.py`): a larger plan radius than R2, or its lower edge rounded; HandleLeft's front end stands 0.07 mm behind the start of that corner.
- `docs/handoffs/DRYFIRE-EA-LOAD.md`: the loads.

## Lock lines
`run2/lock/2_build.md` (search "Tensioner", "Dry fire"); `run2/lock/6_solidworks.md`; DESIGN_LOCK "Design target and limits".

## Files
- Read: above
- Change: `Tensioner.SLDPRT` (rear corner only), the handle's front corner only if the new radius needs it, `docs/tens_resolve/corner/`, `docs/cad/TENSIONER-CORNER/`, `docs/cards/TENSIONER-CORNER_done.png`, `docs/handoffs/TENSIONER-CORNER.md`
- Must not change: his root fillet, the knob slot, the wing; any other file; `cad_sync` accepts

## Numeric rules
- Ledger #23, design target: u <= 0.85; #24, real limit: yield 460 MPa, fatigue 338 MPa; #28, real limit: one dry fire without yield (load case with Gabriel)
- Ledger #19, guideline: 0.2 mm between moving outlines

## Steps
1. Compare three or four shapes he can mill with the same tool and set-up: larger corner radius, lower edge rounded, both. Same loads and mesh as the fillet study. Output: MPa/kN per shape, the room left, what the milling adds.
2. Pick the smallest edit that brings 3245 N to u 0.85, and 3481 N too if there is room. Check that the peak has not moved to a worse place, and the shot's fatigue.
3. On copies: draw it, interference over the knob's and the handle's ranges.
4. Apply to his CAD: note the backup path and hashes, edit, save, reopen, read back.
5. One picture for him, old against new, in the builder prompt's quick style.

## Done when
The saved Tensioner's worst place is known at the three loads, under 0.85 where the room allows it, with nothing touching and only the intended files changed.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 10 min.
- Memory class: heavy
- needs_sw: edit (saves his CAD; this PC only, the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- TENSIONER-FILLET-REJUDGE: the current part, its STEP and its solve.

## Out of scope; stop and park if
It needs a new set-up, a tool he does not have, or a clearly harder part: stop before the CAD edit and park with the comparison.
