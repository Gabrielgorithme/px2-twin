# Plan B (Gemini Argon) against Plan A (Fable): what was taken, and how each idea was checked

Merge of 2026-12-15. Plan A is the base. Checks were made on main `2114bec2` and on Plan A's prototype tables
(cached p2_sized build). Small check scripts and their outputs are in `C:\PX2work\scratch\toy_merge\proto\`.

The two plans agree on the core: one coordinate per hand-held part on baked tables, a hand that is a spring solved
inside the step, exact stick/slip, stops as clamps, everything after the break baked from the sims, main thread, no
worker, WebGL2 kept, modal ring-down rejected. That agreement is not listed row by row below.

## Adopted (9)

| # | Idea from Plan B | How it was checked | Where it went |
|---|---|---|---|
| 1 | Merge the outlines of static parts as its own early task, because the draw count is at its ceiling (517 of 517) | `docs/handoffs/FIX-PERF2.md`: FE-on draw count 517 against a budget of 517 (513 + 4). `docs/handoffs/PERF-5.md`: 227 outlines among 494 draws, and its own verdict "PERF-4 (merged outlines): worth queueing? Yes"; no PERF-4 in QUEUE.json. `looks.js` `buildEdges` / `syncOutlines` read. **Correction to B:** outlines pick a light or dark material from the part's current colour and hide with the part, per render, so B's "merge per colour, zero visual change" would re-upload on every effort-colour change and is not guaranteed pixel-identical (blend order). Spec uses a per-part uniform state and a picture tolerance fixed in advance, with an off-by-default fallback | new task TOY-OUTLINE; TOY-PERF depends on it |
| 2 | Second-order step (tables at the half step, trapezoid position update) | `proto/step2_check.py` on Plan A's tables, free release from 134°, 100°, 70°: time-to-catch error 0.0001-0.0009 % against 0.07-0.10 % at 50 µs; 0.03-0.18 % against 1.4-2.2 % at 1 ms. Arrival speed better at 50 µs, mixed at larger steps. Only free flight checked | TOY-LEVER-REF, TOY-TRIG-REF: both steps implemented, the variant ships only if it passes every stability test; TOY-LEVER, TOY-TRIG port whichever shipped |
| 3 | "The lever never self-locks" as a stated property | `proto/selflock_check.py`: at µ 0.2 friction ≤ 0.33 of the string torque, smallest net return torque 0.05 N·m at 32.6° (thin, just above the catch). B's 6.75 / 11.71 / 5.84 N·m at 74° / 96° / 140° against mine 6.26 / 11.58 / 6.45: same picture | TOY-LEVER-REF acceptance: established for µ 0.1, 0.2, 0.3, a sticking band reported as a finding if one appears |
| 4 | Equilibrium invariance: held numbers do not depend on assumed inertia or hand | follows from the step's equations (every assumed term multiplies a speed or an acceleration); Plan A tested static agreement but not invariance | TOY-LEVER-REF and TOY-TRIG-REF tests (inertia ×0.5, ×2; hand ×0.1, ×10); one line in TOY-ACC's card |
| 5 | The bake asserts its own error bound | design point; Plan A asserted it in the test only | TOY-TAB: a column over T-grid is not served; frictionless sense stored as a third column |
| 6 | Cross-check of the trigger with TRIG-HOLD's table (hold_twin.json) | B's numbers found in `docs/handoffs/TRIG-HOLD.md`: hold −5.26°, held −0.42° (r331, µ 0.30), breaks 3.65° / 4.28°; `docs/trig_hold/hold_twin.json` exists with `rows`, `loads`, `mc` | TOY-TRIG-REF acceptance: case-by-case table, cases that cannot be reproduced listed |
| 7 | Bolt can be loaded only when the carriage clears the rail (≥ 2.5 mm) | `px2_twin/core/cycle_smooth.py`: `BOLT_SHAFT_R_MM = 2.5`; `cycle_adapters.py` puts the bolt on the rail only when `carriage_to_string_clearance_mm` ≥ that constant | TOY-SHOT: the "Load bolt" control follows the same rule, constant read from the pack |
| 8 | Reuse `PX2V.frameTime` / `?perf=1` and the existing `lite` detail level for the phone | `viewer.js` ~3383 `frameTime` on `measureFrameTime` (`polish.js` 358); `perf.js` `?perf=1`; `fe_stress.js` `detailLevel()` returns `lite` on small screens and software renderers | TOY-PERF: Measure works in Play, a phone link in the handoff; Play's lite switch drives the existing level |
| 9 | Cross-bolt safety as a stop at 1.03° | `docs/handoffs/SAFE-NEW.md`: trigger stops at 1.03° absolute nominal, 0.16-1.91° over tolerances, engages for rest −1.6…+0.10°. A stop is a clamp in the scheme; no new physics. Plan A had rejected a draggable safety (no model of the bolt), which still holds | new optional task TOY-SAFE (switch only, angle derived from data, depends on SAFE-GLUE) |

Also taken, small: a haptic tick on phones at the catch and the break, as an option that is off by default (TOY-POLISH).

## Rejected (12)

| Idea from Plan B | Why not | Check |
|---|---|---|
| Fixed 1/960 s step (1.04 ms) for both parts | Too coarse for what Gabriel asked to see: the trigger's return is 1.5 ms (1.4 steps); a 1/20 slow-motion frame is 0.83 ms, less than one step, so the motion would jump; B's "brace in 33.3 ms" is exactly 32 steps | arithmetic; `proto_results.json` `snap_to_brace_ms: 33.333`; Plan A's sweep: 1.9-2.2 % time error at 1 ms with the first-order step |
| Snap-back and trigger return shown at real time (1×) | 33 ms is two frames at 60 Hz: the user would see nothing. Plan A's 1/20 slow motion with the factor shown stays | arithmetic |
| "Brace-bounce" transient at about 18 Hz, labelled assumed | Invented motion with no model behind it. Rule: unmodelled cases are shown as unmodelled | the brief; Gabriel's first rule |
| Restitution 0.03-0.10 at the stops, settle at 8.17° after a rebound | Invented numbers; the stop impact has no model (Plan A: clamp, arriving energy shown, marker; optional study TOY-STOP) | B's own note: "the CAD has no stow detent" |
| Idle drag 0.03 N·m on the unloaded lever, viscous joint damping constants | Invented; Plan A's unloaded lever follows the hand and the gauge says no model exists | no source in the repo |
| Trigger rest −0.33° as Play's default, with a toggle to 0° | Would show a trigger that is not the build's: p2_sized rests at 0° (break 3.55° at 363.4 N). Play bakes from the build and follows it if the build adopts −0.33° | `data/twin/builds/p2_sized.json` (trigger_v3_candidate + TRIG-FIX/TRIG-NUT spec); TRIG-HOLD says "today: rest 0°" |
| µ presets 0.05 / 0.15 / 0.30 as user toggles in a drawer | The useful part (the band over µ) is already in TOY-TRIG-REF and shown on click; a what-if selector is scope beyond the brief. Noted for the backlog | Plan A TOY-TRIG-REF acceptance 3 |
| Break "3.90° at µ 0.15" as the toy's break | Wrong label: in TRIG-HOLD 3.90° is the worst creep with tolerances at 517 N and µ 0.30 at the −0.33° rest, not a nominal break at µ 0.15, and not the build's break | `docs/handoffs/TRIG-HOLD.md` line 184; Plan A read 3.551° from the build (not re-run at the merge) |
| Hand-over smoothed as a 1 → 0 ramp over 16.5 mm | A ramp is a guess; Plan A reads the force split from STR-HAND's own table through the latch pack. 16.5 mm is not a constant in `string_handover.py` (the window is computed by `handover_window`) | grep of `px2_twin/core/string_handover.py` |
| Phone budget on a Snapdragon 8 Gen 2 / A16 | That is a flagship. DESIGN_LOCK says "mid-range phone"; Plan A's budget (Snapdragon 7-series 2020-21, iPhone 11, JS 5× slower, 150 draws) is the honest one | DESIGN_LOCK §1 |
| "10× faster than CPython" as the JS cost estimate | Plan A measured the step in a real browser (97 ns held, 59 ns free); an estimate is not needed. B's own results file also disagrees with its plan (29.5 µs per substep measured, 6.6-8.7 quoted) | `scratch/toy_plan/bench_result.txt`; `proto_results.json` |
| Twelve wide tasks, engine written in JS first with no Python reference, 3 fixed bolts, millisecond assertions in tests | Plan A's split keeps a Python reference beside the sims for every browser model (the DESIGN_LOCK condition for browser compute), any bolt weight, and counters instead of milliseconds (house rule: the test machine renders in software) | DESIGN_LOCK §1 browser compute; PERF-5 |

## Already in Plan A (no change)

| Idea in Plan B | Where Plan A has it |
|---|---|
| Implicit (backward-Euler) hand spring-damper, unconditionally stable | THE_SCHEME step 2 |
| Exact Coulomb stick/slip by velocity projection, speed set to exactly zero | THE_SCHEME step 3 |
| Variable-inertia term ½ I′ω² | THE_SCHEME step 1 and the lever model |
| Stops as clamps, events as before/after comparisons, latch cannot be skipped | THE_SCHEME steps 4-5 |
| Fixed-step accumulator, same result at 60 and 30 Hz | section 0; TOY-LEVER-REF, TOY-TRIG-REF tests |
| Shot, release and ring-down baked and replayed; trigger live against its spring after the break | section 0; TOY-SHOT-REF, TOY-SHOT, TOY-TRIG |
| Both friction senses in the carriage statics | TOY-TAB (B adds the frictionless one as a stored column: taken, row 5) |
| Closed-form lever linkage (B: 5.7e-14 mm; A: 3e-14°) | TOY-TAB, TOY-SHELL |
| Contract-v1 live sample fed to the existing Animator, overlays, HUD | TOY-SHELL |
| FE: moving pins, linear scaling with ratio check and validity limits, nonlinear parts never extrapolated | TOY-FE (server's maths ported and compared at every timeline sample, status and reason included) |
| Quiet ≈ marker, accuracy popover on click | TOY-ACC |
| 44 px touch targets, orbit off only during a grab | TOY-POLISH, TOY-SHELL |
| Dry fire with warning chip to the model's valid end | TOY-SHOT |
| Main thread, no worker; WebGL2; no modal ring-down | section 3 "Not used" |
| 2D views follow the live state without per-frame rebuilds | TOY-2D |
| Default view unchanged, checked | every web task's acceptance |

## Smaller first playable step?

Looked for; not found. Plan B's first playable slice needs five tasks (TOY-01, 02, 04, 05, 07), Plan A's four
(TOY-TAB, TOY-SHELL, TOY-LEVER-REF, TOY-LEVER), and Plan A's TOY-SHELL already lets the lever be grabbed and moved
by itself after two.
