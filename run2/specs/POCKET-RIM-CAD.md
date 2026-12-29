# POCKET-RIM-CAD: the folding pocket's rim clears the right carriage plate

## Why
CARRIAGE-TOOTH-CAD found that at the end of the fold (104.1 degrees), carriage pushed 0.10 aside, the right plate's 1.0 round passes the rim of `MirrorSliderBody_MidPlateV2`'s folding pocket with 0.073 mm; one 0.05 milling error leaves about 0.02. The round stays: it is at the governing corner (u 0.78). A little off the rim there is enough. Geometry done without asking (lock, 12-21).

## Inputs to use, not re-derive
- `docs/handoffs/CARRIAGE-TOOTH-CAD.md` with its gap script and `docs/cad/CARRIAGE-TOOTH-CAD/`; `docs/handoffs/PLATE-CAD.md` (the plate's pocket, web and governing spots)
- `save_watched` in sw2025's cad_tools (or `tools/sw/save_watch.py`) for a save of PX2, if one is needed

## Files
- Change in his CAD: `MirrorSliderBody_MidPlateV2`; its left twin only if the same place is close there too, or if the two must stay mirror images; `docs/cad/POCKET-RIM-CAD/`, change records with their lines in `classification.json`; bench sheet section 9 step 7
- Must not change: every other file (hashes), the pocket's depth 2.65 and its web, the lane, rounds and tooth of the carriage plates, his visible edges

## Steps
1. On a copy: move the pocket's own outline outward at that spot, in its own sketch, just enough for 0.15 pushed; same cutter, same pass, no added operation (his rule for edges, 12-28). Only if the outline can't move there: a local bevel, if the plate already gets one with that cutter in the same set-up. Internal corners R1.1 or more.
2. Measure the whole fold, both sides, centred and pushed 0.10: list every gap under 0.15, not only the smallest, so that no third one hides behind this one. Fix what the same small outline move fixes; report the rest.
3. If the moved rim is within 5 mm of a spot over u 0.6, one solve there: not over 0.85 and not worse than now by more than 0.02.
4. On his files, backup, 0 errors, cams in place. Old against new in one line, no picture needed.

## Done when
Saved with 0 errors, no gap under 0.10 over the whole fold with the carriage pushed 0.10, or the ones left named with why.

## Size and budget
- Size: 1 agent-hour. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: light

## Out of scope; stop and park if
It needs a new cutter or set-up, or the plate's margin drops.
