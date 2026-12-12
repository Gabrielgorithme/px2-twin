# DRY-LOADS: what a dry fire really does to today's bow, what the cutter allows on the cam, where a stop could go

Part 1 of the dry-fire study. DRY-FIX is part 2 (the stress solves and the recommendation). No CAD edit, no resize, no
heavy FE. This part is cheap on purpose: it can run while FE-1212 uses the memory.

**Gabriel, 12-12:** "Yes, queue a study on how we could survivre a dry fire. I think on the cam the biggest obstacle to
making the post wider is the rounded t shape end mill that cuts the slots has a 3mm shank, and it should be able to
circle the post."

This asks for options, so it lifts DESIGN_LOCK section 2's "propose no resize options" for DRY-LOADS and DRY-FIX only.
Nothing is changed on the bow: he chooses later.

## A. The loads, on today's build (do this first)

The project carries two dry-fire loads, and they differ by about two:
- DRY-PAST (`docs/handoffs/DRY-PAST.md`, `p2_pick`, EA 300 kN, knob b): the peak comes about 0.2 ms **after** the string
  crosses brace, when the string stops the limbs: Tp 1757 N, Ts 3443 N. At the crossing itself: 889 / 1825 N.
- TWIN-FIX4 (`p2_sized`, EA 222.5 kN): "dry-fire cable peak Ts 1457 N". CAD-SYNC2 judged the Tensioner on that number,
  and TENS-ROOT2's "no yield up to EA 361 kN" (378 kN in the CAD-SYNC2 notes) rests on the same kind of load.

1. Say in one table which number is which: what instant, which build, which code path, and which one the twin shows
   (timeline, checks and effort rows).
2. Re-run DRY-PAST's method on today's `p2_sized` (after TWIN-FIX4), at EA 158.9 / 222.5 / 270.2 kN, plus 300 for
   comparison, at E 35 and 40, knob (b) and the (c) end of the slot. Give Tp, Ts, axle and tip-on-limb at the crossing
   and at the true peak. The coordinator's hand interpolation for 222.5 kN is Ts about 2900-3050 N and Tp about
   1500-1570 N: replace it.
3. **Check the normal shot the same way.** FE-1212 judges the cam on Ts 1404 N for the 154 gr shot. Is that the peak
   over the whole motion past brace, or only up to the crossing? Do the same for 250 gr. **If the true shot peak is more
   than 5 % above 1404 N, send the coordinator a message at once** (session "PX2 RUN 3 COORDINATOR"): the cam corner is
   being designed on it.
4. List every verdict in `docs/established/` and the twin's checks that used a crossing load where the true peak applies:
   part, old margin, new load, margin scaled linearly (labelled scaled). Change nothing in the twin. If a shown number
   or label is wrong, list the exact fix in the handoff.

## B. The cutter's envelope round the cam's posts

Gabriel cuts the rounded grooves with a T-shaped end mill with rounded edges and a **3 mm shank**. The shank must be
able to go round the post. So the gap between the post and whatever stands next to it, at the heights where the shank
passes, limits how wide the post can get.

Geometry: `LeftCam_2026-12-12_b.step` (in `C:\Users\gabri\OneDrive\PX2\STEP`, read only) and FE-1212's latest trial shape
(`git show run2/FE-1212:docs/handoffs/FE-1212.md`, session 7; its STEP is in `docs/fe/inputs` on that branch). The
trial raises the floor and fills a corner, so check that the cutter still gets in.

1. For **both** posts (the main string post, R4.0, and the H1 cable post): the groove's profile and reach, the cutter head it
   needs (diameter and height, from the CAD; the real head is not known, so state the range that works), and which arc
   of the post the cutter has to travel. Include how it gets in and out.
2. The free gap round each post at the shank's heights, as a function of angle, and the tightest place.
3. The largest post radius that leaves the shank 3.0 mm plus 0.2 mm clearance per side (0.2 `assumed`; also give 0.1 and
   0.3), with the groove depth, root fillet and string diameter kept. Compare with DRY-PAST's wish of R5.2.
4. What would allow more, each with its size and what it costs: moving the neighbouring wall or lug; a post that is
   oval or teardrop-shaped along the load, where the gap is free; a shallower groove arc; cutting in another order;
   a 2 mm shank (bending of the tool: estimate it).
5. A wider post changes the string loop, the effective string length and the draw curve. Estimate the change in string
   length and say what would have to be re-solved.

## C. Room for a stop, and not firing at all

1. The energy left in the limbs and cams at the crossing, and how far the bow travels past brace: in a dry fire and in
   normal shots with the three bolts. A stop must stay clear in every normal shot, or touch only gently.
2. Where a stop could act and on what (limb tip clamps, limbs near the tip, cams, string), using the 12-12 mesh set: the gap
   over the motion, what it would bolt to, and the part it would load instead.
3. For the two best places: the force against travel to absorb the energy, a real pad material with its data source,
   and how much it lowers Tp and Ts. Use the shot model with a spring-damper at the stop. Show the result's
   sensitivity to the pad's stiffness and to the gap.
4. A latch that cannot release without a bolt: is there a place for it at the trigger or bolt hold, and which existing
   part would it act on? One page at most. The nut is frozen. Rules around anything that holds or releases the string
   are only ever tightened, so a fault must leave it blocked, never free.

## Limits
- No SolidWorks, no CalculiX solve, at most 3 GB. Mesh and STEP reading only.
- Label every number simulated, scaled, assumed or measured. String stiffness is assumed until Gabriel's pull test.
- Change no test, limit, twin number or default.

## Hand over
`docs/handoffs/DRY-LOADS.md`: a plain summary for Gabriel first, then A, B, C, then `## Decisions` and a short list
"what DRY-FIX must solve" (shapes, loads, order). Data and scripts in `docs/dryfire/`.
