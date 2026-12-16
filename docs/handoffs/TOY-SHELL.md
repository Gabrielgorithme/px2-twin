# TOY-SHELL: Play mode, step 2 (the mode's shell)

## In plain words

There is now a **Play** mode in the twin. Open it with `?play=1` in the address, or with the new **Play** link in
More > Modes. In Play the timeline bar at the bottom is replaced by a strip of the same height that says what is
going on (who holds the lever, the lever angle, "bow: not moving yet", latch, time, bolt; a small "?" explains the
rest on a click). You can grab the cocking lever with the mouse or a finger and drag it anywhere between the stow
stop (7.0°) and the rear stop (139.7°). The lever, the midarm and the carriage follow it exactly as the linkage
dictates. The camera does not orbit while you drag, and orbits again as soon as you let go. Nothing pushes back yet:
the lever stays where you leave it, and the bow (limbs, string, cams, latch) stays at rest. Forces, snap-back and the
trigger are the next steps. "Timeline" on the strip goes back to the timeline at the point you left it.

**Without `?play=1` the default view is unchanged**: the page loads no toy file, has no toy element, and `PX2V`
keeps exactly its keys (Play only adds `PX2V.toy` and `PX2V.applyLive`, and only once entered). The only visible
addition to the default page is the Play link in More > Modes, which the acceptance asks for.

## What was built

| File | What |
|---|---|
| `px2_twin/web/3d/toy/core.js` | The toy's clock: `ToyCore` (fixed substep h, `step(n)` only, step-stamped input events, stable queue, recorded log, `replay`, bit-exact `firstDifference`), the lever sub-model (geometry only: `followHand`). Imports nothing; no DOM, no three.js, no wall clock. |
| `toy/linkage.js` | Lever angle → lever, midarm, carriage poses (contract convention). Straight slots: closed form; stow range: the toy pack's `stow` table (stow_kinematics) read in reverse by `lever_deg`. |
| `toy/live_sample.js` | The one live sample in the contract's format, built once from the timeline's rest sample and mutated in place. |
| `toy/input.js` | Grab: capture-phase `pointerdown` on `#view`, hit test with the viewer's `pickAt` on the lever's nodes, orbit off + pointer capture during the drag, target angle from the cursor ray on the XZ plane through the grab point (screen tangent when edge-on). |
| `toy/mode.js` | Enter / leave, the strip, the frame loop (rAF only while Play is on; frame time accumulated, whole 50 µs substeps, one ramp event per frame, interpolated draw, redraw only when the lever moved), `PX2V.toy`. |
| `toy/toy.css` | The strip's layout, loaded only in Play; chips are the existing `.badge`, buttons the existing `.va-ib`. |
| `toy/core_test.html` | Bare page: loads only `core.js`, runs a scripted session, writes JSON. |
| `test_toy_shell.py` | The tests below. |

`PX2V.toy`: `state()`, `step(n)`, `events()`, `grab(part, angle)`, `target(part, angle)`, `release(part)`,
`reset(name)`, plus `replayCheck()`, `placement()`, `sample()`, `leave()` for the tests.

## Hooks added to existing files

| File | Lines (branch) | What | Why |
|---|---|---|---|
| `px2_twin/web/3d/viewer.js` | 18 | `v1Frame` added to the `cycle.js` import | applyLive reads the live sample with the timeline's own reader |
| `px2_twin/web/3d/viewer.js` | 1493-1513 | `applyLive(payload)` and `enterPlay()` beside `setU` (setU untouched) | Animator + overlays drawn from the live sample, index 0, no blend; the only `import("./toy/mode.js")` |
| `px2_twin/web/3d/viewer.js` | 3415-3420 | end of `boot()`: the Play link's click enters Play in place; `?play=1` enters Play | the two ways in; nothing runs without them |
| `px2_twin/web/3d/animate.js` | 588-606 | `Animator.useLive(live)` / `endLive()` | point the Animator at the one-sample payload without rebuilding rigs or tubes (no `usePayload` per frame); put the timeline back |
| `px2_twin/web/3d/cycle.js` | 399 | `v1Frame` exported (one word) | same frame reader for the live sample |
| `px2_twin/web/3d/ws_v/a/index.html` | 65 | `<a id="va-play-link" href="?build=p2_sized&play=1">Play</a>` in More > Modes | the Play link (works as a plain link too) |

Not touched: `setU`, `PRESERVE_BUFFER_FLAGS` (no flag added), `test_perf.py` and its limits.

## Options added

- `?play=1`: not remembered (a URL flag), opens the page in Play.
- More > Modes > **Play**: enters Play in place (the timeline's u is kept for the way back); without script it is the
  same `?play=1` link.

The default view is unchanged (tested: no `/toy/` or `toy_pack` request, no `[id^=toy]`/`[class*=toy]` element,
`PX2V` keys identical, `Animator.payload` is the timeline's, timeline row shown; `test_perf.py` run green, limits
untouched).

## Test record

- `python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_toy_shell.py -q`: 8 passed (final code).
- `python -m pytest px2_twin/web/3d/test_perf.py -q`: 6 passed (limits untouched). A first run of all three files
  together failed one same-run timing ratio, `ratio_fe_on_vs_off_max` 1.31 > 1.15, with the PC at 93-99 % CPU from
  the other agents; the default page runs none of this task's code (no toy file is even requested), and the re-run
  alone passed every gate.
- Pre-audit run (12-15) failed the same gate again (desktop 1.1861 > 1.15). A/B on this PC, same session, same
  harness, `test_perf.py -k harness`, only the four hooked files swapped (`animate.js`, `viewer.js`, `cycle.js`,
  `ws_v/a/index.html`) between this branch and `main` (measured, SwiftShader, CPU ~4 % idle before start):

  | Files | `fe_on_vs_off` (limit 1.15) | B / C median ms |
  |---|---|---|
  | branch (solo, 05:40) | 1.1512 | 213 / 245 |
  | main (solo, 05:48) | passed (value not printed under -q) | |
  | branch (A/B run 1) | 1.1906 | 223.5 / 266.1 |
  | main (A/B run 1) | 2.0965 | 242.6 / 508.6 |
  | branch (A/B run 2) | 1.1777 | 226.2 / 266.4 |
  | main (A/B run 2) | 1.1185 (pass) | 245.6 / 274.7 |

  Branch runs sit at 1.15-1.19 (and once 1.31 under load); `main` runs gave pass, 2.10 and 1.12. With 3-4 samples a
  side the two cannot be told apart: `main` alone spans 1.12-2.10. In the branch runs the FE-off median (B) is the
  faster one (213-226 ms vs main's 243-246), which raises the ratio, while FE-on (C) is 245-266 vs 275-509 ms. The
  default page runs no Play code per frame: the hooks are two Animator methods never called without Play, two
  viewer.js functions called only on entering Play, one `export` keyword and one link in a closed menu, and
  `test_default_page_names_no_toy_file` plus the DOM check show nothing of the toy loads. Limits left untouched
  (rule 6). If the merge run hits this gate again, a fixed-seed, longer-sample version of the same-run ratio
  (or a run with the other agents idle) is what would separate a real 3 % shift from this PC's spread.
- Pre-audit run 2 (12-15 06:50) failed the gate at 1.1579. Second A/B session (12-15 07:20-08:20, same method:
  only the four hooked files swapped, `test_perf.py -k harness`, runs interleaved, the second batch branch-first;
  measured, SwiftShader, other agents active):

  | Time | Files | `fe_on_vs_off` (limit 1.15) | B / C median ms |
  |---|---|---|---|
  | 07:26 | branch (all three targeted files) | 1.172 | 215.7 / 252.8 |
  | 07:34 | main | 1.0858 (pass) | 239.0 / 259.5 |
  | 07:41 | branch | 1.194 | 221.1 / 264.0 |
  | 07:50 | main | **1.219 (fail)** | 213.7 / 260.5 |
  | 07:54 | branch | 1.1608 | 235.1 / 272.9 |
  | 08:03 | branch | 1.1444 (pass) | 222.3 / 254.4 |
  | 08:07 | main | **1.1981 (fail)** | 215.6 / 258.3 |
  | 08:11 | branch | 1.1567 | 218.2 / 252.4 |
  | 08:16 | main | **1.1751 (fail)** | 230.2 / 270.5 |

  Unchanged `main` fails the same gate on this PC (3 of 4 runs today: 1.219, 1.1981, 1.1751; 2.0965 earlier), and the earlier
  hint that the branch's B frame was systematically faster did not hold up (main B 213.7-245.6 ms, branch
  213-235.1 ms). The same gate also failed on another task's branch that day (TWIN-FE-TIME, 1.2999 at 02:31, in
  `run2_state/logs/tests_failed_20261215_023117.txt`). Over all 14 recorded A/B runs: branch 1.144-1.194 (8 runs),
  main 1.086-2.097 (6 runs). The gate sits on this PC's spread under the current load, not on this task's code. Limits
  and the check left as they are (rule 6). Every other gate in `test_perf.py` passed in every run.

- Merge run 12-15 10:39 failed the same gate at 1.1784. Since then the coordinator queued **PERF-FLAKE** on `main`
  (`run2/specs/PERF-FLAKE.md`, commit 48ec9c2a), which names this exact gate and this task's failures. That task
  is about the check itself, so this task leaves it alone (rule 3 and rule 6). Re-check 12-15 11:58: `main` merges into this
  branch with no conflicts (`git merge-tree`), and `main`'s changes since the branch point touch no file under
  `px2_twin/web/3d/`, so the merged twin page is this branch's page. `test_line_endings.py` +
  `test_toy_shell.py`: 8 passed. `test_perf.py`: every gate passed except `fe_on_vs_off` at 1.1631 (measured,
  other agents active), inside the 1.14-1.19 band this branch has always shown and below `main`'s own failures
  (1.175-2.097). This branch can merge once PERF-FLAKE has steadied the measurement.

- 12-16: `main` merged into this branch (no conflicts): it brings PERF-FLAKE's fix for this gate (the moving-load
  shader, FE_MODE 3, measured by PERF-FLAKE as the real cause of the FE-on swing), TOY-OUTLINE's merged outlines and
  TOY-SHOT-REF. TOY-OUTLINE's `syncOutlines` runs before every render, copies each body's matrix and falls a part
  back to its own outline when it is away from its group's matrix, so the parts Play moves stay outlined with no
  hook from Play. The merge changed the builds' inputs (STOPS-CAD), so the first two targeted runs died in the
  fixture: `run_build` took 638 s for p2_sized and about 600 s for p2_pick cold with the PC at 100 % CPU, beyond the
  fixture's 600 s warm wait (measured; the server's own progress text says "about 70 s cold" on a quiet PC). A
  server left to finish wrote both to the disk cache; the limit was left as it is.
- 12-16, second release fix (found by the first run after the merge: mouse drag 7.0 → 43.9° only, touch drag lost):
  a gesture whose press, moves and release all arrive before any frame has stepped the queued `grab` (frames of
  200-400 ms under this load; the test's 12 moves take ~360 ms) reached `onRelease` with `held === false`, which
  skipped the final target, so the lever stayed put. `onRelease` now treats a queued grab like a held lever: the
  target goes in behind the grab at the same step, one substep takes both, then the release; with no move yet it
  holds the lever's own angle, not a stale target (`toy/mode.js`). `input.js` guards `setPointerCapture` (capture
  is only a convenience). The test now (a) dispatches a whole gesture inside one JS task (no frame can run between
  press and release) and checks the lever moved, which fails on the old code by construction, and (b) waits for
  the drawn angle to equal the core's and two frames before it picks a grip point, since the drawn lever can lag
  the core by a frame.
- 12-16, test fix (found by two more runs with the drag waits now reporting what the toy saw): on some page loads the
  view frames the model a little differently (first grip point found at (1111, 525) px instead of (1045, 437)). The
  mouse drag then followed every move correctly to 43.88° (each of the 10 ramps logged, release where the hand
  last was), but the grip point found for the touch drag, (971, 744), was covered by a page element: the touch
  produced no `grab` event at all. `grip_screen` checked only the 3D ray; it now also requires
  `document.elementFromPoint` there to be inside `#view`, i.e. a point a real finger could press on the lever.
  Toy code unchanged by this item.
- 12-16 final targeted runs (merged branch, PC at 94-100 % CPU from the other agents, measured):
  `test_line_endings.py` + `test_toy_shell.py`: 8 passed, twice in a row (06:43, 06:46);
  `test_perf.py`: 5 passed, `fe_on_vs_off` **1.0257** (limit 1.15, untouched; `script_fe_on_vs_off` 1.0515), with
  PERF-FLAKE's shader fix from `main`. Drags in the final runs: mouse 7.0 → 68.9°, touch → 21.0°, flick → 51.0°,
  one-task gesture → 23.6°.
- Release fix (12-15, found by an intermittent failure of the touch-drag wait in `test_toy_shell.py`): `onRelease`
  pushed the final target and the release at the same step, and the lever follows its target only inside a
  substep, so a drag that started and ended between two frames (SwiftShader frames are ~200 ms) left the lever
  where it was, and a release mid-ramp left it short of the hand. Now the hand's final target (pending move, else
  the end of the ramp in flight) is set and one substep run while still held, then the release (`toy/mode.js`;
  the frame clock counts that substep). The test now also does a press-move-release flick with no wait and checks
  the lever moved (measured: 20.95 to 51.04 deg in the first run).

Numbers (same in the development run and the final pytest run, p2_sized):

| Check | Value | Basis |
|---|---|---|
| Drawn lever / midarm / carriage (mesh matrix × CAD-pose point) vs `cycle.place_rigid` of the live pose, 10 angles 7.0-139.7° | ≤ 6.4e-14 mm (bound 1e-6) | simulated (geometry), computed in the test |
| Live lever pose vs pivot + radius at -θ (crank and grip radius) | 0.0 mm | same |
| Straight-slot closure vs the sims' closure (`toy_pack.lever_closure` from the page's rear-pin x) | ≤ 8.6e-14 mm | same |
| Stow range midarm / carriage vs the stow table read in the test | ≤ 1.4e-14 mm | simulated (stow_kinematics table), T-grid of the pack applies |
| Play at the stow stop vs the timeline's rest sample (lever, midarm, carriage) | 1.8e-15 mm | model against model, same state (T-state: 0.1 %, floor 0.02 mm) |
| Strip height vs timeline row height | 52 = 52 px | measured in the page |
| Mouse drag | lever 7.0° → 68.9°, orbit off during, on after, camera unmoved, nothing selected | measured in the page |
| Touch drag | lever 68.9° → 21.0°, orbit restored | measured in the page |
| Replay of the recorded mouse + touch session | bit-identical | |
| Core page | 2.4 s wall (bound 30 s); chunked `step()` = one `step(N)` bit for bit; replay bit-identical; a 1e-15 relative change in one ramp is detected | |

## Decisions

00. **A release with the grab still queued is taken like a held release** (12-16). Alternatives: step the core at
   pointerdown to take the grab at once (a second place that advances the clock outside the frame loop), or drop
   such gestures (a quick flick on a slow phone does nothing). The target is queued behind the grab at the same step,
   so one substep takes both; replay is bit-identical (tested).
0. **Release = one held substep to the hand's last target, then let go** (see Test record). Alternatives: snap
   the lever inside the core's `input()` (breaks the rule that state changes only through `step`), or leave it
   (quick flicks lost on slow frames). The extra substep is 1 h of toy time and replays bit-identically.

1. **Rest state = the timeline's first sample (return.rest).** Play's live sample copies every pose and shape from
   it (basis `held`) and replaces lever, midarm and carriage. Alternative: start at the catch or "cocked" (later
   tasks, TOY_PLAN section 4 "Reset ... starting points"). Rest is what "Reset" means in the plan and is the
   stow stop of the linkage; the test shows the two agree to 1.8e-15 mm there.
2. **Stow range from the toy pack's stow table, straight slots closed form.** Between the stow stop (7.0°) and the
   catch (32.0°) the carriage tilts on the stow arc: its pose is not a closed form of the lever angle (stow_pose
   itself bisects). Linear reading of TOY-TAB's audited `stow` table (84 rows, T-grid met) is used there, marked
   `simulated` with that source; from the catch to the rear stop the closed form (exact inverse of the sims'
   closure) is used, marked `assumed` (design geometry). Alternative: port the stow arc bisection to JS (more code
   for a range the table already meets T-grid in). The linkage needs the pack's manifest anyway (qx, qz, zR are not
   in the contract's part geometry), so Play fetches `/api/twin/toy_pack` on entry.
3. **The Animator is pointed at the live payload by two new methods (`useLive`/`endLive`)** that swap its payload
   and hold tables, instead of `usePayload` (which rebuilds limb rigs and tubes) or poking its fields from the toy
   code. 19 additive lines in `animate.js`; the timeline path is not touched.
4. **`applyLive` does not change `S.cur`**: the timeline's sample stays the viewer's current sample, so leaving Play
   is `setU(u0)` and everything (read-out, effort, FE, workstation windows) is back as it was. Consequence, stated:
   in Play the workstation windows, the read-out and the colour views still show the timeline sample Play was
   entered from; the frame hooks are not run from Play. Wiring them to the live sample is for the steps that make
   forces live.
5. **The live sample has no forces and no contacts** (a `missing` entry says why): drawing the rest sample's forces
   on a moved lever would show numbers that are not true there.
6. **Grab target keeps the grab point under the cursor**: the angle offset between the grabbed point and the crank
   line is measured at the grab, so grabbing the grip or the plate gives the same feel. Edge-on (|ray·Y| < 0.2) the
   screen tangent of the grabbed point's circle is used.
7. **Hand input as ramp events**: one `ramp` event per frame (from, to, n substeps) instead of n `target` events,
   so a recorded second of play is ~60 events, not 20 000; the core interpolates inside the step, identically on
   replay.
8. **Play link enters in place** (click handler in `viewer.js`), so leaving restores the u the timeline had; as a
   plain link it is `?play=1`.
9. **Drawing only when the lever moved**: the frame loop runs while Play is on, but re-places and redraws only when
   the drawn angle or the holder changed (a phone at rest does not render 60 frames a second).
10. Package installed: `jsonschema` (the test validates the live sample against
    `docs/core/cycle_contract.schema.json`).

## Assumed values introduced

- `EDGE_ON = 0.2` (input.js): below this |cos| between the view ray and the lever plane normal, the screen tangent
  is used. A UI choice, not physics.
- `MAX_SUBSTEPS_PER_FRAME = 2000`, `MAX_FRAME_S = 0.1` (mode.js): the frame cap (0.1 s of toy time per frame); past
  it the clock slows and the time chip says so. The lever substep 50 µs is the plan's (TOY_PLAN section 5).
