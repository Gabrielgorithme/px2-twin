# NUT-CATCH-REAL: does a nut catch that sits 0.10 mm proud really squeeze the string and hang the release, or is that the simulation

## Why
TRIG-TOL-REAL (12-22): in draw sh13 (nut catch about 0.10 mm proud, one draw in 28) the string is squeezed 2.36 mm at cocking at mu 0.30, and at 408 N, mu 0.30 the release does not finish, at rests -0.80 and -1.00. The all-worst `latch` corner also fails to release at 331 and 408 N, mu 0.30 (rest -0.80). If real, that build latches badly or hangs at the shot. The nut is ordered and frozen.

## Inputs to use, not re-derive
- `docs/handoffs/TRIG-TOL-REAL.md`, `docs/trig_tol_real/` (`make_spec`, draws, corners); `docs/handoffs/SEAR-BUSH.md`, `SEAR-MARGIN.md`; `docs/sear_cad/release_lock/` (release by lubricant and shot momentum).

## Lock lines
`run2/lock/3_trigger.md` (nut frozen; grease or MoS2 on the sear's nose dowel and pivot).

## Files
- Read: above
- Change: `docs/nut_catch_real/`, `docs/handoffs/NUT-CATCH-REAL.md`, one card only if something changes for Gabriel
- Must not change: his CAD, the nut, any limit, the tolerance bands (unless a source shows one is wrong: then say so, old and new)

## Numeric rules
- Ledger #33 and the lock's latch rows for the catch; string force 331-408 N for the function, 517 / 600 N for strength
- mu 0.05 (greased, his procedure) and 0.30 (dry steel, worst case)

## Steps
1. Re-run sh13 and the `latch` corner with two step sizes and with string compliance and contact stiffness varied. Output: squeeze and release per case; artefact or real.
2. If it stays: sweep the catch height from nominal to 0.15 mm proud at mu 0.05, 0.15 and 0.30. Output: the height where latching and release start to fail, per friction.
3. Where the height comes from: the share of nut face, pivots, dowel and sear. Output: chance over the draws, and what each bought or milled part adds.
4. The simplest remedy that leaves the nut alone (sear side, a selected dowel, an eccentric bush setting), with its effect on hold and pull. Output: one recommendation, not applied.
5. One check for him with calipers or a feeler on the delivered nut before the first full cocking, with a pass value, written as a line BUILD-DOCS-FIX or CUT-GATE can take over.

## Done when
Real or artefact is settled with the numbers, the failing height is known, and there is one measurable check and one remedy.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 5 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- TRIG-TOL-REAL: its draws and tools.

## Out of scope; stop and park if
The remedy needs a changed nut (a paid part), or the greased case (mu 0.05) fails at a height the nut's drawing allows.
