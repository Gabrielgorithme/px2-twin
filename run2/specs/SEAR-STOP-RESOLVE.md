# SEAR-STOP-RESOLVE: the sear hitting its stop, solved once on today's sear

## Why
The last solve (SEAR-CAD, secant 200 MPa block, 408 N) is on the sear before its R0.75 step rounds: 292.4 MPa at the nose-dowel hole edge and 283 MPa at the nose-arm corner. On today's 338 MPa that is u 0.865 and 0.837. The rounds add metal there, so it should drop; nobody has solved it. One solve, no study.

## Inputs to use, not re-derive
- `docs/handoffs/SEAR-CAD.md` lines 130-165 (cases, spots, convergence); `docs/sear_cad/rb_field_s20/`; `docs/fe/sear_edge/` (today's sear STEP, sha adea466f).

## Lock lines
Ledger #23, #24. Sear all 7075, home-machined (`run2/lock/7_order_and_later.md`).

## Files
- Change: `docs/fe/sear_stop/`, its two effort rows if a test needs none changed, `docs/handoffs/SEAR-STOP-RESOLVE.md`
- Must not change: CAD, stop block, allowables

## Numeric rules
- u <= 0.85 target (#23); 338 MPa fatigue at 408 N, 460 MPa at 600 N.

## Steps
1. Same model and loads as SEAR-CAD's `secant stiff` 408 N and 600 N, on today's shape. Output: old -> new at the two spots and the foot.
2. Second density at any spot over u 0.6 that decides. Output: change in %.
3. Over 0.85: name the smallest round or metal that would fix it and the room there. No CAD edit.

## Done when
Both cases old -> new, the governing spot converged.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 5 min.
- Memory class: medium (solves on Winder)
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
Nothing to ask: an over-target result goes in the handoff as a proposed geometry task.
