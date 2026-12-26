# HOLDER-CAD: the stronger rear limb holders in his CAD

## Why
His rear limb holder yields a little at two thin places in a dry fire and just reaches yield in a normal shot (HOLDER-SLIP 12-26, simulated). More metal there is cheap and easy to machine, so it goes in without asking (Gabriel 12-21) and he sees old against new after.

## Inputs to use, not re-derive
- `docs/handoffs/HOLDER-SLIP.md` (shape `t1r2e`), `docs/handoffs/HOLDER-SHARE.md` (holes)

- **Gabriel 12-26, through px2-asker: yes to the pin** ("Yes, the pin", the coordinator's recommendation). Draw HOLDER-SHARE's `m8l`: the middle M4 becomes one 8 mm m6 hardened dowel, holes and chamfers as its "For HOLDER-CAD" lists. First check whether a stock 8x10 or 8x12 dowel fits and holds as well as half of an 8x24: a stock length needs no cutting of hardened steel. The riser's middle hole changes with it.

## Lock lines
`run2/lock/6_solidworks.md`; DESIGN_LOCK "Do it without asking"; correct the original sketch or feature, never stack one on top; editable named round dimensions; internal corners at least R1.1.

## Files
- Change: his two rear limb holders (both sides), and the riser's holes only if HOLDER-SHARE says so; backup first
- New: `docs/cad/HOLDER-CAD/` (read-back, `old_new.png`), its handoff with the `cad_sync` accept commands for the coordinator

## Steps
1. Read-back, backup, then rehearse on a copy.
2. Edit; both sides correct; 0 rebuild errors; mass old against new.
3. Clearances over the whole draw and the shot's ringing: the front end to the riser (0.9 mm expected) and to the limbs (2.0 mm expected); the screws still have at least 4 mm of thread.
4. Machinable: every inside corner, tool reach, stock thickness.
5. If the saved shape differs from the solved one, solve it once more.
6. The assembly note says the holder's M4x8 screws are 12.9 with threadlocker (8.8 is over its limit); check that the order list says so too.
7. One picture, old against new, no codes in it.

## Done when
Saved, clean rebuild, clearances and picture in the handoff.

## Size and budget
- Size: 2 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A clearance is under 0.5 mm, or the outside look changes by more than the 1 mm.
