# TRIG-STOP-TRIM: the trigger travels far enough that the sear can never jam against it, whatever the build tolerances

## Why
Approved by Gabriel 12-21 21:10 (G1, through px2-asker): asked "Are you okay for trimming about 0.13 mm off the over-travel side of the stop-bolt window in TriggerLeft and TriggerRight, for purpose of the sear never jamming on the trigger after a shot?", he picked "Yes, trim both halves".

TRIG-INSERT (12-21): after the shot the roller needs 19.82 deg of trigger travel and the stop comes at 20.56 deg: 0.74 deg of margin, against a worst build of 1.06 deg. At the bad end the sear stops on the trigger and cannot be re-cocked.

## Inputs to use, not re-derive
- `docs/handoffs/TRIG-INSERT.md` section 4 (stack, option a), `docs/cards/TRIG-INSERT_margin.png`.
- TRIG-TOL-REAL's recommended rest: a rest set 0.1 deg firmer uses 0.1 deg of this margin.

## Lock lines
`run2/lock/3_trigger.md`; `run2/lock/6_solidworks.md`; his answer to G1, quoted under Why.

## Files
- Read: above
- Change: `TriggerLeft.SLDPRT`, `TriggerRight.SLDPRT` (over-travel flank of the stop-bolt window only), `docs/cad/TRIG-STOP-TRIM/`, `docs/handoffs/TRIG-STOP-TRIM.md`
- Must not change: the rest flank; pivot, block pocket and blade; any other file; `cad_sync` accepts

## Numeric rules
- Margin over the worst stack: more than 1.06 deg (derived, TRIG-INSERT section 4)
- Ledger #33, real limit: internal corners >= R1.1 (R0.6 minimum)

## Steps
1. Note the backup path and hashes. Edit the original sketch's flank dimension by about 0.13 mm on both halves, fully defined. Output: old -> new dimension.
2. Measure on the meshes: stop angle, rest angle, wall left beside the window. Output: stop >= 21.5 deg, rest unchanged within 0.02 deg.
3. Interference over the whole trigger swing. Save, reopen, read back. Output: hashes; only two files changed.

## Done when
Stop at 21.5 deg or more, margin above 1.06 deg, rest and latch numbers unchanged, both halves read back.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 5 min.
- Memory class: sw
- needs_sw: edit (saves his CAD; this PC only, the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- TRIG-SELFHOLD: it may change the same two trigger halves; re-read the over-travel margin on its result first

## Out of scope; stop and park if
A wall under 1.5 mm, a changed rest, or an interference: restore the backup and park.
