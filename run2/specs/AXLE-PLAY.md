# AXLE-PLAY: the cam axle and the clamp's distance to the cam, with the limb's real free turn in the clamp

## Why
LIMB-PRESS opens the clamp's pocket by 0.10 mm at each end towards the mouth: the limb is pressed less, but it can turn more in its plane (shot 0.51 -> 0.82 deg without friction, 0.34 -> 0.60 with 0.15). AXLE-BEND (axle 26.1) held the limb without any free turn. A limb that turns more freely holds the axle's ends less.
The audit's note, word for word: `LIMB-PRESS` (2026-12-28T05:54, audit round 1 note): Before the opened pocket is drawn, rerun AXLE-BEND (dyn.py, axle 26.1) with the limb's free turn in the clamp. The handoff gives the extra lean (shot 0.51 -> 0.82 deg without friction, 0.34 -> 0.60 with 0.15) but not its effect on the axle: a limb that turns more freely holds the axle's ends less. Auditor's estimate, AXLE-BEND's static joint with that turn put in as free play: shot bending about 646 MPa at 0.5 deg -> 741 at 0.8 deg (u about 0.78 on 951.6 at 25 000 cycles; recorded 0.55 with no play). In a frictionless dry fire the clamp moves about 0.37 -> 0.40 mm towards the cam, against 0.40

## Inputs to use, not re-derive
- `docs/axle_bend/dyn.py`, `geometry.json`, `docs/handoffs/AXLE-BEND.md` (its limits, both stops, the variations); `docs/limb_press/press.json` (moment against turn for today, one-piece, opened 0.05 and 0.10); `docs/handoffs/LIMBCLAMP-ONE.md` for the lighter clamp's loads.

## Steps
1. Put the limb's free turn into dyn.py as a moment-against-turn curve from LIMB-PRESS, for today's clamp, one-piece, opened 0.05 and opened 0.10; friction 0 and 0.15. First show that zero play gives AXLE-BEND's numbers back.
2. Shot (190 gr) and dry fire, with today's clamp's loads and the one-piece clamp's: axle bending against 951.6 MPa at 25 000 cycles and 3150 once; the clamp's way towards the cam against 0.40 mm; limb strain at full draw against 0.77 %. Today's bow is in this table too: its limb already has 0.10 play.
3. If something is over (axle u 0.85, or less than 0.05 mm left to the cam in a dry fire): least disturbance first. The opening at 0.05 instead of 0.10 (LIMB-PRESS: u 0.67 against 0.60, still good), the axle a few tenths longer (nothing is bought yet; its floor in the bores is the stop), the clamp's face on the cam's side relieved. Same tools and set-ups. Give the final opening, axle length and tolerance.
4. On Winder beside it: LIMB-PRESS's open cross-check, `python -m docs.limb_press.ccx open:dry:0.7 open:shot:0.7`, with the final opening. Within about 10 % of `press.json` once scaled to the load, or say why not.

## Done when
One table old against new for shot and dry fire, the final opening, axle length and tolerance for BOW-EDITS-CAD, and the cross-check's two numbers.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full
