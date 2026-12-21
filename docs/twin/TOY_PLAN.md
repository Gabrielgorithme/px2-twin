# PX2 twin: the playable "toy" mode ("Play") — merged plan, 2026-12-15

Note: this is a plan and a task list. Nothing is built and nothing is queued. Two plans were written to the same
brief: Plan A (Fable, 12-14, read against main `b1bb5f5a`) and Plan B (Gemini Argon, 12-15). This is Plan A with the
ideas of Plan B that held up when checked against the code and the numbers (main `2114bec2`). Each adopted idea is
marked "(from Argon)" where it first appears; `ADOPTED.md` lists every idea of Plan B, kept or not, with the
check. Tasks: `TASKS.json` (17 to queue, 5 optional and held), one spec each in `specs/`. Decisions:
`DECISIONS.md` (none needs you; three things for you to know are at its top).

Your words (12-14): "Instead of a linear timeline, have it actually be a playable 'toy' model. You pull the lever and
release it midway, it snaps back. You can test the trigger getting pushed back by the string force until a certain
point by pulling it a bit and then releasing." And: "we have to play with what can be pre-baked, what can be reduced
to hardware-accelerated equations, and so on, all while preserving physical and scientific accuracy."

## 0. The trick (second pass, 12-14 evening)

Your follow-up (12-14): "The 'no compute in the browser' rule is a bit arbitrary. The real intent is 'it should run
smoothly on any modern laptop or phone' [...] what would give me confidence is 'here's the magic trick as to how we
can make this play out smoothly in real time'. I know for example once the nut slips against the sear, there's no
going back so it can stay fully baked until then. The trigger and lever 'both way realtime dynamics' is where we need
the agent to be John Carmack."

So the browser may compute, the bar is "smooth on any modern laptop or phone", and this section is the trick. It
replaces the shot-in-the-browser idea of the first pass with your point: from the break onward, bake.

### The trick in plain words

1. **Each part you hold is one number on rails.** The lever is one angle. The trigger is one angle. Everything else
   in the bow (limb shapes, cams, string, nut, sear, every force) is a function of that one number, and the sims
   already know that function. We bake it into small tables. "Simulating the bow in real time" then means "move one
   number correctly, and look everything else up".
2. **Moving one number correctly is about 40 arithmetic operations.** It needs the part's inertia, the torque the
   mechanism gives at that angle, the friction it can give, and the hand. All are table look-ups at a known index
   (uniform tables, no search). We take 20 000 steps per simulated second for the lever and 100 000 for the trigger.
3. **Your hand is a spring with a force limit, not a position.** The cursor says where your hand wants to be. A
   spring and damper pull the part toward it and can never pull harder than a hand can (150 N on the lever, 45 N on
   the trigger). The gauge shows the spring's force. Hold still and it is the sims' static force. Let go and the
   spring is gone: the force is exactly zero and the mechanism does what its own equations say. The hand never edits
   the mechanism's state; it only applies a force, like a real hand. The physics is not changed by being played with.
4. **Friction is a limit on speed change, not a force with a sign.** In one step friction can remove at most a known
   amount of speed. If the part is slower than that, its speed is set to exactly zero. That one rule gives stick and
   slip with no chatter, and the trigger's "stays where you leave it" band is not programmed anywhere: it appears
   wherever the mechanism's push-back is smaller than what friction can hold.
5. **Stops and events are comparisons, not stiff springs.** The stow stop and the rear stop clamp the angle and zero
   the speed (the energy arriving is recorded). The catch, the sear dropping in, the hand-over and the break are "did
   the angle cross this value during this step": a flag flips and selects the next table. With one number and a
   before/after comparison nothing can be skipped, however fast the part moves.
6. **After the break, nothing is computed.** You said it: once the nut slips there is no going back, so nothing you
   do can change the shot. The shot and the ring-down are the audited shot sim's own output for that bolt, baked on
   the server and replayed by time. Before the break everything is live, because you can still change your mind.

### Why it cannot blow up, jitter or tunnel

| Danger | Why it does not happen | Checked in the prototype |
|---|---|---|
| A stiff hand spring makes the part ring or explode | The spring and damper are solved inside the step (one division, closed form), so any stiffness and any step are stable | hand 100× stiffer, steps from 50 µs to 20 ms: always finite and inside the stops |
| The integrator invents energy | The scheme can only lose energy at the shipped step; the ledger (hand work = stored + friction + stops + kinetic) is kept every step | energy created: 0.000 J at 50 µs, negative (lost) up to 5 ms; only at 20 ms, 400× the shipped step, does it create any |
| Friction makes the part buzz around zero speed | Speed is set to exactly zero inside the friction limit; a stuck part with no hand on it is put to sleep | released at 3.196° the trigger ends at 3.196°; lever held: 2e-12 rad/s left |
| A falling force curve runs away from the hand | Hand force falls after its peak (88 → 55 N) and the trigger pull falls all the way (12.3 N → 0 over 3.5°): a constant force would run away. The spring is stiffer than the steepest fall, so you can stop anywhere. If you hit the force limit it does run away, and that is the real behaviour | slow pull through the whole trigger creep follows the sim's curve to 0.002 N |
| The lever passes the catch or a stop between two steps | Events are before/after comparisons on one number; stops are clamps | full-draw release at a 1 ms step still ends at the stop |
| The picture stutters when the frame rate changes | Physics runs in fixed steps from an accumulator; the hand's target is ramped across the steps of a frame; the picture is interpolated between the last two steps | 60 Hz and 30 Hz frames give the same catch time, the same stop energy, the same break angle |
| A shaky cursor makes the gauge flicker | The hand's stiffness is set from the pointer's resolution: one pixel of hand motion changes the force by less than a quarter of the friction band, so a still hand means a still part. The trigger uses a precision drag (the creep spans about 150 px whatever the zoom) | design rule; to be tuned in the first slice |
| Two runs differ | Fixed step, inputs as step-stamped events, no randomness | same script, same numbers at both frame rates |

### What is in the tables

| Table | Axis | Resolution | Size | Error against the sim |
|---|---|---|---|---|
| Lever dynamics: string torque, friction torque, inertia, its slope, stored energy | lever angle, uniform | 1024 nodes over 7°–139.7° | 20 kB | hand force 0.004 N of 88 N, string force 0.009 N of 399 N (measured at the sim's own samples) |
| Bow display: about 24 scalars (tensions, loads, strain, cam angle...) and one 31-point limb shape | lever angle, uniform | 512 nodes | about 170 kB | to be measured by TOY-TAB; target 0.1 % and 0.02 mm |
| Trigger: pull-sense and return-sense finger torque, sear and nut angles, contact loads | trigger angle, uniform | 1/64° (289 nodes to 4.5°) | 7 kB | 0.002 N of 12.27 N against the build's latch sim curve |
| Latch closing and hand-over | carriage travel, per direction | the sim's 255 frames | about 12 kB | the sim's own frames |
| Baked shot, per bolt weight | time | the sim's 50 µs samples (171 for the launch) plus the ring-down | 16 kB + about 12 kB | replay error 0.0002 mm on bolt position with a quarter of the samples (cubic, using the stored speeds) |

Everything the hand-driven play needs is under 250 kB. Each bolt weight adds about 30 kB.

### What runs, and what it costs

Per step, per awake part: 4 table look-ups, the hand spring (one square root, a few divisions), the friction clamp,
the stop clamp, three energy sums. Per frame: one look-up of the display tables (about 90 numbers) and the handing of
those numbers to the picture.

| | Steps per 60 Hz frame at real time | PC, measured | Mid-range phone, assumed 5× slower |
|---|---|---|---|
| Lever held (50 µs steps) | 334 | 0.03 ms | 0.16 ms |
| Trigger held (10 µs steps) | 1667 | 0.16 ms | 0.8 ms |
| Both at once (cannot happen with one finger) | 2001 | 0.20 ms | 1.0 ms |
| Display tables | 1 | 0.001 ms | 0.005 ms |
| At 30 Hz (a slow phone), both | 4001 | 0.39 ms | 2.0 ms of a 33 ms frame |

Measured: 97 ns per held step and 59 ns per free step, plain unoptimised JavaScript in headless Edge on this PC
while three workers were running. So the physics is about 1 % of a laptop frame and at most 6 % of a phone frame. The
frame is spent drawing, and that is where the speed work goes (section 6).

**Phone budget I design to:** a mid-range phone of 2020-2021 (a Snapdragon 7-series Android, an iPhone 11): JavaScript
5 times slower than the number above, a GPU that is comfortable with about 150 draw calls and 250 000 triangles at a
pixel ratio capped at 2. Per 16.7 ms frame: physics ≤ 1 ms, tables to picture ≤ 0.5, moving the parts ≤ 3, drawing
≤ 10. If a phone only reaches 30 fps the motion is still the same motion, because the physics does not depend on the
frame rate. The physics time per frame is shown in the accuracy card, so you can read it on your own phone.

### What is live and what is baked

| | Live or baked | Why |
|---|---|---|
| Lever in the hand, lever let go, re-grabbed in flight, hitting the catch and the stop | live | two-way: you can change your mind at any moment |
| Latch closing, sear dropping in, hand-over to the nut | live, by table on carriage travel | follows the lever |
| Trigger creep, pushed back by the string, the hold band | live | two-way |
| The break | live event | the last moment you decide anything |
| Nut and sear flying open | baked (TRIG-STOPS' release model, replayed) | no way back |
| Launch, bolt, stop peak, ring-down, coming to rest | baked: the shot sim's own run for that bolt weight, replayed by time | no way back; and it is the audited sim itself, with no second copy of its physics to keep honest |
| Trigger after the break (falls away from the finger, runs to its stop) | live, spring only | still in your hand |
| Dry fire | baked, to the model's valid end | as above |

Bolt weights: the server bakes a grid (every 10 gr from 100 to 600, plus the three reference bolts and the dry fire)
once per build in the background, about 5 minutes of one core. Those are instant. Any other whole-grain value is one
short wait the first time and cached after. Nothing is interpolated between bolt weights.

Where the seams are, and that they are marked:

- **Break → shot.** The live latched state and the shot sim's first sample differ by 0.268 mm of string and 0.89° of
  cam (two models meeting; the timeline has the same seam). The shot sim itself has the string slack for the first
  0.25 ms, and the blend sits inside that. It is a display blend and is marked as one, as today.
- **Latch opening.** Replayed beside the shot from a separate model; the shot assumes an instant release. Marked.
- **End of the ring-down → rest.** The baked run ends by the sim's own settle rule; the last small step to the rest
  state is a display blend, as today.

### The proof (prototype in `C:\PX2work\scratch\toy_plan\`)

`trick_proto.py` mimics the shipped per-step arithmetic in plain Python on the cached p2_sized build; `trig_tables.py`
pulled the trigger tables out of the latch sim (both friction senses); `bench.html` is the same step in JavaScript.

| Test | Result | Tolerance |
|---|---|---|
| Lever pulled to 20 angles and held: hand force against carriage_statics | 0.0004 N difference | 0.1 N |
| Lever pulled in 1.5 s, hand force while moving against the sim's static value at the lever's own angle | 0.11 N at 60 Hz, 0.22 N at 30 Hz (the lever's real inertia) | — |
| Lever let go at 134°, 100°, 70°: time to the catch against a tight-tolerance solution of the same equations | 29.310 / 24.851 / 30.640 ms against 29.339 / 24.877 / 30.662: 0.07-0.10 % | 0.3 % |
| Same, speed at the catch | 0.14-0.25 % | 0.3 % |
| Pull to 100°, hold, let go, at 60 Hz and at 30 Hz frames | identical: catch after 24.900 ms, 5.546 J into the stow stop, energy ledger closed to 0.009 J of 8.93 J | same at both |
| Largest move of the drawn lever between two 60 Hz frames during the 1/20 snap-back | 3.9° | smooth |
| Trigger pulled slowly: finger force at 56 angles against the build's latch sim curve | 0.002 N difference of 12.27 N | 0.1 N |
| Trigger nudged to 1.47° and let go | back at rest in 1.46 ms (reference 1.468), same at 60 and 30 Hz | 0.5 % |
| Trigger let go at 3.196°, inside the band | stays at 3.196°, same at 60 and 30 Hz | stays |
| Trigger pushed on | breaks at 3.4912° with the finger force at 0.0 N, same at 60 and 30 Hz | table's break |
| Random grabbing for 3 s, hand 1× and 100× stiff, steps 50 µs to 20 ms | always finite, always inside the stops | never fails |
| String stays on the hooks during a full-draw snap-back (hook force / static force) | never below 0.62 | > 0 |

What the prototype is not: its lever inertias are the same hand sums as before, its return-stroke friction is assumed
equal to the pulling friction, and the trigger's inertia is a hand sum. Those change the numbers of the motion, not
whether the method is stable or cheap; the first model tasks replace them. The step is first order: at 50 µs the
lever's flight is within 0.25 % of the exact solution of its equations, the trigger's within 0.5 % at 10 µs, and
that bound is stated in the accuracy card.

Two things the prototype turned up:

- **The trigger returns by itself below 2.93° and friction holds it from there to the break** on p2_sized at its
  363.4 N latched load (assumed friction 0.15 and 0.005). This is computed from the latch sim's own torque balance in
  both friction senses, so it supersedes the rougher figure in the summary below.
- **The latch sim carries four pull models that differ by up to 0.6 N and 0.06° at the break.** The build's reported
  break (3.551°) uses the "flat" string model; the reported force uses the largest of the four; my tables used the
  "contact" one and break at 3.491°. Play must take the curve and the break from one model and show the spread as a
  band. TOY-TRIG-REF has that as a requirement.

### What the second plan changed in the trick (merge, 12-15)

Plan B reached the same trick on its own: one number per hand-held part, tables baked from the sims, a hand that is
a spring solved inside the step, friction as an exact stick rule, stops as clamps, everything after the break baked.
Two independent plans agreeing is the main result. What it added, each checked before it was taken:

| Idea | Check | What changes |
|---|---|---|
| A second-order step: read the tables at the half-step angle and advance the angle by the mean of the old and new speed (from Argon) | Run on Plan A's prototype tables, lever let go from 134°, 100°, 70° (`toy_merge/proto/step2_check.py`): error on the time to the catch 0.0001-0.0009 % against 0.07-0.10 % at 50 µs, and 0.03-0.18 % against 1.4-2.2 % at 1 ms. Arrival speed: better at 50 µs (0.005-0.11 % against 0.14-0.25 %), not in every case at larger steps. Free flight only; not checked with the hand attached or under torture | TOY-LEVER-REF and TOY-TRIG-REF implement both steps and ship the more accurate one only if it passes every stability test. The step sizes stay 50 µs and 10 µs |
| "The lever comes back from everywhere" must be shown, not assumed (from Argon) | On the prototype tables at µ 0.2: friction is at most 0.33 of the string's torque; the smallest net return torque is 0.05 N·m at 32.6°, just above the catch (`toy_merge/proto/selflock_check.py`). Plan B's own figures at 74°, 96° and 140° (6.75, 11.71, 5.84 N·m) agree with mine (6.26, 11.58, 6.45) within the difference of the two prototypes | A test in TOY-LEVER-REF for µ 0.1, 0.2, 0.3. The thin margin near the catch means a stickier slot could leave the lever standing just above brace; if so Play shows it and says so |
| Held numbers cannot depend on the assumed inertias (from Argon) | It follows from the equations: at rest every term carrying an assumed input is zero | A test in both model tasks (inertia ×0.5 and ×2, hand ×0.1 and ×10: no held number moves) and one line in the accuracy card |
| The bake refuses to serve a table that misses its error bound (from Argon) | Design point | TOY-TAB |
| The trigger model is compared with TRIG-HOLD's audited table (from Argon) | Plan B's figures match `docs/handoffs/TRIG-HOLD.md`: hold −5.26°, held −0.42° at 331 N and µ 0.30, breaks 3.65° and 4.28°, all at the −0.33° rest. They are not the twin build's trigger (rest 0°, 363.4 N, break 3.55°) | TOY-TRIG-REF: a released trigger at half creep returns exactly where TRIG-HOLD says it is held, case by case |

Not taken from Plan B's trick: its 1/960 s step. The trigger's return takes 1.5 ms, which is 1.4 such steps, and a
slow-motion frame at 1/20 is 0.83 ms of bow time, less than one step, so the picture would move in jumps. Its own
snap-back time, 33.3 ms, is exactly 32 steps. Plan A's steps stay.

## 1. Plain summary

What you will be able to do, phase by phase:

1. **Phase 1, the lever.** A new mode, "Play", next to the timeline (the timeline and today's look stay exactly as
   they are; Play is off until you open it). You grab the cocking lever with the mouse and pull. The limbs bend, the
   cams turn, the string comes back, and a small gauge shows the hand force the sims give at that angle. Let go
   midway: the lever snaps back under the string force, in slow motion, because the real thing takes about 30 ms.
2. **Phase 2, the latch and the trigger.** Pull the lever all the way: the nut closes, the sear drops in, the string
   is handed from the carriage to the nut, and you push the lever back to stow. Then grab the trigger. Pull it a
   little and let go: the string load pushes it back to rest. Pull further and you find the point where it no longer
   comes back, then the break.
3. **Phase 3, the shot.** Past the break there is no way back, so the shot is not computed in the browser: it is
   the shot sim's own run for that bolt weight, baked on the server and replayed, then the ring-down, then everything
   comes to rest (section 0). Bolt weights on a 10-grain grid are baked ahead and are instant; any other value is one
   short wait the first time. No bolt loaded means a dry fire, with its warning.
4. **Phase 4, live stress.** The stress colours, the effort list and the check markers follow whatever state you
   hold the bow in, not a timeline position.
5. **Phase 5, polish.** An "accuracy" card on click (what model is behind each number and how far it is from the
   full sim), the 2D section views following your hand, touch on the phone, reset, 60 fps tuning.

What stays honest:

6. Every number in Play comes from one of four places, and says which: a **table baked from the existing sims**
   (tested against the sim between the table's points), a **small dynamic model** (the lever and the trigger in your hand) written first in Python next to
   the sims and then ported to the browser (tested against its Python twin), a **baked run of a sim** replayed
   as it is, or an **assumption** (a small marker,
   explained on click). Nothing is called validated.
7. Play is tested against the timeline: the same state gives the same numbers within a stated tolerance.
8. Where no model exists, Play says so and does not invent one. Today that is three things: what happens when the
   whipping lever hits its stop, firing while the carriage is still in the string's path, and the bow coming to rest
   after a dry fire.

Three things I found that you should know now:

9. **Letting the lever go at full draw is violent.** A quick estimate from the cached p2_sized curves: the lever is
   back at the catch position in 25 to 31 ms, the grip moving at 20 to 25 m/s, with 8.5 to 13.6 J in the lever (the
   bow stores 15.9 J on the hooks). Estimate only (hand-lumped inertias, crude friction); the first model task makes
   it a real number. Nobody has sized the stow stop, or your fingers, for that.
10. **The timeline shows the wrong holder's curve while cocking.** During the draw the string sits on the carriage
    hooks, where the sims give 380.6 N peak string force and 88.4 N peak hand force. The timeline plays the nut-seat
    curve instead (366.9 N and 85.4 N, 3.7 % lower), with a note. Play will use the hooks curve.
11. **The trigger has a "stays where you leave it" band.** With the twin's assumed friction, the trigger springs back
    from below about 3.05°, and from there to the break (3.71° in that calculation, done at 328 N; p2_sized breaks at
    3.55° at its 363.4 N) friction alone holds it. That is one subagent's quick calculation with the latch sim's own
    functions, not an audited result; phase 2 makes it one. (Second pass, from the latch sim's torque balance in
    both friction senses on p2_sized: it returns below 2.93° and holds from there to the break. Section 0.)

17 tasks to queue, 5 optional ones held. None of the open decisions needs you (section 11 and `DECISIONS.md`).

## 2. What the toy is, physically

### 2.1 The state: contact states, not phases

The timeline has phases (draw, latch, trigger_pull, launch...). A toy has no script, so the state is what touches
what:

| State variable | Values | Who sets it |
|---|---|---|
| lever angle θ | 7° stowed, 32.02° catch (string at brace), 134.02° full draw, 139.69° rear stop | hand or dynamics |
| trigger angle φ | 0 rest, break 3.55° (p2_sized, 363.4 N latched), 15.3° held by the sear after a shot, 20.5° stop | finger or dynamics |
| string holder | `brace` (on nothing), `hooks` (carriage), `nut`, `free` (shot) | events |
| latch | `open`, `closing` (last 5.3 mm of travel), `latched` (sear in), `released` | events |
| bolt | none, loaded (mass in grains), in flight, gone | button + shot |
| shot clock | time since the break, an index into the baked run for the loaded bolt | replay |
| toy clock | sim time, time scale | integrator |

Everything else follows from these: limb shapes, cam angles, string paths, tensions, axle and tip loads, slot
normals, nut and sear angles, contact forces, stress.

Driven by the user: θ and φ only, plus buttons (load a bolt, bolt mass, string EA, reset). I looked for a third
handle and did not find one worth it. The safety bolt is not in any sim (SAFE-NEW gives only its stop angle), so a
draggable safety would be an assumption dressed as a model; it is left out. A Safe / Fire switch that only applies
that stop angle is honest and is the optional task TOY-SAFE (section 4).

### 2.2 What is quasi-static and what has dynamics

| Motion | Real duration | Treatment |
|---|---|---|
| lever held by the hand | seconds | 1-DOF model with a virtual hand; at hand speed it equals the statics tables |
| lever let go under load | 25-50 ms (estimate) | 1-DOF dynamics, live, slow motion |
| lever unloaded (7° to 32°, and after the hand-over) | seconds | follows the hand; no force model exists, gauge says so |
| nut closing, sear dropping in | follows the carriage | geometry table against carriage travel, as the timeline |
| hand-over hooks to nut (6-9 mm of return travel) | follows the carriage | force-split table (STR-HAND), feeds the lever model |
| trigger held by the finger | seconds | 1-DOF with a virtual finger; equals the latch sim's statics |
| trigger let go | about 3 ms | 1-DOF dynamics with stick/slip, live, slow motion |
| nut and sear opening at the break | 0.4-2.3 ms | replay of TRIG-STOPS' release model, shown beside the shot, marked not coupled |
| launch | 6.5-9.3 ms | baked: the shot sim's own run, replayed in slow motion (section 0) |
| stop peak, ring-down | to 75-142 ms, then rest | baked: the same run, replayed, slow motion easing toward real time |
| bow after a dry fire | model ends 0.2 ms after brace | plays to the model's end, then a marked display-only settle |

The lever and the trigger run live. Everything from the break onward is a replay of the sims' own runs (section
0). (Merge note: Plan A's first pass integrated the shot in the browser; its second pass and Plan B both bake it,
and this section now says so.)

### 2.3 Making milliseconds playable and still honest

The toy has **one clock** with a visible time scale, and within a regime the motion is to scale:

- hand on a part: real time (1×);
- lever or trigger in free flight: 1/20 by default;
- shot: 1/400 by default (today's default), to the end of the ring-down as on the timeline (Gabriel 12-21, PLAY-RING-SETTLE;
  before: easing to 1/20 through the ring-down);
- the chip shows the factor at every moment ("1/400"), in the style of today's slow-motion control, and you can
  change it.

This is more honest than today's timeline, whose loading phases are "not to time scale". Grabbing a part during
slow motion is allowed; the clock eases back to 1×.

## 3. Pre-baked or live: each piece

Three tolerances are used throughout. They are stated before any measurement, and a task may tighten but not loosen
them:

- **T-grid** (table against the sim between table points): 0.1 % of the quantity's peak over the stroke, with floors
  of 0.02 mm, 0.02°, 0.1 N.
- **T-port** (browser against its Python reference, same scheme, same step, same events): 1e-9 relative after
  every step for the lever and the trigger, and for the shot's replay (same arithmetic in the same order).
- **T-step** (second pass; the shipped fixed step against a tight-tolerance solution of the same equations): 0.3 %
  on the lever's flight time and arrival speed, 0.5 % on the trigger's return time.
- **T-state** (Play against the timeline at the same state, same holder, same model): 0.1 % with the same floors.

| Piece | Source model | Reduction | Error bound and test | Where it stops being valid |
|---|---|---|---|---|
| Lever, midarm, carriage poses | slider-crank closure (`carriage_statics._lever_joint`) | none: closed form in JS | prototype: closure equals the sim to 3e-14°; test at every sim sample | none inside 7°-139.69° |
| Bow state against draw (limb shapes 31 pts × 4, string and cable shapes, cam angle, tip pose, Tp, Ts, axle, tip, clamp loads, strain, energy) | draw_force `hook_points` + `overtravel_points` | 1-D table on rear-pin x, linear | T-grid, measured against an independent finer solve; prototype on the cached 300-point table: 0.05 N on 380 N, 0.02 N on 88 N at half density | static, no hysteresis; gap between brace and the first point (2.6 mm) and the 7-point overtravel must be solved finer by the bake |
| Hand force, midarm force, slot normals | carriage_statics `hook_points` | 1-D tables, **two friction senses** (pulling, returning) | T-grid; the returning sense is a new solve of the same 3×3 statics with friction reversed | μ 0.2 assumed; friction only in the slots (none at pivots, hooks); normals taken from statics during fast motion |
| Lever snap-back | new 1-DOF model: I(θ)θ̈ + ½I′θ̇² = Q_string(θ) + Q_friction(θ, sense) + Q_hand | reduced: rigid string, bow slaved to the draw | T-port; and against the shot model's elastic-string equations with the lever's referred mass on the nock: the difference is measured and shown (target 2 % on arrival time and energy; if over 5 % the model gets the elastic string) | stop impact not modelled; inertias from CAD volume × density (assumed); pivot friction none |
| Latch closing, sear drop, hand-over | latch_contact approach, rear_stop, pull_away frames; STR-HAND hand-over | 1-D tables on carriage travel, per direction | T-grid on poses; the catch event at the sim's own travel | kinematic wedging rule, no forces while closing (as the timeline); reversing before the sear is in: a rule to be established from the sim (TOY-LATCH-TAB) |
| Trigger creep: sear, nut poses | latch_contact `_pull_pose` | 1-D table on φ (pose is pure geometry) | T-grid | 0 to break |
| Finger force | latch_contact `_finger_torque`, `_finger_for_tau_str` | exact: F = a(φ) + b(φ)·F_string per friction sense, tabulated on φ | T-grid; affine in string force checked at 3 forces | kink where the nut-sear slip sense flips (1.5-2°): table must have a node there; μ 0.15 / 0.005 assumed |
| Break angle | latch_contact `_static_hold` | 1-D table on string force | within the sim's own 2⁻¹² ° lattice | — |
| Trigger let go | new 1-DOF with Coulomb stick/slip between the two friction senses | reduced | T-port; static limit equals R6's neutral angle within T-grid | trigger inertia from CAD (assumed); constant spring torque as the sim (150 N·mm), the real spring's rate is `assumed` and differs by 5 % over the creep |
| Nut and sear opening | `docs/trig_stops/release_model.py` | replay of a baked trajectory | replay equals the model's output | not coupled to the shot (the shot assumes an instant release; the release model's own estimate is −0.010 on efficiency, assumed) |
| Shot and ring-down | shot_dynamics BAL-03 `simulate`, `ringdown.py` | **none: baked.** The sim's own run per bolt weight (10-grain grid ahead, others on demand), replayed by time with cubic interpolation using the stored speeds; shapes from a 1-D bow table on the cam coordinate. EA is a build input: a new EA is a new build, as today | replay equals the sim's samples (0.0002 mm on bolt position at a quarter of the samples); headline numbers are the sim's own; late ring-down compared by envelope and settle band only (the sim itself settles at 75-142 ms depending on step) | BAL-03 is "lumped, upper estimate": no limb modes, no axle friction, no hysteresis (SHOT-FLEX: about 0.04-0.08 of efficiency); dry fire ends at β −6 mm |
| Stress fields, linear parts | FE fields × server scale | same formula evaluated in JS from the live loads, same shaders | JS uniforms equal the server's at every timeline sample (1e-6) | as each field's status says today |
| Stress, moving-load plates, superposed risers | FE-MOVE3 pins, TWIN-FE-TIME weights | same | same | same |
| Stress, lever chain (PlateArm, PlateMidarm, PlateSlider, ArmSpacer) | one solve at the rear-stop pose scaled by magnitude | none available | — | **not direction-true away from the rear stop**; marked ≈ in Play until TOY-FE-ARM (optional) |
| Effort rows, check markers | `effort/model.py` `row_value`: u = k·\|load\|ⁿ / allowable | same formula in JS, rows table already shipped | equal to the server's effort block at every timeline sample (1e-9) | rows' own validity (`phases`) mapped to contact states |

Not used, and why:

- **Modal reduction for the limbs.** The audited shot model has no limb modes (limbs are slaved to the cam
  coordinate). Adding modes would be new physics beyond the model Play must agree with. SHOT-FLEX estimates their
  effect at −0.0017 of efficiency. Not worth it now.
- **Interpolating over bolt mass.** Not done: each bolt weight shown is its own run of the sim.
- **The shot integrated in the browser.** Dropped after your follow-up: nothing the user does after the break can
  change it, so a second copy of the shot physics in JavaScript would add risk and no play. Kept as an optional
  task (TOY-SHOT-JS) in case you want any bolt weight with no wait and no server.
- **A 1-DOF rigid-string shot.** Rejected: it loses the slack-and-snap, every stop peak and every load, and gives
  95 % efficiency against 79 %.
- **WebGPU, workers, WASM.** Not needed. The physics is about 2000 tiny steps per frame, 0.2 ms on the PC. The frame budget is
  spent in scene updates and draw calls (section 6).

## 4. Interaction

- **Grab.** Hovering the lever grip or the trigger blade in Play shows a grab cursor and the part's existing
  selection outline. Press and drag: orbit is suspended for that gesture. The cursor ray is intersected with the
  part's motion plane (the XZ plane through the grip) to get a target angle about the pivot; seen edge-on, the
  screen-space tangent is used instead. The trigger is small, so its hit area is enlarged and the existing Trigger
  close-up view is the natural place to play with it.
- **Feeling the force without feeling it.** Three cues, all in the existing style:
  1. the part **lags the cursor** through a virtual hand: a spring that can give at most the hand-force limit (150 N,
     the design limit). Where the lever is heavy the lag grows; a thin ring marks where your hand is;
  2. a **force gauge** at the grip: the hand force now, the sim's quasi-static value at this angle, and the limit;
  3. the existing **hand and finger force arrows** scale live.
  The virtual hand's stiffness is an assumption about you, not the bow, and is marked as such. Held still, the hand
  force equals the statics table.
- **Letting go.** The part is released with its current speed. The clock goes to slow motion. The lever swings to
  the catch position, the string stops at brace, and the lever carries on to the stow stop with the energy shown
  ("arrives with X J"). The stop itself is not modelled: the lever is brought to rest there with a marker.
- **States the user can cause.**
  - lever released before the sear is in: snap-back;
  - lever released after the catch: a small kick from the hand-over, then it coasts;
  - trigger pulled with nothing latched: spring only;
  - trigger pulled with no bolt: **dry fire**, with today's warning chip, played to the model's end;
  - trigger pulled while the carriage is still back (lever not returned): **no model** (the string would hit the
    hooks and throw the lever). Play does not fire and shows a marker saying why. See decision D5;
  - trigger held pulled while cocking: the sear cannot catch; the lever snaps back when released.
- **Loading a bolt.** The "Load bolt" control works only when the bow is cocked and the carriage is out of the
  bolt's place: the same clearance rule the timeline uses to put the bolt on the rail (stow clearance at least
  the bolt shaft's radius, 2.5 mm, `BOLT_SHAFT_R_MM`) (from Argon; the rule and the constant are in the code).
- **A tick you can feel**, on a phone: an option, off by default, that vibrates once at the catch and at the
  break (from Argon).
- **Safe / Fire** (optional task TOY-SAFE, from Argon): a switch that stops the trigger where SAFE-NEW's
  geometry stops it (1.03° nominal, 0.16-1.91° over tolerances). A stop is a clamp in the scheme, so it needs
  no new model; the bolt's own push is not modelled and is not played.
- **Reset.** A button returns to rest (stowed, uncocked). It is a teleport, labelled as such. "Cocked" and "ready to
  shoot" starting points are offered beside it so you don't have to cock every time.
- **Layout in Play.** The timeline bar is replaced by a state strip of the same height: holder, latch state, time
  scale, bolt. The HUD keeps its place and style. Nothing else moves.

## 5. Architecture

```
Python (truth)                              Browser (Play mode only, loaded lazily)
px2_twin/sims/*            ──bake──▶  toy pack (tables + manifest + error bounds)
px2_twin/sims/toy_dynamics    ref      GET /api/twin/toy_pack?build=…
  lever_model.py           ◀─tests─▶  toy/lever.js      ┐
  trigger_model.py         ◀─tests─▶  toy/trigger.js    │ toy/core.js: clock, contact
px2_twin/twin/toy shot pack ◀─tests─▶ toy/replay.js     ┘ states, fixed-step integrator
                                         │ live state
                                         ▼
                              toy/live_sample.js: one contract-v1 sample, rebuilt in place
                                         │
        ┌───────────────┬───────────────┼────────────────┬──────────────┐
     animate.js      overlays      hud / gauge     fe_stress, effort    2D sections
```

- **Beside the timeline, not replacing it.** `setU()` and everything behind it are untouched. Play adds
  `applyLive(state)` next to it. The toy modules are imported only when Play is opened (`?play=1`, or the "Play"
  link in More → Modes), so the default page loads the same files and passes the same counters as today.
- **The live sample.** The lowest-disturbance route found in the code: Play builds **one sample in the contract's own
  format** (poses, shapes, scalars, forces, contacts, `string_holder`, a provenance per field) and mutates it in
  place every frame. The Animator, the overlays, the 2D sections and the HUD already read that format; they are
  handed a one-sample payload with index 0. The sample is checked against the contract's JSON schema in the tests.
- **Phase names become contact states.** The few places that switch on a phase name (which FE field group, which
  limb state, which effort rows) get a small function of the contact state instead, tested to give the same choice
  as the phase at every timeline sample.
- **Main thread.** Physics, sample building and uniforms on the main thread; no worker. Fixed substeps (lever 50 µs,
  trigger 10 µs; the shot is a replay and has no step), accumulated from the frame time × time scale. Substeps
  per frame are capped; if the cap bites, the clock slows and the chip shows it. Play never drops physics steps.
- **Determinism.** State advances only by `step(n)`. Inputs are events stamped with a step number. The same event
  list gives the same trajectory, bit for bit in one browser. A session can be recorded and replayed.
- **Tests without the page.** The toy's physics core has no DOM and no three.js. A bare test page loads only the core
  and a pack, runs scripted event lists and writes JSON; pytest drives it through the existing headless harness and
  browser lock, and compares with the Python reference **computed in the same test** (no pinned numbers to drift
  when E37-SWITCH or a mesh refresh lands). There is no Node on the PC, so a browser is needed, but this page loads
  in seconds. In-page `?selftest=toy` covers the wiring.
- **Pack format.** JSON over the existing gzip: `tables[name] = {x: {name, unit, values}, columns: {name: {unit,
  provenance, source, values}}, interp, valid: [lo, hi], error: {bound, measured, against}}`, plus
  `manifest = {build, sim versions, build hash, created}`. The pack is baked from the build cache on first request
  and cached beside it.

## 6. Speed

- **Merge (12-15): the outlines first (from Argon).** The draw count has no room left: with stress colours on,
  the desktop page draws 517 times against a budget of 517 (`docs/handoffs/FIX-PERF2.md`), and 227 of the 494
  draws PERF-5 counted are part outlines, one draw per part. PERF-5 itself concluded "PERF-4 (merged outlines):
  worth queueing? Yes" (up to 5-6 ms of a 30-36 ms step, an estimate) and it was never queued. Plan B put it in
  its first wave; that is right, and it is now its own task, TOY-OUTLINE, with no dependency, so it runs beside
  the first toy tasks and the timeline gets faster too. What Plan B missed: each outline today takes its colour
  (light or dark) from the part's current colour and hides with its part, so a plain merge would re-upload
  geometry whenever the effort colours change. The spec does it with a per-part state in a uniform array, and
  fixes the picture tolerance before measuring; if the picture is not the same within it, the merged path
  becomes an off-by-default option. TOY-PERF then starts from the merged count. It also reuses what exists
  (from Argon, checked in the code): `PX2V.frameTime` with the `?perf=1` Measure entry for a real reading on
  your phone, and the FE display's existing `lite` level instead of a second mechanism.
- **Second pass:** the bar is now "smooth on any modern laptop or phone". The phone budget and the measured cost of
  the physics are in section 0; the physics is not the problem on any device, drawing is. What follows is the
  drawing side on the laptop, and TOY-PERF now also carries the phone levers: batching the static parts to cut draw
  calls (about 500 today, target 150), bending the limbs in the vertex shader, capping the pixel ratio at 2,
  refreshing read-outs at 10 Hz, and a "lite" switch (no overlays, simpler stress shading) that turns itself on
  when the measured frame time stays above 20 ms.
- **Assumed machine (laptop):** your MSI laptop, NVIDIA RTX 3060 Laptop GPU through ANGLE/D3D11 (the GPU PERF-5 measured
  on), the desktop page at about 1576 × 908, CPU partly busy.
- **Where we are:** PERF-5 measured a timeline step at 30.4 ms (33 fps) on that GPU: about 16 ms of script (parts
  5.0, hooks 4.2, overlays 3.6, read-out 2.2) and 11-13 ms of render over about 500 draw calls. The bare scene
  renders in 1.9 ms, so the GPU is not the limit. **60 fps is not free**; it is TOY-PERF's job.
- **Budget for 16.7 ms:** physics ≤ 0.5, live sample ≤ 0.5, parts ≤ 3, overlays ≤ 2, HUD and gauge ≤ 1 (numbers
  refreshed at 10 Hz, the 3D at 60), FE and effort uniforms ≤ 1, render ≤ 8.
- **Levers:** update only what moved (trigger play leaves limbs and strings alone); no DOM writes per frame; limb
  re-placement without the full normal recomputation; cached tube geometry.
- **How it is measured:** a scripted 10 s Play session on the real GPU (`--backend d3d11`, quiet PC), frame intervals
  recorded: median, 95th percentile, share of frames over 20 ms; stored in `docs/handoffs/perf_real/`. The house rule
  stays: tests assert counters (uploads, compiles, draw calls, DOM writes per frame), not milliseconds, because the
  test machine renders in software.
- If 60 fps cannot be reached with the look unchanged, TOY-PERF reports what was measured and the options. It does
  not lower the target on its own.

## 7. Scientific honesty in the toy

- **Labels.** Still only `simulated`, `measured`, `assumed`. A table value is `simulated` with its source sim; a
  reduced-model value is `simulated` with basis `reduced model`; the virtual hand, the stop, the unloaded lever are
  `assumed`.
- **Markers.** A small "≈" on the gauge, the strip or a part where an assumption or a reduction is in play right now.
  Click or tap: the plain explanation. No banners, no new always-visible text.
- **The accuracy card** (click the chip in the strip): for the state you are in, each model in use, its source and
  version, its tested bounds (grid, port, reduced-against-full), whether you are inside its valid range, the
  integrator step, and a live **energy ledger**: work you put in, energy stored, friction, kinetic, bolt; the
  residual is the integrator's honesty in one number.
- **What the assumed inputs can change.** Lever and trigger inertias come from CAD volume × density and the hand
  is an assumption about you. At rest every term that carries them is zero, so every held number (hand force,
  finger force, where the trigger stops coming back, the break) is the sims' statics, and only the speed of the
  motion rests on assumed inputs. This is tested (inertia ×0.5 and ×2) and the accuracy card says it in one line.
- **Agreement with the timeline.** A test parks Play at the state of timeline samples (latched, trigger angles,
  shot times at the same bolt and EA) and compares every shared number within T-state. During the draw it compares
  with the sims' hooks curve and lists the known 3.7 % difference from the timeline's nut-seat curve (decision D4).
- **Checks.** The build's checks stay per run, as today. The effort rows and their markers are evaluated live.
- **What changes in the written rules.** TWIN-PLAN §3.2 says "The viewer does geometry and drawing only" and
  "numbers are not" interpolated; NORTH_STAR says "Nothing is displayed that isn't simulated". Play computes in the
  browser and interpolates tables. I propose the amended rule: *in Play, the browser may evaluate tables baked from
  the sims and integrate models whose reference lives beside the sims, each tested against its source within a
  stated tolerance shown on click; the timeline mode keeps the old rule.* You answered this on 12-14 (D1): the
  intent is "it should run smoothly on any modern laptop or phone", not "no compute in the browser".

## 8. Phases

| Phase | Tasks | What you see at the end |
|---|---|---|
| 1 Lever (the trick, shown) | TOY-TAB, TOY-SHELL, TOY-LEVER-REF, TOY-LEVER | Play mode; drag the lever, the bow follows, gauge; let go and it snaps back in slow motion; re-grab it in flight. The step, the hand spring, the friction rule and the 60/30 Hz test of section 0 are all in this slice |
| 1b Speed | TOY-OUTLINE (no dependency, runs from the start), TOY-PERF | about 150-200 fewer draws per frame in both modes with the same picture; Play measured on your GPU against 60 fps, and a link to read the frame time on your phone |
| 2 Latch and trigger | TOY-LATCH-TAB, TOY-TRIG-REF, TOY-LATCH, TOY-TRIG | full cocking with the catch and hand-over; trigger pushed back by the string, the stick band, the break |
| 3 Shot | TOY-SHOT-REF, TOY-SHOT | the break fires the baked shot for the chosen bolt; ring-down to rest; bolt weights on the grid instant; dry fire |
| 4 Live displays | TOY-LOADS, TOY-FE | effort rows, markers and stress colours follow the state you hold |
| 5 Polish | TOY-ACC, TOY-2D, TOY-POLISH | accuracy card and energy ledger; 2D sections follow; touch, reset, hints, how-to |
| optional | TOY-SAFE, TOY-FE-ARM, TOY-DRYREST, TOY-STOP, TOY-SHOT-JS | the Safe / Fire switch; direction-true lever stress; a dry fire that comes to rest physically; the lever stop impact; the shot integrated in the browser (any bolt weight, no wait) |

Queue order (the runner has 2 or 3 workers): TOY-TAB, TOY-SHELL and TOY-LEVER-REF's turn comes as soon as TOY-TAB is
in; TOY-OUTLINE has no dependency and fills any free worker. Then TOY-LEVER: **the lever snap-back is playable
after four tasks** (TOY-TAB, TOY-SHELL, TOY-LEVER-REF, TOY-LEVER). Then TOY-PERF, with TOY-TRIG-REF and
TOY-LATCH-TAB (Python only, no shared files); TOY-LATCH; TOY-TRIG with TOY-SHOT-REF; TOY-SHOT; TOY-LOADS and
TOY-FE (they wait for TWIN-REVIEW-FIX and TWIN-FE-TIME); then phase 5. Browser-side tasks that edit the toy's state
machine (LEVER → LATCH → TRIG → SHOT) are chained on purpose so two workers never edit it at once. I looked for
a smaller first playable step in Plan B and did not find one: its first playable slice needs five tasks.

## 9. Risks

| Risk | What I'd do |
|---|---|
| 60 fps: today's step is 30 ms on your GPU | TOY-PERF right after slice 1, measured on the real GPU; a separate fast path for Play |
| The rigid-string lever model may be too crude (the lever's referred mass is large, so I expect it to be fine, but it is not measured) | TOY-LEVER-REF measures it against the elastic-string equations; over 5 % it must add the elastic string |
| Lever inertia is CAD volume × density, friction is assumed, nothing is measured | shown as assumed; snap-back time quoted with a band over μ |
| The shot drifting from the sim | gone with the second pass: the shot is the sim's own run, replayed. What remains: the sim's late ring-down is step-sensitive in itself (settle 75-142 ms across steps); the accuracy card says so |
| Baking a bolt grid loads the PC (about 5 minutes of one core per build) | background, one process, off the request path, under 1 GB; a bolt off the grid is one short wait |
| A phone cannot be tested here | the physics is measured (0.2 ms per frame on the PC, 5× assumed for a phone) and independent of frame rate; the drawing side gets a draw-call target and a CPU-throttled run as a stand-in, named as such; the physics time per frame is shown in the accuracy card on the device itself |
| Reversing the lever before the sear is in: the latch sim's kinematic rule may be history-dependent | TOY-LATCH-TAB establishes the rule from the sim; if it is not a function of travel, it tabulates the reversal family or marks the zone |
| Changing shared viewer files while TWIN-FE-TIME, TWIN-MESH, TWIN-REVIEW-FIX, E37-SWITCH are in flight | toy code in new files; hooks in `viewer.js` kept small; FE and effort tasks wait for those merges; no pinned numbers in toy tests |
| Browser tests are already 1.9 h of the suite | the core's tests run on a bare page in seconds; one in-page self-test per phase |
| A toy invites trust it hasn't earned | every reduced model has a tested bound on click; "not modelled" is shown rather than faked |
| DESIGN_LOCK §7 says the 3D showcase is "not in this run" | you asked for Play on 12-14 and DESIGN_LOCK §1 was amended for it the same day; the coordinator queues it (D6) |
| The draw count is at its ceiling (517 of 517 with stress colours on) | TOY-OUTLINE first; Play's own draws (gauge ring, hand marker) are added only in Play and counted there; no limit is raised |
| Merged outlines may not be pixel-identical (blended lines are no longer sorted part by part) | tolerance fixed in the spec before measuring; outside it the merged path is an off-by-default option |
| The twin's build has the trigger resting at 0° while TRIG-HOLD's bench set point is −0.33° (hold −5.26° against −4.50°) | Play shows the build's trigger, from the build, and follows it if the build changes; no toy-only preset. Whether the twin build should adopt −0.33° is a separate small task for the coordinator |
| The half-step variant is only checked in free flight | both steps implemented and tested; the baseline ships unless the variant passes every stability test |

## 10. What I checked and what I did not

Checked by me on the cached p2_sized build (`C:\PX2work\scratch\toy_plan\lever_proto.py`): the lever closure against
the sim (3e-14°); the hooks curve's work, 15.85 J; hand force 1.21-1.32× the frictionless value; table error at half
and quarter density; the snap-back estimate. Read by subagents and spot-checked by me: the shot model's structure
(2-DOF RK4, 0.5 µs), the latch model's affine finger force, the FE display's three modes, the viewer's wiring, the
timeline using `points` for the draw. Not checked: JS speed (no Node on the PC and I ran no browser; the estimate is
arithmetic), the trigger's stick band (one subagent's calculation), the trigger and lever inertias (hand sums from
the CAD export). Each of those is the first thing the corresponding task has to establish.

## 11. Decisions

All are in `DECISIONS.md` with the recommendation and what settles each. Short form:

| | Decision | Outcome |
|---|---|---|
| D1 | The browser computes in Play | answered by you 12-14: yes |
| D2 | Slow motion by itself (1/20 lever and trigger, 1/400 easing to 1/20 for the shot, shown and changeable) | coordinator: yes. Plan B's question on the shot default is the same one; both plans say 1/400, today's default |
| D3 | The optional study TOY-STOP (what the stow stop sees when the lever is let go at full draw) | held until TOY-LEVER-REF gives the real number; then the coordinator queues it or not. Any change to a real part would come to you |
| D4 | Which curve while cocking | Play uses the hooks curve (the physical one); the timeline is left as it is and the 3.7 % difference is listed in the accuracy card |
| D5 | Firing with the carriage still back | Play does not fire and a marker says no model exists; settled by "no invented motion" |
| D6 | Queueing | coordinator: queue the 17; nothing here touches the cutting path |
| D7 | TOY-FE-ARM | held; the lever-chain parts carry the ≈ marker meanwhile |
| D8 | The name "Play" | kept; it is one word in an off-by-default link, yours to rename at any time |
| D9 | Bolt weights | 10-grain grid baked ahead, others on first use, nothing interpolated |
| D10 | Which trigger pull model | one model as the line (the one R6's hold decision uses), the spread of the four as a band on click; settled by the honesty rule |
| B2 | Trigger rest −0.33° or 0° in Play | the build's value, whatever it is; settled by "one source for every number" |
| B3 | Merging the static outlines | coordinator: yes, as TOY-OUTLINE, on the condition that the picture is the same within the stated tolerance, else an off-by-default option |
