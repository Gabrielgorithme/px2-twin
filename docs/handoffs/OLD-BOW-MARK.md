# OLD-BOW-MARK: Play marks the older bow version's out-of-date cocking forces; p2_sized is unchanged

## Result (session 1, 2026-12-23)
Status: ready.
- In Play on `p2_pick`, the "draw force" and "hand force" read-outs (bar under the 3D view) each carry the page's small
  grey "≈". A click opens the note numbers already use: older bow version, cocking table made with the string 10.0 mm
  off centre, string forces 8.1 % apart where the two calculations meet (simulated), so the drawn bow jumps; the
  current bow is `p2_sized`. Another click, a click elsewhere or Escape closes it.
- The mark comes from the cocking pack's own check (`handover_bow.joined` false with a number in `off_by`), not from the
  build's name. 8.1 % and 10.0 mm are read from the pack.
- `p2_sized` passes the check: no mark, same labels, same cell heights. No number, simulation or pack changed.
- Seen working on the real `p2_pick` page with all its own packs, at 1600 x 1000 and 390 x 844: the mark can be clicked
  and the note is on top and inside the screen.

Auditor, check first: `bowGap` in `px2_twin/web/3d/toy/mode.js`, `gapMark` in `ws/play2d.js`, then the test's pack swap.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| p2_pick, hooks table against hand-over table, string force | 8.1 % | 1 % (the pack's gate) | fails: marked | simulated | cocking pack `handover_bow.off_by` |
| p2_sized, same | 0.17 % | 1 % | passes: no mark | simulated | same |
| Read-out cell height with / without the mark | 58.1 / 58.1 px | equal | - | read from the page | `test_out_of_date_cocking_forces_are_marked` |

## Decisions
- 2026-12-23 Decided: the note opens in the numbers' existing click note (`ranges.js`, now callable through
  `toggleNoteAt`); alternatives: inline after the mark (the cell is about 100 px wide), Play's strip note (it is cut off on a
  phone and its text did not wrap).
- 2026-12-23 Decided: the marks sit on the read-out bar only. The gauge at the lever's grip shows only while the lever is
  held, when nothing else can be clicked.
- 2026-12-23 Decided: a build with no hand-over table (`off_by` null) gets no mark: the pack compared nothing.
- 2026-12-23 Decided: in the test, `p2_pick`'s page gets its own cocking pack and `p2_sized`'s other Play packs.
  `p2_pick`'s others took 760 s to bake here and do not touch the mark. The all-real page was checked by hand, once.
- 2026-12-23 Decided: "the current bow" is a constant in `play2d.js` (`p2_sized`), as elsewhere in the page's code.

## Next steps
None.
