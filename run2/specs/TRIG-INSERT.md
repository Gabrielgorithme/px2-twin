# TRIG-INSERT: the trigger contact outline matches the CAD insert; trigger/sear sims and twin tables redone

## Why
Gabriel, 12-21 ~09:10, with a close-up of Play mode: "Also in play mode the trigger insert can still clip with the sear roller".
The coordinator's agent measured it on the real meshes (12-21 ~09:25). This is not a Play bug. The timeline itself overlaps:
- Whenever the sear is open (rest, draw, latch, release, after the shot), the sear roller sits **0.5-0.8 mm inside the trigger
  insert** (`TriggerReleaseBlock#1`). Play reproduces it (0.8 mm after the shot).
- The trigger only clears the roller about 2.9-3.1° further than the sims put it, at about 18.4° instead of about 15.3°.
- Cause: the trigger outline the latch/trigger contact sim uses **misses the CAD insert by about 0.8 mm**, so every trigger/sear
  result was computed on a trigger slightly smaller than the one in his CAD.

## What to do
1. **Read back first** (Gabriel 12-18, CAD read-back first). Take the insert and the trigger body from the current CAD (export
   or STEP, `TriggerReleaseBlock`, the trigger part, the assembly mates) and compare them with the outline the sims use (see
   `px2_twin/sims/latch_contact/asbuilt_geometry.py`, `trigger_v3.py`, `profile_spec.py`, and the toy's
   `px2_twin/toy/toy_trigger.py`). Show where the 0.8 mm comes from, with a picture: a stale profile, a missing insert, or a
   wrong offset or mate.
2. **Fix the sim geometry, not the CAD.** Build the contact outline from the CAD's trigger and insert, as one source, so it
   can't drift again. Add a test that checks the sim outline against the CAD export within 0.05 mm.
3. **Re-run what depends on it:** the trigger/sear contact sims (trigger rest angle with the sear open, break angle and
   travel, pull force curve, release), the twin's trigger, latch and trigger_loads tables and their timeline poses, and the
   toy's trigger packs. Give a before/after table for each changed number.
4. **Mechanism check (real stakes).** With the true insert, the trigger has to swing to about 18.4° to clear the roller.
   Check that its travel and stop allow that with margin, and that the sear still releases and re-latches cleanly:
   - if the trigger stop or the travel prevents clearance, the mechanism would jam;
   - if the break angle, pull force or a safety margin changes enough to matter.

   In either case, stop and escalate to Gabriel with one picture and the numbers (his design). Never change his CAD in this
   task.
5. Check in Play and the timeline that the roller never interpenetrates the insert in any state, measured on the meshes
   (overlap ≤ 0.02 mm).

## Rules
- Targeted tests only: the latch_contact tests you touch, test_toy_trigger, test_play_trigger and test_play_shot. About 30 min
  of testing at most.
- The twin's look is unchanged. Stop every server you start and close every tab you open.
- SolidWorks is used read-only, for the CAD read-back and export.
