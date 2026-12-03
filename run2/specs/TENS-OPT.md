# Spec for TENS-OPT: where the cable anchors (CableKnob on the Tensioner), optimised

Added 2026-12-03 18:00 by the coordinator, at Gabriel's request. His words:

> "Was there any optimization for the CableKnobs position/tensioner shape? I think that could be key. The compromise I tried to settle by intuition when designing tensioner originally was balancing how long it could be to make the strings pull the limbs more laterally and less longitudinally, but making it longer makes it weaker. I think that's a major thing to optimize."

## What was done so far (don't redo it, build on it)
- **STR-03** picked the build (cam D, limb stack 30 × 5) with the anchors **constrained**:
  - only inside the CAD-10 anchor envelope (`data/cad_snapshots/2026-12-01_anchor_envelope.json`, `docs/cad/anchor_envelope.md`, `docs/strings/buildable.md`);
  - the cable on today's CableKnob in today's Tensioner slot (5.1 mm of travel);
  - a few withdrawn alternative anchors.
  - The cable length is "the sensitive one" (`docs/handoffs/STR-03.md` §5, §8).
- **AS-SIZE** only **sized** the CableKnob, its screw and the Tensioner for strength at 640–687 N.
- Nobody has optimised the anchor position against the Tensioner's length and strength, which is the trade-off Gabriel describes.

## The question
1. Where should the CableKnob (the cable's fixed point) sit, and how long or what shape should the Tensioner arm be, to give the best crossbow? Gabriel's intuition: a longer arm makes the cable pull the limbs more sideways and less lengthwise, which is better, but the arm gets weaker.
2. First, establish with the twin **what the cable direction actually changes**:
   - limb root bending and axial load, and strain;
   - cam axle and limb tip loads;
   - the draw-force curve: stored energy, let-off, hand force, peak;
   - efficiency and arrow speed, if the twin gives them;
   - string and cable tension, strain, and the dry-fire loads;
   - nut and latch force.
   Say which of these the anchor position really moves and by how much, with numbers per mm of anchor move. If the effect is small, say so plainly: that is a valid answer.

## How
- Use the twin (`px2-twin` venv: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`) and STR-03's scripts and presets. Make **new** presets and copy the scripts; never edit frozen presets or baselines.
- **Variables:** the anchor point (x, z) in frame B, which sets the Tensioner arm length, shape and section. The cable length is re-set to the brace or tension target at each point. The Tensioner arm's strength at each length comes from AS-SIZE's method: material, section, screw and slot at the rear-stop cable load and at dry fire (DESIGN_LOCK §21: one accidental dry fire, no yield or fracture).
- **Compare two levels**, and say what each undoes:
  - **(A) Cam kept (cam D, CAD-A done):** move only the anchor and the Tensioner, re-setting the cable length. Nothing validated is reopened except the cable and the Tensioner.
  - **(B) Co-optimised with the cam:** if (A) shows a real gain that the frozen cam blocks. This reopens STR-03 and CAD-A, so it is Gabriel's call. Estimate the gain and stop there; don't redo the cam.
- **Constraints:**
  - the anchor envelope; clearances in every pose (Preload brace, Load full draw, rear stop) against limbs, cams, carriage, strings and body;
  - the Tensioner adjustment range kept or improved;
  - Gabriel's machining rule for aluminium plates (DESIGN_LOCK §6: lying flat, internal corners ≥ R1.1, R0.6 strict minimum, no side milling or second set-up);
  - **every existing function kept** (tensioning range, cable take-up, string-line clearance, assembly order). List them before and after.
- **Before removing or moving any feature,** ask why it is there (fixturing, assembly or test purpose).

## Output
`docs/handoffs/TENS-OPT.md`:
1. A plain verdict: is it worth changing, and by how much does the crossbow improve?
2. The sensitivity table per mm of anchor move.
3. The trade-off curve: gain against Tensioner strength or mass.
4. The recommended anchor and Tensioner (level A).
5. The level B estimate.
6. The function list; the checks table.
7. A CAD change list in frame B for CAD-A3, which draws the strings and cable anchors and waits on this task.
8. `## Decisions`.

If level A's best gain is small (under about 2 % on stored energy or arrow speed, and no meaningful load relief), recommend keeping today's anchor, so CAD-A3 goes on unchanged. If the recommended change needs Gabriel (it reopens the cam, changes the look, or lowers a margin), stop with `needs_human` in plain words, giving the options with what each changes physically.

## Follow-up after Gabriel's choice (12-03 21:00): option (b), with a slot that also reaches (c), and the wing boss reshaped
- **(b) is chosen**: knob at about B(-190.5, +-38.5), cam D untouched (the co-optimisation plan, `C:\PX2work\run2_state\research\coopt_plan.md`, found that redoing the cam adds only about 0.3 J).
- **Adjustable:** the knob slot in the widened wing must also reach the (c) position (about B(-197.0, +-40.0)), so Gabriel can choose after the limb-stiffness bench test. Give the cable length and Tensioner setting for both ends, and check every limit (hand <= 120 N at E40, hooks, nut, dry fire) at both.
- **Wing boss shape (Gabriel):** "the boss that is each wing is aligned with the grooves, but the force is not in this direction. So there is a lobe of material that serves almost nothing." Reshape each wing boss so its material follows the cable force line (at both knob positions and through the stroke, brace to full draw and dry fire), not the groove direction. Size it with AS-SIZE's method, with mass equal to or lower than (b)'s widened wing. Keep it machinable lying flat (DESIGN_LOCK section 6) and keep every function (tensioning range, take-up, clearances, assembly).
- **Correct the dry-fire table:** CAD-A drew the cam post roots at R0.2, not AS-SIZE's R0.25. Re-state the dry-fire capability (about EA 275 kN instead of 280 at (b), per the co-optimisation plan) for both knob positions.
- **Output:** update `docs/handoffs/TENS-OPT.md` with a frame-B CAD change list for CAD-A3: the wing outline with design-intent dimensions, the slot, the knob positions, and the list of fillets and chamfers to restore. CAD-A3 draws it using CAD-TOOLS' fillet and chamfer helper.
