# FUNCTION: does the twin show a complete, working crossbow? (12-22)

## 1. Verdict
The main chain works and mostly comes from simulations: lever, carriage, string, limbs, cams, nut, sear, trigger, bolt flight and ring-down all move, in the right order. Around it, the small parts that make a real crossbow work are wrong or frozen: on today's CAD the carriage's plastic sliders are drawn up to 55° crooked in their slots, the carriage passes 5 mm through the bolt-hold arm, and the springs never move. Three things a user does (safety, loading a bolt, de-cocking) cannot be done, and the timeline shows no string or hand force at the hardest moment, the rear stop.

**How checked.** Read: main at 3ae98522, mesh set and part map `px2_2026-12-21` (what `p2_sized` opens). Pose and force samples come from a cached `p2_sized` timeline of 12-21 04:05 (250 gr, `wt2/w3/.../p2_sized_c4f674d6...json`), backed by the current code. "My calc" = my geometry on the 12-21 mesh with the twin's own poses, not a simulation. No page was opened, so nothing here was seen on screen.

## 2. The cycle, step by step
Source: **sim** = simulator; **rule** = kinematic or display rule; **fixed** = does not move. T = timeline, P = Play.

| Step | What must move, and what the twin does | Forces shown | Motion and order | Missing or faked |
|---|---|---|---|---|
| Rest | All still. Lever and carriage stowed (sim); nut open, sear holds the trigger back at 15.5° (sim) | T: brace string and cable. P: none | T blends the fired state into rest (marked) | - |
| Safety on / off | Safety bolt slides 3 mm, detent wire flexes: **fixed**, always in Fire | none | none | No Safe state in T or P |
| Grab and pull lever | Lever, midarm, carriage (sim / rule); swivel handle swings away (rule) | T: hand force only once the string is on the hooks. P: live hand force | Good; P is live | P has no other arrows |
| Carriage rises to the string | Carriage tilts up (sim). 10 sliders should turn along the slots: **wrong**, rigid with the carriage | Slot loads 0 (not modelled) | Smooth | Sliders crooked |
| Draw | Carriage, string, cams, limbs, cables on the cams (sim). Bolt-hold arm should be lifted: **fixed** | T: string, cables, slots, midarm, hand, axle, tip. P: hand only | Smooth | Carriage goes through the arm |
| Latch click | Nut closed by the carriage, sear drops, trigger resets (sim) | T: **none for the last 1.7 mm**. No closer-on-nut force | Right order | T holds the cams still there; sear spring **fixed** |
| Carriage return, stow | Carriage (T: rule, P: live), string passes to the nut (sim) | T: string on nut, nut-sear, sear-trigger. No hand force | Smooth | Return-stroke drag not modelled (marked) |
| Load a bolt | Bolt slides in under the arm; arm lifts about 0.4 mm (my estimate) | none | **Bolt appears** nocked (T), or by button (P) | No loading motion |
| Trigger pull, creep, break | Trigger, sear, nut (sim). Plunger should stay on its stop bolt and the spring shorten: **wrong**, both ride rigidly with the trigger | Finger force in T and P (live); contacts in T | Good; break at 3.55° | Trigger spring keeps its length |
| Release | Nut and sear open: T latch sim, P release model | T: latched values held | **T out of order**: nut opens 33° while the string hangs still, then the shot starts. P runs both on one clock | T nut stays at 33° through the shot; P opens it about 18.5° further |
| Shot | String, cams, limbs, cables, bolt (sim) | T: string, cable, axle, tip arrows. P: numbers only | Smooth, dense samples | No string-on-bolt force (not exported per sample) |
| Bolt leaves the guide | Bolt flies on (sim) | none | Smooth | Arm foot does not drop off the tail (sub-mm) |
| Ring-down | Bow wobbles until settled (sim), T and P | T yes | Good | Cable drawn up to 1.2 mm inside the cam: drawing only (STRING-PATH-REAL) |
| Sear / trigger reset | Trigger stays back until the next cocking (sim) | none | T: blend. P: correct, live | Springs that do this are fixed |
| Dry fire | Runs past brace to rest at 189 ms (sim) | as the shot | Good | String 1.3 mm into the guide, reported (BOLTGUIDE-WALLS queued) |
| De-cock | Carriage takes the string back, trigger pulled, lever eased forward | - | - | **Not possible** in T or P |

## 3. Gaps, ranked by how much they would bother someone judging the crossbow
Size: S = one file or a tool run; M = a new rule plus tests; L = new model work (my estimates). None must be settled before cutting.

**1. The carriage's sliders are drawn crooked in their slots: a fixed bug that came back with the 12-20 mesh. Size S. Sure.**
- Gabriel reported this on 12-09 and TWIN-COCK fixed it. The fix is a separate step, `tools/twin_cushions.py`, which the last two CAD resyncs did not run: the maps up to 12-17 have the parts `cushion_rear`, `cushion_front`, `cushion_closer`; the 12-20 and 12-21 maps have none and list all 10 sliders under `carriage`.
- Effect, from the CAD angles in the map: rear sliders 55° off the slot, front 49°, closer 38°, through the whole draw. The rear slider is 8 mm wide and is drawn 9.1 mm tall (my calc).
- The server still computes the right angles, but the page has no part to put them on. So PLAY-CUSHIONS, merged 12-21, has no visible effect either. The agreement test compares the computed poses, not the drawn parts, so it stays green.
- Tried to disprove: no other code in the 3D page places them. The 2D section views do use the right angles.
- Fix: run the tool on the 12-21 map, add it to the resync steps (CAD-RESYNC-LAST), and add a test that fails when a served map has no slider parts.

**2. The carriage passes through the bolt-hold arm. Size M. Sure.**
- In CAD the carriage lifts this arm 5.25 mm on its way (`docs/established/BOLT-G.md`). In the twin the arm, its set screw and its spring are in the map's `static` list.
- The carriage's top spacer overlaps the arm's foot by up to 5.07 mm, for rear-pin x from about -160 to -177, once going back and once coming forward (my calc). It is in plain view on top.
- No task, spec or decision covers it. Fix: a lift angle from the carriage position, like the swivel handle's rule, marked "display rule"; the spring leg follows. The push (3.1 N) is already computed.

**3. At the rear stop the timeline shows no string, cable, limb or hand force. Size M. Sure.**
- Samples 112-126, the last 1.7 mm in and the first 1.6 mm out: no bow forces, and cams and limbs held. The slot, midarm and hand forces stop earlier, at lever 134°; the hand force never comes back during the return.
- Cause: the timeline's bow table ends at full draw. Play's cocking table already covers the stroke to the stop (399 N on the hooks there, simulated, `docs/handoffs/TOY-TAB.md`).
- Fix: feed the timeline's last stretch from that table. TOY_DECISIONS D4 already names the switch to the hooks curve as a possible separate task.

**4. No de-cocking. Size L. Sure.**
- It is a normal use, and the approved rule is "de-cock only with the cocking aid" (`3_trigger.md`, 12-18).
- In Play the trigger works on its spring alone once the hooks share the string, so it cannot open the sear. With the string on the nut and the lever out, Play says "no model" (`mode.js` syncTrigger, checkBreak).
- Needs one new state: sear pulled while the hooks hold the string, nut opening slowly as the carriage goes forward. The latch sim's reopening curve and the lever's return tables are a start. The slow release is the case that can hang on dry steel, so it needs an honest marker.

**5. No safety. Size S to M. Sure.**
- The bolt is always in Fire. TOY-SAFE is written and was held until TOY-TRIG and SAFE-GLUE were done; both now have finished handoffs, so it can be queued.
- The spec leaves the bolt's motion optional. The CAD has it as its own part with a 3.0 mm push, so also slide it, in Play and as a short timeline step.

**6. The springs and the trigger plunger do not work. Size M. Sure for the plunger, fairly sure for the sear spring.**
- Plunger: it should rest on the fixed stop bolt while the trigger turns. It rides with the trigger instead and sinks into the bolt by 0.4 mm at the break and 1.9 mm in the fired and uncocked state (my calc). The spring behind it never shortens.
- Sear spring: its leg stays where it is while the sear turns 31°; the sear overlaps the leg by up to 1.9 mm, against 0.4 mm when latched (my calc).
- Fix: plunger sliding in its channel to stay on the bolt, trigger spring scaled to match, sear spring leg turned with the sear. All are display rules on angles the sims already give.

**7. Timeline release: the nut opens and the string waits in mid-air. Size M. Sure.**
- This is TWIN-SMOOTH's choice, made to avoid a 14.6 mm jump back. The nut then also stops at 33° in the timeline but goes about 18.5° further in Play (TOY-ACC, E7).
- Fix: use Play's way in the timeline too: release model and shot on the same clock.

**8. Play draws almost no forces, and the bolt pops into place. Size M. Sure.**
- Play draws only the hand and finger arrows. String on hooks and nut, nut-sear, sear-trigger, cables and axles are numbers or colours; contact points are not in its tables (`live_sample.js` setLatch).
- Loading: a half-second slide of the bolt along the guide, under the arm, would make "Load bolt" read as a real action. Best done after gap 2.

Suggested order: 1, 2, 6, 5, 3, 7, 8, 4. Gaps 1, 2 and 6 correct things drawn wrong, which the look lock allows; the safety and loading controls belong inside Play.

## 4. Looked at and found sound
- Order of events: string on hooks, nut closes, sear drops, string passes to the nut, carriage clears, bolt, trigger, shot.
- Lever, midarm, carriage, nut, both cams, limb tips and all four limbs move from sim or linkage poses. Sear and trigger follow their simulated angles although the map marks them static.
- Sear roller, needles, axle and washers turn with the sear. Limb-tip bearings and axles ride with the tips.
- The stop pins, stop sleeve, stop block, pivot pins and eccentric bushes are correctly fixed. Five of them sit under "unassigned" in the map; harmless.
- Cables and string are drawn round the cams and knobs.
- Ring-down and dry fire run until settled, in both modes. Play refuses to shoot with the carriage in the way and says why.

**Dropped, already decided:** a pawl against lever snap-back (Gabriel "No", 12-16) and the unmodelled hard stop that goes with it; a bolt-blocked latch (12-14); the string drawn slightly inside the knob (drawing only, 12-22). The arm plates cutting the swivel handle's boss by 58 mm³ in the last degree is known and shown (TWIN-UI4-C).

## 5. Could not judge
- How any of this looks on screen, and Play's feel: no browser allowed.
- Whether the sear roller and trigger, or the nut and its stop sleeve, overlap in the fired position: my check did not finish on the loaded PC.
- How much the stop block, nut sleeve and limb pads should squash: not shown, probably too small to see.
