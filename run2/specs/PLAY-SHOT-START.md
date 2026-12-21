# PLAY-SHOT-START: in Play, every trigger break either shoots the string or says plainly why not

## Why
Gabriel 12-21: "Sometimes in the twin in play mode, shooting only affects the trigger mechanism and not string". The nut and sear replay always runs at the break; the string needs more, and when that is missing only a small chip says so.

## Inputs to use, not re-derive
Read in the code by the coordinator, not reproduced on a page:
- **Lever not fully stowed:** `toy/mode.js` `checkBreak` marks the break `blocked` unless `lt.cocked`; `toy/latch.js` sets `cocked` only while the lever is at or below `stowRad`. `shot_play.js` `start(blocked)` then never runs the string. This was the default of TOY-SHOT D5 ("does not fire, marker says no model").
- **Shot data missing at the break:** the run stays in phase `wait`. `want()` keeps a failed fetch only as `rec.error`; nothing in the run or in `start()` asks again, so a break after one failed fetch (server restarted, 5xx) can wait for ever while the chips say "computing". With no bolt `syncLoad` calls `want()` again; with a bolt loaded it does not.
- A bolt weight off the server's grid is computed on demand: the string starts only when it arrives.

- **The lever is dead afterwards** (Gabriel 12-21: "When it happens I can't grab the lever anymore"): `leverNodes` is empty while `fired` and not `shotSkippable()`, and that needs a loaded pack in phase run or settle. In `blocked`, and in `wait` without a pack, it stays empty until Reset or Cocked.

- **Reset does not cure it** (Gabriel 12-21). Reset clears `blocked`, so look first at what survives a Reset: shot packs that fail or never arrive (a 202 is asked again every 2 s without limit; a failed one leaves the run in `wait`), and `shot.C`, taken once when Play opens (`shotConstants(S.payload)`): null when the timeline then has no shot sample, after which every pack fails in `preparePack` until the page is reloaded. Neither is proven. His server answered the dry, 154, 190 and 250 gr packs (EA 222.5) in under 0.4 s at 23:03.

- **Measured by the coordinator on his page, 12-21 23:12** (server 8791, PC at 100 % CPU, embedded browser; two shots only, cocked by the Cocked preset): the pack was ready and the run did start (dry and 250 gr), but its clock moved 0.75 and 0.50 ms in 2.5 s of wall time, where 1/400 gives 6.25 ms. The step per frame is exactly `MAX_FRAME_S` x 1/400 = 0.25 ms, so the page drew about one frame a second and each frame's time was cut to 0.1 s. At that rate the string hardly moves for tens of seconds, the lever stays locked until the bolt is gone, and a Reset changes nothing: it fits all three things he reported. **Test this first**: his own frame rate is not known. If it is the cause, the shot must keep the chosen slow motion at a low frame rate (time not thrown away), and find what makes Play draw so slowly after the break.
- `mechanism_geometry`, which Play needs since PLAY-CUSHIONS, took 24 s on each of two calls in a row (so it is not kept) where the other packs took about 0.1 to 1 s, and Play took over 30 s to open: look whether the server recomputes it each time.

## Lock lines
DESIGN_LOCK "Gabriel's two rules": honest labels; the look is locked, so use the strip's and notes' existing styles.

## Files
- Read: above; `run2/specs/TOY-SHOT.md` (D5, acceptance 4), `toy/linkage.js` and the stow table for where the carriage is
- Change: `toy/mode.js`, `toy/shot_play.js`, `toy/latch.js` (only if the cocked test is wrong), `toy.css` if needed, `px2_twin/web/3d/test_toy_shot.py`, `docs/handoffs/PLAY-SHOT-START.md`
- Must not change: any sim number, the shot itself, the lever's and trigger's motion, the timeline

## Numeric rules
- none: display and state logic only

## Steps
1. Reproduce on the page and list every state in which a break moves the trigger parts and not the string: lever left a little above stow, let go near stow, pulled back again; bolt pack loading, failed, off the grid; string stiffness changed just before; second shot after a cut-short wobble; page left open over a server restart. Output: one table (state, how a user gets there, what the page shows).
2. Lever: use the stow kinematics to find from which angle the carriage is really clear of the string's whole path. If that is before the stop, let the shot run from there. Check that a lever let go near the stop ends stowed as it should. Where the carriage is in the way, no shot is invented: the page says so where he is looking, in plain words, with what to do ("Push the lever fully home, then shoot").
3. Data: a failed fetch is asked again, at the break too, and the string runs when it arrives. Trigger parts and string start together: while waiting, hold the release replay and say the shot is loading. If it cannot be had, say that, not "computing".
4. Lever: from every one of these states he can grab it again without Reset. Where no shot ran, nothing was fired: the string stays on the nut, the trigger goes back to rest and the lever can be pushed home and the shot repeated. A lever let go or frozen part-way never needs a reload.
5. Tests for each row of the table that was wrong; they fail on today's code.

## Done when
From every state in the table a break either moves the string together with the trigger parts, or shows the plain reason and the way out; no state waits for ever or leaves the lever dead; `test_toy_shot.py`, `test_toy_trigger.py` and the grab-again rule pass.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 30 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
A model of the string hitting the carriage. If the cause is none of the above, fix that cause instead and say so in the handoff.
