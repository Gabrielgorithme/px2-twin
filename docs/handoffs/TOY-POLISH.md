# TOY-POLISH: Play mode, finishing (touch, phone, keys, start points, hint, session replay, haptic, how-to)

## In plain words

Play now works with one finger on a phone as well as with the mouse. Your finger can land a little beside the lever or
the trigger (up to about 22 px, a fingertip) and still grab it; a finger anywhere else turns the view as before. On a
phone-sized screen the Play strip scrolls sideways in its own row, its buttons are finger-sized, and the force gauges
and the explanations stay on the screen.

**Reset**, **Half draw**, **Cocked** and **Ready** are on the strip (they were already); **Escape** lets go of what you
hold, **R** resets, and the timeline's keys (Space, the arrows) do nothing while you play and work again after. Leaving
Play puts the timeline back exactly where it was, playing again if it was playing.

The first time you open Play, one short line under the lever says "Drag the lever, then let go". It disappears at your
first grab and never comes back in that browser. The cursor becomes a hand over a part you can grab and a closed hand
while you hold it.

The **?** on the strip now also has: **Save session** (a small file with everything you did), **Replay session…** (plays
such a file back and says whether it landed on exactly the same state, bit for bit), **Copy link** (opens Play at the
same start point with the same settings, nothing personal in it) and, on a phone that can vibrate, a **haptic tick**
switch: a short buzz when the latch catches and when the trigger breaks. That buzz is off unless you turn it on or open
with `?haptic=1`.

The default view is unchanged: without `?play=1` (or the Play link) the page requests no Play file, adds no element and
runs none of this code. Nothing here changes a number.

## Options added

| Option | Remembered | What |
|---|---|---|
| `?haptic=1` / `?haptic=0` | no (one visit) | the haptic tick on / off; otherwise the switch in Play's **?** note (`localStorage px2.toy.haptic`) |
| `?toystart=rest\|half_draw\|cocked\|ready` | no | Play opens at that start point |
| `?toytime=<n>` | no | lever free-flight time scale 1/n (n in 20, 10, 5, 2, 1) |
| `?ttime=auto\|<n>` | no | trigger free-flight time scale (auto = the default from the trigger pack, or 1/100, 1/20, 1) |
| `?stime=<n>` | no | shot slow motion 1/n (n in 100, 200, 400, 1000, 2000) |
| `?bolt=<gr>` / `?ea=<kN>` | no | the chosen bolt (100-600 whole grains) and string EA (one of the page's EA options) |
| first-use hint | `localStorage px2.toy.hintSeen = 1` after the first grab | one line under the lever |
| Save session / Replay session… / Copy link | no | in the strip's **?** note (behind the click) |
| Escape, R | no | let go; reset to rest (Play only) |

A link carries only the keys above plus `build` and `play=1` (`polish_play.js LINK_KEYS`; tested).

## What was built

| File | What |
|---|---|
| `px2_twin/web/3d/toy/polish_play.js` (new) | keys (capture-phase keydown while Play is on), `Hint`, `Haptic`, session encode / decode (tags -0, NaN, ±Infinity and undefined so a saved session reads back to the same bits), `playLink` |
| `toy/input.js` | the lever's 44 px pad (`LEVER_PAD_PX = 22`: rings at 8, 15, 22 px raycast on the lever's own meshes, only at a press off its pixels and never on the trigger or its hit area); the angle is measured at the pointer so a padded press does not jump; `hits(x, y)`, `cancel()` (Escape), "grabbing" cursor; the same for the trigger |
| `toy/mode.js` | wiring: hint at the grip (read-out tick), haptic at `latch_catch` and the break, keys, `session()` / `replaySession()` / `adopt()`, link settings applied at entry, the **?** note's tools, `PX2V.toy.session/replaySession/link/settings/hitTest/hint/haptic/gripScreen` |
| `toy/gauge.js`, `toy/trigger_gauge.js` | `besidePoint`: a gauge flips to the other side of its point and is kept inside the view when it would overflow (the 390 px view) |
| `toy/toy.css` | `.toy-hint` (the gauge's panel colours and font), the phone rules under 768 px (strip scrolls sideways at its own height, 44 px targets, note and gauges inside the screen) |
| `viewer.js` (`enterPlayOnce`, 3 lines) | remembers whether the timeline was playing and plays it again after leaving |
| `test_toy_polish.py` (new) | the tests below |
| `README.md` (3D viewer), `docs/twin/HOWTO.md` | the Play section: URL flags, controls, markers, tests |

## Test record

`python -m pytest px2_twin/web/3d/test_toy_polish.py -s -q`: 4 passed (12-18 19:22; the same self-test at 1600 x 1000
and at 390 x 844 with render_checks.py's phone emulation, the haptic stub test, the two static tests). Numbers from that
run (measured, headless SwiftShader Edge, busy PC), all computed in the test from the page's own state:

| | desktop 1600 x 1000 | phone 390 x 844 |
|---|---|---|
| strip, page x (px) | 16 - 1584 of 1600 | 8 - 382 of 390 (scrolls sideways: 1610 px of content in 374 px) |
| smallest strip control height (px) | 16 (desktop look unchanged) | 44 |
| lever gauge, page x (px) | 68 - 298 | 4 - 222 |
| hint centre to the grip (px) | 34.6 | 33.8 |
| points of the 16 at 21.5 px around a lever / trigger pixel that do not grab it | 0 / 0 | 0 / 0 |
| lever grabbed by one finger from a pad point off its pixels (px from the pixel) | 18.0 | 18.0 |
| lever reach in that drag (deg, from 7.00) | 34.3 | 94.0 |
| trigger angle while held by one finger (deg) | 1.28 | 1.28 |
| camera moved by a one-finger drag off the parts (mm) / grabs made | 273 / 0 | 829 / 0 |
| scripted session (pull to the catch, stow, trigger pull short of the break): steps lever / trigger | 176 365 / 185 386 | 179 615 / 178 564 |
| replay of the saved JSON (31.7 kB) against its final state | identical (null, null) | identical (null, null) |
| the same session with every ramp target +0.01 deg | differs (lever E0 at the last bits) | differs |
| replay applied to the page, final state saved again | identical | identical |

Final targeted run (12-18, one pytest at a time): `test_toy_polish.py` 4 passed, `test_toy_shot.py` 4 passed,
`test_twin11.py` 12 passed, `tests/test_line_endings.py` 4 passed; and `test_toy_shell.py` (the grab code this task changed) 9 passed.

Merge rework (12-19, decision 11): `test_toy_shot.py::test_play_shot` reproduced failing on this branch merged with main
(d060fb25) in a scratch worktree (chip `1/21×` at f = 1/20, t = 30.4 ms, the orchestrator's exact rows), then passed with
the fix on the same merge (1 test, 0 failures). On the branch after the fix (one pytest at a time): `test_toy_shot.py`
4 passed, `test_toy_polish.py` 5 passed, `tests/test_line_endings.py` 4 passed, `test_twin11.py` 12 passed.

Haptic (stub test, desktop): `?haptic=1` -> one call of 12 ms at the catch, one at the break (`["catch", "break"]`);
no call with `navigator.vibrate` absent, none with the option off; the self-test pages (no `?haptic`) with the stub
installed: 0 calls although a catch happened.

Run while iterating: the trigger touch step once timed out (run 6) after passing in runs 4 and 5 with the same page
code; the test now picks a press point that reaches the canvas (not under a gauge) and waits 60 s, and passed in both
sizes. The shared browser lock made runs wait 0-838 s.

## Decisions

1. **The lever's touch pad searches the lever's own meshes, not the whole scene.** Alternatives: a whole-scene
   `pickAt` at each pad point (up to 48 full raycasts per press on a phone), or a screen-space distance to the lever's
   projected outline. The meshes-only raycast costs a few small raycasts per press, only when the press missed the
   lever's pixels; a press on the trigger or inside the trigger's own (24 px) area is never taken by the lever.
2. **Escape only acts while a part is held**; otherwise the page's own Escape (menus, drawers) runs as before. R and
   the timeline's keys are stopped in the capture phase on `window` only while Play is on (removed at leave), so
   `playback.js bindKeys` and the timeline slider are untouched.
3. **"Exactly where it was" includes playing.** Entering Play already paused the timeline; leaving now restores its u
   (as before) and plays it again if it was playing. Speed and loop are not touched by Play.
4. **The session is the two cores' event lists, their step counts and their final states.** Replay is
   `ToyCore.replay` of each list on fresh models (the existing replay path, same arithmetic in the same order); the
   check is `firstDifference` (Object.is per number). JSON cannot carry -0, NaN, ±Infinity or an undefined field, so
   these are tagged (`{"$num": "-0"}`) and restored: a saved file reads back to the same bits. A session that ends
   after a break restarts the shot of its last break from the break when applied (the shot is a replay by time of the
   baked run, not part of the cores' state). Alternative not taken: recording frame times and replaying the frame loop
   (more state, no gain: the cores' logs already hold every step-stamped input).
5. **Replay applies the final state, it does not animate the session.** Acceptance asks for the same final state bit
   for bit; watching a replay in real time is an idea for later.
6. **Save, Replay, Copy link and the haptic switch sit inside the strip's existing "?" note**, not as new strip
   buttons: no new always-visible text (acceptance 3 and Gabriel 12-13).
7. **Grab affordance = cursor (grab / grabbing) and the parts' existing outline**, no highlight colour: TOY-OUTLINE's
   outlines already draw the lever and the trigger; a hover highlight would be a new colour.
8. **Phone strip scrolls sideways in its own row** (as the phone's read-out row `.va-ro` does) rather than wrapping
   to several rows, so it keeps the timeline row's height and covers no more of the view. On the phone the strip is
   `position: static` so its notes position on the fixed footer and are not clipped by the scrolling row.
9. **Haptic: catch and break only.** TOY-SAFE (the safety stop) has not landed (no safety event in `toy/`), so there is
   no third tick. The tick is called once per `latch_catch` event and once per break, never on a replay.
10. **Hint text: "Drag the lever, then let go"**, one line under the grip, placed at the read-out tick (10 Hz) like
    the gauge, `pointer-events: none` so it never takes a press.
11. **Merge rework (12-19): `PX2V.toy.shot()` writes its two deferred chips before it reads them.** After the merge
    with main, `test_toy_shot.py::test_play_shot` read the slow-motion chip one read-out tick behind the factor
    (`f = 1/20`, chip `1/21×` at t = 30.4 ms). The chips are written at the 10 Hz read-out tick (TOY-PERF: no DOM write
    outside it during frames). On the test clock a tick falls every 6 or 7 frames of 1/60 s depending on how the
    running sum rounds at exactly 100 ms, so any change in the frames run before (here main's new packs) moves which
    frame gets the tick; the ease to 1/20 ends at BAL-03's end + 20 ms, close to the test's 30 ms row. Chosen: the test
    hook `shot()` first does the waiting writes of `toy-chip-shot` and `toy-chip-stime` (the writes the next tick would
    do, same text), so one snapshot's chips match its factor and run. Alternatives not taken: writing the chip every
    frame (breaks TOY-PERF's 0-mutation rule), changing the tick threshold (only moves the phase), editing the test
    (rule 6). The page's own frames and the 10 Hz tick are unchanged; no number changes.
