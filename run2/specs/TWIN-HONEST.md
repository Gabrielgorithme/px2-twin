# TWIN-HONEST: the page never looks safer or faster than the design tables

## Why
Gabriel's first rule, and his 12-22 focus on an accurate twin. A review recomputed the simulators by hand and found them right, but the page kinder than the design tables: the cam at u 0.57 to 0.70 on yield where fatigue says 1.02, the cable knob at 0.29 where its lip is at 0.91, dry-fire "peak" loads at about half the real peak, and only an upper estimate of the bolt speed.

## Inputs to use, not re-derive
- `docs/reviews/TWIN_NUMBERS_2026-12-22.md` findings 1 to 7 and `docs/reviews/TWIN_FIRSTSHOTS_2026-12-22.md` section 4 items 1, 2, 4, with file and line. Read, not run: check each on today's main first.
- Design tables: `docs/cam_stronger/`, `docs/dryfire/rejudge/table.md`, `docs/allowable_7075/`.

## Lock lines
DESIGN_LOCK rule 1 (honest numbers), rule 2 (look locked: caveats are a quiet marker explained on click), "Design target and limits".

## Files
- Change: `px2_twin/effort/`, `px2_twin/core/targets.py`, `px2_twin/web/3d/` labels and readouts, their tests, `docs/handoffs/TWIN-HONEST.md`
- Must not change: limits, allowables, the look, simulators' results

## Numeric rules
- Ledger #23, #24 (460 yield, 338 fatigue at 25 000 cycles), #28.

## Steps
1. Fatigue: one row per shot-loaded 7075 part at 338 MPa, for 190 gr and limb E 37; the page shows the worse of yield and fatigue. Output: table old u / new u.
2. The knob's lip: its own row from the contact solve, or a marker on the knob's field saying the lip is left out. Output: which.
3. Dry fire: the "peak" is the highest value on the timeline. Output: page value against the data's maximum.
4. Bolt speed: best estimate with its range beside the upper estimate, for each bolt, with needle-bearing friction instead of a plain pin. Output: per bolt, both numbers and the source.
5. Cam axle to cam axle distance as a readout; the design case (limb E 37, 190 gr; dry fire cord EA 313) named where stresses are judged; hand force from the hooks curve; the old labels of finding 7. Output: list.

## Done when
Every number the review names agrees between page and design table, or carries a marker that says why not, each with a test.

## Size and budget
- Size: 2.5 agent-hours.
- Test budget: 25 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- CAD-RESYNC-NEXT, TWIN-LABELS: same rows and labels.

## Out of scope; stop and park if
A check turns red because a part is really over: report it, never soften it.
