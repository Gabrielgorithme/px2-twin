# TOY-HANDLE: grab the folding handle in Play and fold it

Gabriel, 2 January 2027, after hearing that the handle only folds with the cocking arm, to "Grabbing the handle and folding it with the mouse could be added ... Do you want that?": **"Yes"**. A small job: one part to grab, no study.

## What he gets
In Play (`?play=1`), mouse or finger on the handle's grip: grab, drag, let go, like the cocking arm and the trigger.
- It moves on the motion that is there: the four-bar, key and lever of `twin/fold_rule_<mesh>.json` (`checks/handle_fold.py`), both ways, between its two ends. No new motion, no new rule file.
- Let go between the ends: it settles at the nearer end and the key goes home. At an end it stays.
- Untouched, everything is as today: the arm's swing folds it. A handle he folded by hand stays folded when the arm comes home, until he unfolds it or presses Reset.
- Handle and arm never pass through each other: with the arm out, the handle stops before it, with the margin `handle_fold.py` uses (2 mm). A handle that is down when he swings the arm still folds out of the way, without a jump.

## Steps
1. Read how `px2_twin/web/3d/toy/input.js`, `mode.js` and `lever.js` pick and drag the arm, and how `viewer.js` / `animate.js` play the fold rule. Use the same pick, cursor, 44 px touch target and Escape.
2. Build it. The handle's state lives in Play only; leaving Play gives the timeline back as it was. Save and Replay session keep working and carry the handle.
3. The handle's "display rule" marker says that no force or hand feel is simulated. No number on the screen.
4. One line in Play's controls, `px2_twin/web/3d/README.md` and `docs/twin/HOWTO.md`.

## Check, with numbers from the scene
- Dragged end to end and back: each moving part where the rule puts it (0.01 mm), at the ends where the CAD has it.
- Least gap handle to arm over a grid of both angles: never under what the page allows today.
- Play untouched and the timeline: same poses as before. Existing Play tests pass unedited.
- Dragging stays as smooth as the arm's drag (same frame budget).

## Don't
His CAD, any simulation, any limit, the twin's look, the timeline. Nothing visible outside Play.

## Size
2 agent-hours, light memory, no SolidWorks. Close every browser you start in a `finally`.
