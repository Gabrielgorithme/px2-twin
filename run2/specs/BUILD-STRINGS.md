# BUILD-STRINGS: how to make the strings at home so they behave like the ones in the twin

## Why
Promised to Gabriel 12-22 after the cord research: he makes his strings from Dynaflight 97 (he has it) and does not want to measure stiffness at home. The twin's numbers assume a cord that is twisted a certain way and already bedded; nothing in the build documents says so. Docs only.

## Inputs to use, not re-derive
- `C:/PX2work/run2_state/fresh_eyes_1222/CORD.md` (twist, pre-stretch, creep, sources), `docs/strings/CORD_STIFFNESS_2026-12-22.md`, `docs/handoffs/DRAW-STRETCH.md`, the string and cable lengths, strand counts and seats of today's design (`docs/handoffs/STR-SEAT*`, `docs/procurement/SHOPPING_LIST.md`).
- `docs/trigger_hw/bench_sheet.md`, `docs/established/`.

## Files
- Change: `docs/strings/BUILD_STRINGS.md` (new, one page), one line in `SHOPPING_LIST.md`'s assembly notes and one in the bench sheet pointing to it, `docs/handoffs/BUILD-STRINGS.md`
- Must not change: any design number

## Steps
1. One page, in the order he works: strands and length to cut (with the length lost to twist and serving), loops, turns of twist for the string and each cable, serving, bedding pulls (how many, how hard, with what he owns), final length to check and by how much it may differ.
2. Bedding rig: loads and how to hold them safely. Every load against what the cord and the loops stand; say which number is sourced and which assumed.
3. What he will see if a step is skipped (softer, drifting strings, brace that moves), and how twisting in or out corrects a string that is a little long or short: mm per turn, for his string.
4. Add to the bench list: speed of the 190 gr bolt over a chronograph on the first shots, and what it says about the twin (one number to write in).
5. The strength of the cord in the dry-fire case is not re-judged here; quote it.

## Done when
He can make and bed the string and the two cables from one page, every number labelled `assumed`, `simulated` or `measured` with its source.

## Size and budget
- Size: 1 agent-hour.
- Test budget: 5 min
- Memory class: light
- needs_sw: none
- Audit tier hint: full

## Depends on
- nothing open

## Out of scope; stop and park if
A home stiffness test (Gabriel 12-22: not wanted), buying anything.
