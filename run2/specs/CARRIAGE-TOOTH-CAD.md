# CARRIAGE-TOOTH-CAD: the carriage tooth gets its gap back when folded

## Why
CARRIAGE-TAPE-CAD left 0.026 mm between the tooth's foot (`PlateSliderV3`, `_M`) and the floor of `MidPlateV2`'s folding pocket, with the carriage folded and pushed 0.10 to one side. One 0.05 milling error makes it rub, and the cure so far is an ink check and a stone at the bench. A little off the tooth in the CAD removes that. Strength is there (the notch is at u 0.42). Geometry done without asking (lock, 12-21); shown after with the next picture.

## Inputs to use, not re-derive
- `docs/handoffs/CARRIAGE-TAPE-CAD.md` (gaps table, scripts `gaps.py`, `cord.py`, `fe_final.py`, `px2_save.py` in `docs/cad/CARRIAGE-TAPE-CAD/`), `docs/cad/CAR-W_design.md` section 3
- the save helper of HANDLE-LIP-CAD in `tools/sw/`: use it for every save that touches PX2

## Files
- Change in his CAD: `PlateSliderV3`, `PlateSliderV3_M`; assemblies only if they ask for it; `docs/cad/CARRIAGE-TOOTH-CAD/`, change records with their lines in `classification.json`; bench sheet section 9 step 7
- Must not change: every other file (hashes), the folding pocket and its web, the lane 2.25, the full width 6.10, the seat channel along the string, his visible edges

## Steps
1. On a copy: 0.10 off the tooth's outer face, by the dimension that sets the tooth's thickness, or only near its foot if the whole face moves the string's round where that costs something. Pick the one that leaves the string's place, the round's R1.5 and the cutter alone, and say why.
2. Measure: tooth foot to pocket floor folded, centred and pushed 0.10 (aim 0.10 left when pushed), string to the window's post (not less than today), tooth to nut.
3. One solve of each plate at the design load: nothing over 0.85, the tooth's notch named.
4. On his files, backup, saved one by one, 0 errors, cams in place. The ink check on the bench sheet stays, the stoning goes if the gap is there.

## Done when
Saved with 0 errors, at least 0.10 left in the worst position, both solves in the handoff.

## Size and budget
- Size: 1 agent-hour. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: light

## Out of scope; stop and park if
It takes a new cutter or set-up.
