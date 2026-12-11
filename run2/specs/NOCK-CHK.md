# Spec for NOCK-CHK: can the string slip over or under the bolt's flat tab? Four nock options compared (Gabriel 12-11)

Added 2026-12-11 by the coordinator. Gabriel 12-11: "a flat butt seems like the string would risk slipping and missing.
Clip on sounds so much more reliable. But at those speeds and forces I don't really know what to imagine" … "Go ahead".

Today's nock (BAL-08, `px2_twin/sims/bolt/design.py`, `bolts_v1.json` "tang"):
- a flat tab 2.5 thick (y) × 4.0 tall (z);
- rear end full round in plan (R1.25);
- flat in z, with no vertical cradle.

The string is the served cord, about Ø3. That leaves about 0.5 mm above and below. It is held between the frozen
NutV2's two claws at the latch, with the BoltHold spring arm above the bolt.

Research summary with sources: `docs/bolt/nock_research_2026-12-11.md`. The historical claw-nut crossbows used a flat
butt between the claws, with a light spring on the butt.

## Do
1. **Static geometry, with the tolerance stack.**
   - The string's centreline z at the nock against the tab's z band (bottom to top), at the latch and along the whole
     power stroke to bolt separation, from the twin (default build `p2_sized`).
   - The cam-to-cam line's height against the tab at each instant. That is where string tension pulls the string.
   - Stack the drawn tolerances (nut groove and claws, guide trough floor, bolt Ø5 / tang height, string diameter
     band, cam axle heights) and state the worst-case offset against the 0.5 mm margin.
2. **Release kinematics.** From the latch twin (TRIG-FIX / FE-TRIG / STR-HAND models), find the claws' motion as the
   nut rotates open. Does it give the string a vertical velocity or offset at the instant it leaves the claws? Give
   numbers.
3. **Dynamics.**
   - From the shot model (string model and the twin's `shot_energy` / launch path), find the string's vertical motion
     at the nock during the stroke, and the normal force on the tab against time.
   - Find the friction margin: the vertical force needed to slide the string off, against the vertical forces from
     items 1–2, for μ 0.1–0.3 (`assumed`).
   - If the model has no vertical degree of freedom, say so and bound it with a hand estimate.
4. **The four options on our geometry**, each judged with numbers on capture margin, effect on the bolt (a vertical
   yank if the string line is offset), serving wear, fit with the frozen nut and the claws, machining at home, and mass:
   - (a) flat, today's;
   - (b) flat with a shallow vertical groove, 0.3–0.5 mm deep;
   - (c) half-moon;
   - (d) clip-on: can anything reach around the string behind the claws without touching the frozen NutV2? What
     release force would it need?
5. **Recommendation.** One option, plus a cheap bench check Gabriel can do: slow-motion video of the first shots, and
   what to look for.

## Rules
- Study only: no CAD, no twin code change. The nut is frozen.
- Labels honest.
- If the worst case clears by a wide margin, say so plainly and keep (a).

## Acceptance
- Z-band table at the latch and along the stroke, with the tolerance stack.
- Release-kick numbers.
- Friction-margin table.
- The four-option table.
- A recommendation with a follow-up edit list if a change is chosen.
- `docs/handoffs/NOCK-CHK.md` with the plain verdict first and `## Decisions`.
