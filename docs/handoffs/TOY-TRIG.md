# TOY-TRIG: Play mode, the trigger pushed back by the string (grab it, pull a bit, let go)

## In plain words

In Play, with the bow cocked, you can now grab the trigger with the mouse or a finger and pull it. Grab near it, not
exactly on it: the grab area is bigger than the trigger, and it works in the Trigger close-up too. The orbit stops while
you hold it. Because the whole creep is only 3.5°, the drag is geared: about 150 px of pointer travel takes the trigger
from rest to the break, whatever the zoom. The pointer only says where your finger wants to be. The trigger answers
with the forces of the twin's latch sim, and the sear and the nut move with it.

- Pull it a little (1°, 2.5°) and let go: the string, pushing through the nut and the sear, and the trigger spring snap
  it back to rest. In real time that takes 1 to 3 thousandths of a second. Play shows it in slow motion: by default the
  return from 2° lasts about half a second. The new "trigger time" chip changes the speed.
- Let go between 2.98° and 3.55°: it stays exactly where you left it, because friction holds it. A small "stays
  2.98–3.55°" marker on the gauge explains this when clicked. The friction values are assumed.
- Pull past 3.55°: it breaks. The event log gets a `break` record with the whole state. The nut and sear then play
  TRIG-STOPS' release model at 1/400 speed. This is a separate model, and a "≈" marker in the strip says so. The strip
  says "shot: not in this build yet": the string stays on the nut. From the break on, the lever and the latch do not
  respond. The trigger itself still moves against its spring, so let it go and it comes back. "Cocked" or Reset starts
  again.
- With nothing latched (Reset, lever stowed, string on the brace), the trigger moves against its spring alone (3.95 N
  at the finger). The gauge says "nothing latched: spring alone".

The gauge next to the trigger shows these values, each with its provenance:
- the finger force now;
- what the latch sim says it takes at this angle, pulling and letting back;
- the 15 N floor and the 45 N cap as marks on the bar;
- the trigger angle, on a small scale with the friction-held band and the break.

The build's pull (11.9 N at rest) sits below the 15 N mark. That is what the sims give. The existing finger arrow on the
blade now grows and shrinks with the live force.

Without `?play=1` nothing changed: the default page loads none of the new files.

## What was built

| File | What |
|---|---|
| `px2_twin/web/3d/toy/trigger.js` (new) | Line-by-line port of `px2_twin/toy/trigger_model.py`: `triggerTables` (= `tables_from_pack`), `trigLook`, `trigStep` (THE_SCHEME, the pack's `scheme` = `halfstep`), `simulateTrigger` (= `simulate_trigger`); the core sub-model `triggerModel` (finger grab, target, ramp, release; `load` = string on the nut or not); read-outs `trigLoads` (finger force, N_st, N_ns at an angle, both friction senses), `trigPose`, and the release replay reader. No DOM, no allocation in a step. |
| `px2_twin/toy/toy_trigger_loads.py` (new) | Pack part `trigger_loads`: N_ns per newton of string force, both friction senses, on exactly the trigger part's segment nodes. Same sim object and pose walk (TOY-TRIG-REF's `latched_sim` and `Solver`). T-grid measured at the 228 segment midpoints up to the break against the sim's own `_finger_torque` info `N_ns`: worst 3.2e-8 N/N against a bound of 1.4e-3 N/N. Baked in 46 s. The trigger part is unchanged. |
| `px2_twin/web/3d/toy/trigger_gauge.js`, `trigger_live.js` (new) | The finger-force gauge. The trigger in the live sample: poses from the pose table (creep) or the release replay (after the break); the value-only force `trigger_finger` (the viewer's existing finger arrow); scalars `trigger_finger_N`, `trigger_deg`, `trigger_finger_qs_N`. Untouched at rest, the sample is exactly what TOY-LATCH wrote. |
| `toy/mode.js` | Loads `part=trigger` and `part=trigger_loads`. Second `ToyCore` at 10 µs with its own `FrameLoop` (5000 substeps per frame at most, free-flight factor 1/253 = the pack's 2° return time / 0.5 s). Load sync from the latch (holder `nut` with the sear in = the pack's tables at the build's latched force; else spring alone). A live trigger pulled with nothing latched feeds the latch's catch rule. Break: record, lever and latch frozen, replay clock. Chips `trigger`, `trigger time`, `break · shot: not in this build yet` with its "≈" note. Test API (`tcore`, `tstep`, `trig`, `trigLoads`, `fired`, `tgauge`, `trigRect`, `trigReplayCheck`, `frame(dt, lever, trigger)`). |
| `toy/input.js` | `wireTriggerGrab` (new function; `wireGrab` unchanged): enlarged hit area (picked node, or within 24 px of the trigger's screen rectangle), precision drag along the projected pull direction (frame B −X at the trigger), orbit suspended. |
| `toy/core.js` | `FrameLoop`: a release still queued counts as let go (Decision 4). |
| `px2_twin/api/server.py` | Registers `part=trigger_loads` (one import line). |
| `px2_twin/web/3d/test_toy_trigger.py` (new) | The acceptance tests. Report in `audit_out/toy_trigger_report.json`. |

## Agreement table (p2_sized, latched 363.4 N; every reference computed in the test; all values simulated)

**T-port: the page's step against `trigger_model` (bound 1e-9 relative, every state after every step)**

| script | steps | worst relative difference (angle, speed) | events | end |
|---|---|---|---|---|
| pull to 1° and let go (`simulate_trigger`) | 6 000 | 0.0 | rest | 0° |
| pull to 2.5° and let go | 7 000 | 0.0 | rest | 0° |
| let go inside the band (3.25°) | 8 000 | 0.0 | none | stays at 3.2521° |
| slow pull through the break (4°/s) | 100 000 | 0.0 | break | broken, spring alone |
| the same four through the page's frame loop, 60 Hz | 3 379 – 129 999 | 0.0 (replayed by `trigger_model.step` on the page's own targets) | same as the reference | rest / stays at 3.2451° / break |
| the same four, 30 Hz | 3 386 – 133 333 | 0.0 | same | rest / stays at 3.2472° / break |

The frame loop's finger path differs from `simulate_trigger`'s continuous ramp (one ramp per frame), so the angle where
the trigger is left differs by 0.007° (60 Hz) and 0.005° (30 Hz). That is inside T-grid's 0.02°. From there it does
not move at all. The break is the first substep past the build's break angle in every run (within 0.02°). The event log
of each run replays bit for bit (`trigReplayCheck`).

**Slow motion (frame loop, default factor 1/253, simulated)**: let go at 1°, back at rest 0.28 s later on the wall at
60 Hz (0.30 s at 30 Hz); from 2.5°, 0.72 s (0.73 s). The toy-time return is the reduced model's (1.1 ms from 1°,
TOY-TRIG-REF).

**Acceptance 1: 20 angles (0.10° to 3.40°), slow pull by the hand at 0.25°/s, against latch_contact at the page's own
angle (`_finger_torque`, `_pull_pose`, statics_flat, pull sense)**

| quantity | worst difference | T-grid bound |
|---|---|---|
| finger force, live (the hand now) | 9.8e-6 N | 0.1 N |
| finger force, the gauge's sim value (table) | 4.9e-6 N | 0.1 N |
| N_ns (nut–sear) | 8.9e-6 N | 0.56 N (0.1 % of the peak) |
| N_st (sear–trigger) | 4.2e-6 N | 0.20 N |
| nut / sear / trigger pose | 1.5e-6 / 2.2e-6 / 0° | 0.02° each |

The finger arrow equals the live force at every angle, and the gauge shows it with the 15 N, 45 N and provenance text.

**Band**: the page's band (the zero crossing of the returning finger force, up to the break) is 2.98001–3.55103°. The
bake's statics on the exact node geometry give 2.98001–3.55081° (T-grid 0.02°). The page's upper end is the sim's
break on its 2^-12 lattice, as the model's break event uses.

**Nothing latched**: held at 4.98°, the finger force equals the spring alone, 3.947 N (simulated, the sim's constant
150 N·mm at 38 mm). Let go, it returns to 0°.

**Break** (from `reset('cocked')`, pulled at 4.2°/40 frames): a `break` record with phi, speed, finger force, string
force, N_ns, N_st, nut, sear and trigger angles, holder, latch, cocked, lever, string force, the energy ledger and
`blocked` (null when stowed; `carriage in the string path, no model` when the lever is not stowed, tested). Nut and
sear against the pack's release replay interpolated at the page's replay time: worst 7.1e-15° (bound 1e-9°). The break
fired at 3.55106° (the build's 3.551025°, first substep past it). Lever grab refused,
lever target and latch trigger input ignored, latch and string force unchanged, holder `nut`. `reset('cocked')`
restores the sample, the latch and the lever field by field.

**Grab** (mouse and touch, default view and the Trigger close-up): pressed 12 px outside the drawn trigger (inside the
enlarged area) and dragged 85 px along the projected pull direction: orbit off while held and back on after, finger
target about 2.0°, trigger at 1.79-1.99° (the finger then is the string's statics). Release logged last.

**Tests run** (12-17, this branch, PC at 82-97 % CPU from other agents): `tests/test_line_endings.py` 4 passed;
`px2_twin/web/3d/test_toy_trigger.py` 3 passed (browser test 1033 s); `px2_twin/web/3d/test_toy_latch.py` passed
(unchanged agreement: T-port 4.0e-16, every latch pose 0, T-state cocked identical); `px2_twin/web/3d/test_perf.py` exit 0
(every test passed, no counter or limit changed; the default page loads no toy file).

## Assumed in this task

- The friction-held band uses the pack's friction (mu_ns 0.15, mu_st 0.005, design values, assumed). The marker says so.
- The finger: 500 N m/rad spring, 0..45 N, pushes only (TOY-TRIG-REF, assumed). Precision drag 150 px from rest to the
  break; hit area +24 px.
- After the break the nut and sear follow TRIG-STOPS' release model (frictionless, 154 gr bolt, assumed there), replayed
  at 1/400. It is not coupled to the trigger, which runs on its spring alone (the sear roller's post-shot hold at about
  15° is TOY-SHOT-REF's).
- With nothing latched the sear and nut keep the latch's pose while the trigger moves (no model of the sear on a free
  trigger in the packs).

## Decisions

1. **The trigger runs on its own core and frame loop.** The second `ToyCore` and `FrameLoop` use the trigger's 10 µs
   step, beside the lever's 50 µs one. Alternative: one core with the trigger sub-stepped five times per lever step.
   That would tie the two clocks and their slow-motion factors together; the spec wants the trigger's factor as its own
   setting. The two loops are timed as one `toy.physics` stage. A trigger at rest costs nothing (it sleeps).
2. **N_ns comes from a new pack part, `trigger_loads`.** Acceptance 1 asks for N_ns, which the trigger part does not
   carry. Alternative: re-bake the trigger part with an extra column. That would mean a version change and an 800 s
   re-bake, against TOY-TRIG-REF's audited pack. The new part is 46 s, on the same nodes, T-grid measured against the
   sim's own `_finger_torque`.
3. **String force = the trigger pack's `string_force_N` (363.4 N, latch_contact's latched input) when the holder is
   `nut` with the sear in; spring alone otherwise.** The latch pack's nut force is 363.379 N (0.006 % away). The
   trigger tables and the break exist only at the pack's forces, so Play uses the force the tables were made for, read
   from the pack, never hard-coded.
4. **`FrameLoop`: a queued release is a hand that has let go.** In the frame where the hand let go, the release was
   still queued, so the loop counted the part as held and eased the clock back toward real time. For the lever (1/20)
   this nudged the slow motion up for one frame. For the trigger (1/253) it erased most of it (the return from 2.5°
   lasted 0.05 s on the wall instead of 0.72 s). One condition in `core.js`. Nothing about the physics changes (toy
   time and states are the same).
5. **The free-flight factor default is 1/253.** It is the pack's 2° return time (1.979 ms, reduced model) / 0.5 s, so
   the return from 2° lasts half a second. The chip cycles 1/253, 1/100, 1/20, 1.
6. **Release replay at 1/400** (TOY_PLAN D2's factor for the shot). It is clamped at its end (1.768 ms, nut on its stop).
   It is shown with the nut and sear opening from their angles at the break (the replay's columns are openings from
   the latched pose).
7. **After the break the lever core is not stepped** (rather than only refusing input), so a lever that was moving or
   held at the break cannot change the latch. A held lever gets its release queued, and both stay frozen until
   Reset/Cocked.
8. **The gauge shows only while the trigger is held, off rest or after a break**, so the default Play view keeps its
   look. It is the lever gauge's panel. The 15 N floor and 45 N cap come from the design lock's trigger pull window
   (section 3, Gabriel 12-03), labelled "requirement".
9. **The test page waits up to 600 s for Play** (TOY-LATCH's tests use 300 s). The first run timed out at 300 s with
   the PC at 97 % CPU; Play entered without error in a separate probe. This is a wait, not a check.

## test_perf at merge (attempt 2, 12-17)

The merge test failed on `test_perf_harness_desktop_and_phone`: desktop `ratio_fe_on_vs_off_max` 1.1937 > 1.15.
This branch does not cause it. All values below were measured with SwiftShader on this PC.

| Tree | b (FE off) median ms | c (FE on) median ms | ratio (gate 1.15) |
|---|---|---|---|
| main 8351da63 alone (detached checkout, 12-17 22:38) | 228.9 | 271.3 | **1.1852** (fails) |
| this branch merged with main 0bb92366 (12-17 22:30) | 226.2 | 274.0 | 1.2113 (fails) |

- The timed scenario runs the default view, and the code it runs is byte-identical to main's. The toy files load only
  through `viewer.js`'s dynamic `import("./toy/mode.js")` when Play starts. The only other change outside `toy/` is one
  import line inside the `toy_pack` endpoint.
- The orchestrator logs show the same gate failing on 15 merge test runs since 06:41 on 12-17 (1.150 to 1.233), across
  several tasks.
- Nothing was changed for it. The gate and its threshold are left as they are (rule 6). The fix belongs to main.
- A second problem appeared after the merge with main: build `p2_pick` takes 615 s to build cold with the PC busy. That
  is over the 600 s `WARM_TIMEOUT_S` in `checks/headless_dump.py`, so the first two perf runs errored with "p2_pick did
  not warm" until the cache held it.

## test_perf at merge (attempt 3, 12-17 23:05)

Sent back again for the same gate (1.1937). Checked, nothing changed in code:
- `run2_state/logs` has 15 targeted merge runs with this gate failing on 12-17 from 06:41 to 21:53, for several tasks.
  The values run from 1.1503 to 1.2329.
- The FE-on cost on main has an owner. TWIN-SPEED (state `doing`, attempt 2) has point 3 of its spec: "FE colours: find
  the cause of the extra triangles and of the per-step upload, and cut it". It measured FE lite at 389k triangles and
  21 ms against 264k and 9-11 ms for the materials view. PERF-FLAKE is `done`.
- Fixing that here would edit the same FE colour code TWIN-SPEED is changing now in another worktree, outside this task.
  This branch changes nothing that the timed default view runs. It should merge once TWIN-SPEED has landed, with no
  rework.

## Not done here
- The shot (TOY-SHOT): the string is not released.
- The trigger held by the sear roller after a shot, and the safety (TOY-SAFE).
