<!-- Coordinator explainer for Gabriel, 12-17, kept for the record of his 12-17 answers: knob (c) not used, and
"Both 190g bolt and study of oval (or slot shaped) boss" (DESIGN_LOCK). The 154 vs 180 gr chart beside it is
bolt_154_vs_180.png (simulated, twin shot_dynamics, 12-17). -->
# Cam root fatigue, and Tensioner knob position (c), in plain words

Picture: `scratch/explain/cam_h1_and_knob_slot.png` (not kept in the repo) (top: where H1 is on the cam; bottom: the knob slot, (a) (b) (c)).

All numbers are simulated: 154 gr shot, E37 limbs, as-built tip, 7075-T6. Fatigue is judged at 25 000 cycles (5 000 shots x 5 safety on life). Allowed peak stress is 359 MPa.

---

## 1. Cam "H1 root" fatigue: 0.90

**What H1 is.** The round boss on the LeftCam, R8, with the Ø6.97 through-hole. The cable's end loop hooks over it, and the string's last wrap runs past it. The "root" is the **R0.5 fillet at the foot of that boss**, on the side facing the axle (about 8.3 mm from the hole centre). That R0.5 is from your 12-13 cam edit (trial 13). It was R0.2 before.

**What loads it.** The cable's pull at the shot. Each time the bolt leaves, the cable peaks at about **1 590 N** and bends the boss at its foot. Holding at full draw is easy on it (margin 3.8).

**What 0.90 means.**
- At a 154 gr shot the fillet sees **400 MPa** against **359 MPa** allowed: 359 / 400 = 0.90. So it is 10 % over the fatigue line.
- Against yield it **passes**: 400 vs 503 MPa, margin 1.26. One shot does nothing. Only repeated 154 gr shots wear it.
- At 250 gr it passes fatigue (1.24). Heavier bolts load the cam less.
- My rough reading of the same S-N curve: with **every** shot at 154 gr, the root lasts about **1 500 shots**, with the x5 safety still on. You said 500 shots is a big success. (Estimate, not a task result.)

**Still true today?** Yes.
- E37-SWITCH (E37 instead of E40, heavier as-built tip) made it slightly worse. It was 0.96 under the old rule (10⁵ cycles, old tip) and is 0.90 now.
- STR-REPOSE re-checked it at today's Tensioner setting: still 0.90.
- LIMB-PATH's re-posed limbs add +1.5 % cable force at full draw. The shot was not re-run. If that 1.5 % carries into the shot, it is about 0.89.
- Tightening the Tensioner 0.9 mm would make it 0.85. That is why you kept today's take-up on 12-16.
- The old "CAM-ROOT-E40" note (12-04) was about the R0.2 cam and is out of date. No task is queued for this.

**Options. Each one needs about 10 % less stress at that fillet.**

| Option | What it needs | Comment |
|---|---|---|
| A. Accept it (hobby, about 500 shots expected) | your word, one line in the design lock; check the boss foot now and then | cheapest; about 1 500 all-154 gr shots (estimate) |
| B. Lightest bolt about 180 gr instead of 154 gr | your word; one twin run to confirm (the 180 is my estimate) | changes your 154 / 250 / 400 gr bolt set |
| C. Fillet R0.5 -> R0.75 (your biggest corner cutter) | CAD edit, then one FE on Winder to see the gain | catch: the fillet would go 0.15 mm into the cable loop's seat (seat top at z -0.6). The seat would have to move down. R0.2 -> R0.5 gave -32 %, so -10 % is plausible but not shown |
| D. Bigger boss (R8 -> R9) | CAD + FE | tried in FE-CAM: the stress just moves to the step next to it. Not promising |
| E. Titanium cam | material change | passes, but the cam goes 17.5 -> 27 g (+58 %), which changes the shot. Not worth it |

**Your decision:** A, B or C. My suggestion is A (maybe with B), because 1 500 > 500.
Question in your template: *"Are you okay for accepting the cam H1 root at 0.90 at 154 gr (about 1 500 shots, all-154 gr, estimate), for keeping the cam as you edited it?"*

---

## 2. Tensioner knob position (c): 0.81

**What a/b/c are.** These are places for the CableKnob along the slot in each Tensioner wing (TENS-OPT, 12-03):
- **(a)** the old anchor on the old part. No longer used.
- **(b)** the front of the slot. **The build setting.** The knob is there in your CAD today, with the 165.6 mm cable.
- **(c)** the slot's corner, 7.2 mm further back and out. It was meant for softer limbs: a little more energy, using a **5.1 mm longer cable** (170.7 mm). After C, the slot's last leg is take-up for that long cable.

**What fails at (c).** Fatigue of the Tensioner wing (7075), at a 154 gr shot:
- wing at the slot end: **442 MPa** vs 359 allowed -> **0.81**;
- the wing's root into the centre block: 409 MPa -> **0.88**.

At **(b)** the wing sees 320 MPa -> **1.12, passes**. The knob further back means the cable pulls on a longer lever, so more stress.

**Does "I can pull the knobs back to make it tighter" fix it?** You are right that the slot lets you tighten. But it doesn't touch the 0.81:
- With the build cable, about **0.9 mm** more take-up already reaches the **0.77 % limb limit** (0.749 % today). Getting to (c) would need about **5 mm**. So you can never reach (c) by tightening. (c) only happens if you fit the longer (c) cable.
- Tightening at (b) is fine for the Tensioner (1.12 -> 1.06). It costs the cam, though (0.90 -> 0.85), and has no margin left on the limbs. That is why you kept today's setting on 12-16.
- What (c) would buy is small: +0.36 J stored (+2 %), and only about +0.04 J at a 154 gr bolt.

**Your decision (small):** confirm that (c) is not a build setting, i.e. the knob stays at (b) and the long (c) cable is never fitted. That closes the 0.81 with no CAD change, and the slot stays as drawn. If you ever want (c), the Tensioner wing and root need rework first.
Question in your template: *"Are you okay for locking the CableKnob at (b) and never using (c), for closing the Tensioner fatigue item without a redesign?"*

Sources: docs/handoffs/E37-SWITCH.md (F1 F3 F4 F5 H6), STR-REPOSE.md (take-up table), FE-1212.md (trial 13, H1 root R0.5), FE-CAM.md (H1 location, fillet and boss trials, titanium), TENS-OPT.md sections 8-9 (slot, cables), BOW-CAD.md section 0 (359 MPa at 25 000 cycles), LIMB-PATH handoff (branch run2/LIMB-PATH) (+1.5 %), DESIGN_LOCK 12-16 Tensioner line.
