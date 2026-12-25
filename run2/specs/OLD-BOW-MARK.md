# OLD-BOW-MARK: Play says quietly that the older bow version is out of date there

## Why
BOW-JUMP (12-23) took the drawn bow's jump out of `p2_sized`. `p2_pick`, the older version kept for comparison (Gabriel 12-10: "stays selectable"), still jumps in Play when the string passes to the nut: its cocking table is solved with the string on the old |y| 10 plate edge, its hand-over on the teeth as built, 8.1 % apart in force. Its Play cocking forces are on the old seat too. Nothing on the page says so.

## Inputs to use, not re-derive
- `docs/handoffs/BOW-JUMP.md` (the two tables, the 1 % gate in `px2_twin/twin/handover_bow.py`: it already knows which build fails), the page's existing quiet marker with a click-to-explain note (`.acc-mark`, `px2_twin/web/3d/ranges.js`, `accuracy` rows of Play).

## Lock lines
DESIGN_LOCK "Gabriel's two rules" (honest; the look stays: a caveat is a quiet marker explained on click).

## Files
- Change: Play's page code, the pack's own flag if it is missing, one test, `docs/handoffs/OLD-BOW-MARK.md`
- Must not change: any number, any look on `p2_sized`, the build list

## Steps
1. The pack says whether the two tables agree (the gate's own result, not the build's name).
2. Where they don't, Play shows the existing kind of quiet marker beside the hand and string force; the click says in plain words what is old and by how much, and that `p2_sized` is the current bow.
3. A test on both builds: marker on `p2_pick`, none on `p2_sized`.

## Done when
Both builds pass that test and nothing else on the page changed.

## Size and budget
- Size: 1 agent-hour.
- Test budget: 10 min
- Memory class: browser
- needs_sw: none
- Audit tier hint: light

## Depends on
- BOW-JUMP merged.

## Out of scope; stop and park if
Re-solving `p2_pick`.
