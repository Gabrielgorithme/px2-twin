# DRAW-STRETCH: how much the strings' stretch changes the draw curve, as an option beside today's

## Why
Gabriel 12-22: "what's needed for the twin to be accurate". The draw model uses strings that do not stretch; the reviews estimate about 2 % less force and 1.4 to 1.9 % less energy (`TWIN_ACCURACY` finding 5, S4). A scale reading is compared with this curve.

## Inputs to use, not re-derive
- `docs/reviews/TWIN_ACCURACY_2026-12-22.md` finding 5; `docs/strings/cad_string_path.md`; `docs/strings/CORD_STIFFNESS_2026-12-22.md` (slow drawing: EA 170 kN, 145 to 195).

## Lock lines
DESIGN_LOCK rule 1, "Design target and limits" (real limits), "Frozen and protected" (new values go in new presets).

## Files
- Change: the draw model (a new option, off by default), its tests, `docs/strings/DRAW-STRETCH/`, `docs/handoffs/DRAW-STRETCH.md`
- Must not change: today's result with the option off (bit identical), presets, limits, the page

## Numeric rules
- Limb strain 0.77 % at full draw, 600 N at the nut, 120 N at the hand: compared, not changed.

## Steps
1. The stretch option; EA very large gives today's curve. Output: difference in N.
2. Curve with EA 145, 170, 195. Output: force at brace, latch and rear stop, stored energy, limb strain, old beside new, simulated.
3. Effect on shot energy and on each limit above. Output: one table.
4. Proposal: on by default in the twin or not, with what would move. Output: three lines; the switch itself is not made here.

## Done when
The effect is a computed number at two step sizes and the coordinator can decide the default.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 15 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- SHOT-FREE-TIP: same string and tip model.

## Out of scope; stop and park if
A real limit is crossed with the option on.
