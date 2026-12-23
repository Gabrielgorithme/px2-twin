# CUT-GATE: it is written, part by part, what may be cut and what still blocks

## Why
Precut item 10 and audit 12-21: parts are cut only when the twin matches the CAD and each open margin is closed or accepted by Gabriel.

## Inputs to use, not re-derive
- CAD-RESYNC-NEXT's result; `python -m px2_twin.cad_stale`; `data/cad_sync/pending/`; `C:/PX2work/run2_state/FOLLOW_UPS.md`; the handoffs of this queue; `docs/mfg/`.

- `docs/reviews/LOADPATH_CHECK_2026-12-22.md`: the cam bore has no bearing fit yet (maker R6, 9.975 to 9.984 mm, against the lock's ">= dia 10" for his expanding pin); all eight riser M4x18 in 12.9 at about 3 N·m with a witness line.

## Lock lines
DESIGN_LOCK "Design target and limits"; `run2/lock/7_order_and_later.md`.

## Files
- Read: above
- Change: `docs/mfg/CUT_GATE.md` (new), `docs/handoffs/CUT-GATE.md`
- Must not change: everything else

## Numeric rules
- Ledger #23, design target: u <= 0.85 (u < 1 is the fail line)
- Ledger #24, real limit: 7075-T6 yield 460 MPa (one-off loads), fatigue 338 MPa (25 000 cycles)
- Ledger #28, real limit: one dry fire, no yield and no fracture; its load case waits for Gabriel (G3)
- Ledger #33, #33b

## Steps
1. `cad_stale` and open refusals. Output: both lists, expected empty.
2. Table of machined parts: CAD hash, governing u with its load case, machining note, what blocks. Output: ready / blocked per part.
   - Machining note for the safety (SAFE-REAL): hole in the plate and pocket in TriggerLeft to +-0.05 mm; at +-0.1 Safe refuses in about 18 % of builds. Bench test 7a before the bow is used.
3. The questions still with Gabriel. Output: one line each, plain words.

## Done when
Every machined part is ready or blocked with one reason and the task or answer that unblocks it.

## Size and budget
- Size: 0.5 agent-hours.
- Test budget: 5 min.
- Memory class: light
- needs_sw: none
- Audit tier hint: light

## Order to respect
- The cams stay blocked until CAM-STRONGER and the CAD edit after it are done.
- The delivered nut's catch is gauged before the sear's nose-dowel holes are drilled (NUT-CATCH-REAL). If its remedy is ever used (holes about 0.10 mm lower), the wall and stress at that hole are checked first (SEAR-EDGE: u_f 0.745 there).
- The files in `OneDrive\PX2\STEP` are older than his CAD and the run does not renew them (Gabriel 12-22: "Don't export for machining"): the table says "from his CAD, not from the STEP folder" and names the stale files.

## Depends on
- CAD-RESYNC-NEXT: the last read of his CAD.
- BUILD-DOCS-FIX: the bench sheet the parts are fitted by.
- DRYFIRE-REJUDGE: the dry-fire margins.
- PLATE-CORNER-FILLET: the carriage plates' weak corner.
- ALLOWABLE-7075: the allowable each u is read against.

## Out of scope; stop and park if
This task reports only: it accepts no margin and closes no question.
