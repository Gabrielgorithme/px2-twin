# TOY-OUTLINE: Fewer draw calls with the same picture (PERF-5's own finding, raised again by the second toy plan): the outlines of parts that never move drawn in one or two calls instead of about 200

Gabriel 12-14, his words: "Instead of a linear timeline, have it actually be a playable 'toy' model. You pull the
lever and release it midway, it snaps back. You can test the trigger getting pushed back by the string force until a
certain point by pulling it a bit and then releasing. Do you see what I mean?" And: "we have to play with what can be
pre-baked, what can be reduced to hardware-accelerated equations, and so on, all while preserving physical and
scientific accuracy."

## The feature this task belongs to
A new mode of the twin, "Play": the user drags the cocking lever and the trigger with the mouse and the real forces
answer (lever snap-back, latch catch, trigger pushed back by the string, the shot, ring-down, rest). It sits
beside the timeline mode, which stays unchanged. The whole design is in `docs/twin/TOY_PLAN.md` (the coordinator
copies the merged plan `TOY_PLAN.md` of 2026-12-15 there when queueing; read sections 0, 2, 3, 5 and 7 before you start). Facts in
this spec were read on main `b1bb5f5a` (12-14), the merge additions on main `2114bec2` (12-15); line numbers may have moved, so check each one before you rely on it.

Gabriel 12-14, on how it must run: "The 'no compute in the browser' rule is a bit arbitrary. The real intent is 'it
should run smoothly on any modern laptop or phone'." And: "once the nut slips against the sear, there's no going back
so it can stay fully baked until then. The trigger and lever 'both way realtime dynamics' is where we need the agent
to be John Carmack." So: the lever and the trigger are simulated live in the browser by the scheme below; everything
from the break onward (latch opening, shot, ring-down) is a baked run of the Python sims, replayed.

THE_SCHEME (plan section 0; the planner's prototype `C:/PX2work/scratch/toy_plan/trick_proto.py` is throwaway, read
it for the arithmetic only). Each hand-driven part is ONE coordinate x with speed v on uniform tables (index =
(x - x0) * inv, linear, no search). One fixed substep h:
1. look up inertia I, conservative torque Qc, friction capacity Qf >= 0 (and I' for the lever);
2. hand, if holding: a spring-damper to the hand's target solved implicitly in the step,
   v_try = (v + h (Qc + K (target - x)) / I) / (1 + h c / I + h^2 K / I), c = 2 sqrt(K I); hand torque
   tau = K (target - x - h v_try) - c v_try; if tau is outside the hand's limits (lever +-150 N at the grip; finger
   0..45 N, pushes only) clamp it and use v_free = v + h (Qc + tau) / I with den = 1, else v_free = v_try and
   den = 1 + h c / I + h^2 K / I; not holding: v_free = v + h Qc / I, den = 1;
3. friction as a limit on speed change: j = h Qf / (I den); v_new = 0 if |v_free| <= j, else v_free - sign(v_free) j;
4. x_new = x + h v_new; stops are clamps (x at the stop, v = 0, arriving energy recorded), never springs;
5. events are before/after comparisons on x (catch, hand-over, break) that flip a flag selecting the next table;
6. the energy ledger (hand work, friction, stops, stored, kinetic) is updated every step.
The frame loop accumulates frame time x time scale, runs whole substeps, ramps the hand's target linearly across the
substeps of the frame, and draws an interpolation of the last two states. The hand only ever applies a force; it
never writes x or v. Released means K = 0: the mechanism runs on its own equations.

Four tolerances are fixed by the plan. You may tighten them, never loosen them:
- **T-grid** (a table against its sim between table points): 0.1 % of the quantity's peak over the stroke, floors
  0.02 mm, 0.02 deg, 0.1 N.
- **T-port** (browser model against its Python reference, same scheme, same step, same events): 1e-9 relative on
  every state after every step (same arithmetic in the same order; a larger difference is a bug to find).
- **T-step** (the shipped fixed step against a tight-tolerance solution of the same equations, e.g. scipy `solve_ivp`
  at rtol 1e-10): 0.3 % on the lever's flight time and arrival speed, 0.5 % on the trigger's return time. The
  planner's prototype measured 0.07-0.25 % at 50 microseconds (lever) and 0.5 % at 10 microseconds (trigger).
- **T-state** (Play against the timeline at the same state, same holder, same model): 0.1 %, same floors.

## What to build
Merge the outlines of the parts that never move, so the twin draws about 150 to 200 fewer times per frame, with the
same picture. This is PERF-5's "PERF-4 (merged outlines): worth queueing? Yes", never queued, and the second toy
plan (Argon) put it first for the same reason: Play has to be smooth on a phone, and the draw count has no room left.
It is the one toy task that changes the default view's code path. It must not change what the default view shows.

### Facts (checked at the merge on main `2114bec2`; check them again)
- `docs/handoffs/PERF-5.md`: a timeline step on the RTX 3060 Laptop GPU takes 30.4 ms; `draw.render` is 11.0-12.8 ms
  against 1.9 ms for the bare scene; the draw calls are 266 meshes + 227 outlines + 1 ground = 494. Its estimate
  (assumed linear in calls): merging the outlines saves up to 5-6 ms.
- `docs/handoffs/FIX-PERF2.md`: with FE on, the desktop draw count is 517 against a budget of 517 (513 + 4 patch
  draws). `test_perf.py` reads its limits from `docs/handoffs/perf_baseline.json` (`draw_calls_playback_max`,
  `draw_calls_orbit_max`, `draw_calls_orbit_shadows_on_max`).
- `px2_twin/web/3d/looks.js`: `buildEdges(parts)` makes one `THREE.LineSegments` per part. Its geometry shares the
  part's own position buffer (no copy; a bent limb's edges follow the limb) with an index from
  `featureEdgeIndex`. `syncOutlines(parts)` runs before every render (`viewer.js`, `draw.syncOutlines`): per part
  it copies the part's matrix, sets `visible = mesh.visible && !hiddenFor`, and picks one of two materials
  (`edgeMat.onDark` 0xb4bdc7 at 0.55, `edgeMat.onLight` 0x0d1014 at 0.6) from the part's current colour's
  luminance against `EDGE_SPLIT_LUM` 0.12. The part's colour changes with the effort and stress displays, so the
  choice can change from one sample to the next. Both materials are transparent, `depthWrite: false`, pulled
  0.1 % toward the camera in the vertex shader (`customProgramCacheKey` "px2-outline").
  `fe_mesh.js` near line 162 also copies an outline's matrix. `setOutlines(on)` shows or hides the whole group.

### What to do
1. Decide which parts are static: their pose is the same at every sample of the payload, they are not bent
   (limbs), and they are not swapped for a tube (strings, cables). Compute this from the payload, do not type a
   list. Everything else keeps its own outline exactly as today.
2. For the static parts build merged outline geometry once per payload: their feature-edge vertices copied in the
   root frame (only the vertices the edges use), with one small integer per vertex saying which part it belongs to.
3. Per part, the state that today is `visible` plus the dark/light choice becomes one value in a uniform array
   (hidden, dark, light), written in `syncOutlines`. A uniform write is not an upload. The shader takes colour and
   opacity from it and drops hidden parts' lines. No buffer or texture is written per frame, and none when a
   part's colour or visibility changes. Mind the uniform budget on phones (WebGL2 guarantees 256 vertex uniform
   vectors: pack several parts per vector).
4. Hidden parts, cut-aways, the part tree's toggles, selection, `?outlines=0` and the More > Outlines switch behave
   exactly as before.
5. The picture. Lines of one merged draw are no longer sorted back to front part by part, and two blended lines
   that cross can differ by a rounding step. Tolerance, fixed here before any measurement: at 6 fixed views (the
   presets, default page, timeline at 3 samples, effort colours on and off), rendering before and after on the
   same machine in the same session, at most 0.05 % of the pixels differ by more than 3/255 in any channel. If
   that is not met, the merged path ships as an option that is off by default (`?outlines=merged`) and the handoff
   says what differs, with the two pictures; Play may then turn the option on for itself only. Do not move the
   tolerance.
6. Do not edit `perf_baseline.json`'s limits. The handoff gives the new counts and proposes the lower ceilings for
   the coordinator to set.

## Acceptance
1. The outlines of every part whose pose is constant over the payload (computed, not listed by hand) are drawn from merged geometry; moving parts, limbs and tube-replaced parts keep their own outline; the desktop draw calls of `test_perf.py`'s scenarios fall by at least 150 (before and after counts for playback, orbit, FE on, phone size in the handoff), with `perf_baseline.json`'s limits unedited and the proposed lower ceilings stated for the coordinator.
2. Nothing is uploaded or compiled for it per frame or when a part's colour or visibility changes: `test_perf.py` stays green with its upload and compile counters untouched, and a new counter test flips effort colours and hides and shows three static parts while counting buffer and texture uploads (0).
3. The picture is the same within the tolerance fixed in this spec (6 views, at most 0.05 % of pixels differing by more than 3/255), measured by a test that renders both paths in one session; hidden parts, cut-aways, part-tree toggles, selection, `?outlines=0` and the Outlines switch behave as before (tested). If the tolerance is not met the merged path is an off-by-default option and the handoff says so first; the tolerance is not moved.
4. Frame time on the real GPU (`python px2_twin/web/3d/checks/perf_real.py`, quiet PC, browser lock respected) before and after, in docs/handoffs/perf_real/ and in the handoff: `draw.render` and the whole step; PERF-5's estimate of 5-6 ms is confirmed or corrected.
5. docs/handoffs/TOY-OUTLINE.md with a plain summary first (how many fewer draws, how many ms, is the picture the same), and ## Decisions.

## Rules
- His two rules sit above everything: "scientifically honest" and "looks like I want it to". If a rule below works
  against either, stop with a plain `needs_human` card.
- Every number is `simulated`, `measured` or `assumed` and says so. Nothing is "validated". A value from a table is
  `simulated` with its source sim; a value from a reduced model is `simulated` with basis "reduced model"; anything
  you had to invent is `assumed` and listed in the handoff.
- Never meet an acceptance line by loosening a tolerance, weakening a check, pinning a number that should be
  computed, or presenting an assumption as a simulation. If a tolerance cannot be met, report the measured value and
  stop on that line; that is a result, not a failure to hide.
- Tests compare model with model, computed in the test. Do not pin reference numbers that E37-SWITCH, a mesh refresh
  or a build change would break.
- Change no existing sim output, check, preset, pinned reference or frozen file. New code goes in new files unless
  this spec names an existing one.
- Never write `docs/established/`. Never touch `run2/`, `CLAUDE.md`, `ops/`. LF line endings. Never delete: superseded
  files go to an `_archive/` folder beside them.
- At most about 3 GB of memory and 4 processes. No FE solve and no SolidWorks unless this spec says so.
- Hand in `docs/handoffs/TOY-OUTLINE.md`: a plain summary first (what works now, in his words, no jargon), then the tables
  this spec asks for, then `## Decisions` (every choice you made and why). Start your result summary with
  "Decided: ...".
- **The look is locked** (Gabriel 12-09: "I really like the look of the Twin interface right now. Any visual change
  should be an option so we don't lose this."; tag `twin-look-2026-12-09`). Play is a mode he named, so it may exist,
  but it is off by default: without `?play=1` (or the Play link) the page must request no toy file, add no element and
  change no counter in `test_perf.py`. Inside Play, use the existing colours, fonts, chips and panel styles.
- **Caveats behind a click** (Gabriel 12-13: "Be careful about the approximate warning, should be explained if I click
  on it but not put a bunch of text all over the interface"): a small quiet marker, explanation on click or tap, no
  banners.
- No pictures for Gabriel of what he can see in the twin. Check visual results with numbers read from the scene; at
  most one screenshot for yourself.
- Every headless browser goes through `px2_twin/web/3d/checks/browser_lock.py` (the existing harness does it) and is
  closed in a `finally`. Stop any server you started.
- Keep `test_perf.py`'s limits. Do not add your flag to `PRESERVE_BUFFER_FLAGS` in `viewer.js`.
