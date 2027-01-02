# CAD-RESYNC-BAR: the new tensioner bar reaches the twin

## Why
TENS-BAR-CAD replaces the tensioner bar in his CAD (Gabriel's yes, 1 January 2027, 22:49). The twin shows the old one.

## Inputs to use, not re-derive
- `docs/handoffs/TENS-BAR-CAD.md`, `docs/handoffs/TENS-TOPO.md`, `docs/handoffs/CAD-RESYNC-REAR.md` (how the last read was done).

## Steps
1. One read of the bow, new mesh set, masses old against new; any other shape change listed by part.
2. Bar, knobs, screws and cables in the twin: cable in the groove through the whole cycle, nothing touches.
3. Stress pictures and Effort rows of the bar from TENS-TOPO's own solves (ringing, shots, contact), on the saved shape where it is within 0.05 mm of them.
4. Tests that pin the bar pass, or have their pins shown old against new.

## Lock lines
None beyond the standing rules.

## Files
- Change: mesh set, records, rows and pictures of the bar, handoff
- Must not change: his CAD, the twin's look

## Numeric rules
Design target 0.85, simulated. The edge of the bar's knob holes shows 0.91 in a dry fire, accepted by Gabriel on 2 January 2027: show it as it is, with the quiet marker.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 1.5 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: edit. Audit tier hint: full.

## Depends on
- TENS-BAR-CAD: the saved part

## Out of scope; stop and park if
New studies. A shape change that nobody made on purpose.

## Also (2027-01-02)
`StopBlock98A` may have got a lip (STOP-LIP-CAD, `docs/handoffs/STOP-LIP-CAD.md`): take it in the same read, its clearance to the sear and the new bar, its strain rows. Parts made with the map tool: its default is now the right cam.
