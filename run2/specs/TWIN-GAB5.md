# Spec for TWIN-GAB5: Gabriel's twin list of 12-12 (afternoon)

Added 2026-12-12 17:05 by the coordinator. Every visual change here is asked for by Gabriel by name (DESIGN_LOCK
section 1 look lock). Anything not listed keeps its look.

## Gabriel's words (12-12)
- "We should add to the twin a display mode that shows the color in relative to max stress for each part, so even the
  parts far from their margins light up. For two purposes, so it looks cool and so we can clearly see the weak point in
  any of them."
- "Also there are ways to make the menu simpler, for examples mesh could have Off/auto/black/white instead of separating
  on/off from the colors."
- "Also the mesh density on the limbs doesn't look right, it looks like it gets denser at an area before the cam clamps,
  whereas it should get denser at the cam clamps"
- "Also the limsb stress colors don't seem to match with actual effort, they stay red before and during cocking instead
  of gradually ramping up during cocking"

## 1. Limb colours follow the load (bug, first)
Measured by the coordinator on the live twin (p2_sized, 250 gr, 352 samples, 25mm Limb#1):
- `pickSummary` gives `latched_E35` at all sampled steps but the last (return, catch, draw, latch, stow, trigger pull,
  release, launch, after_shot up to at least sample 292), then `shot_peak_154gr_E35` at 351. Scale 1.0, status
  `not_scalable` ("nonlinear, not scaled"), uLive 0.9794 from the first sample on.
- The LIMB-ROOT patches (`fe_limb_root.js`) follow the same case: state `full` at those steps, never scaled.
- The `brace_E35` field and LIMB-ROOT's `brace` state exist and are never chosen.

Do: the limbs' free length, root and tip show the strain of the sample's own limb state, ramping from brace to full draw,
at the rear stop, and through the launch and after the shot.
- The strain must come from the twin's solved limb shape or loads of that sample (draw_force / shot_dynamics), or from an
  interpolation between LIMB-ROOT's and FE-LIMB's solved states keyed on a solved quantity (for example the clamp moment).
  State which, and its error against the solved states (brace, full, rear stop, shot). No invented ramp.
- Check: the colour value at brace, mid draw, full draw and rear stop against the twin's own limb strain at those samples.
  The limb at rest is not at zero (brace preload, about 0.2 % strain).
- List every other part whose field stays at its baked load through the cycle (status `not_scalable`). Fix those that can
  follow a solved load the same way; for the rest the panel says plainly that the colour is for one fixed load.

## 2. The limb's tip field and mesh sit about 30 mm before the clamp (bug)
Measured on `px2_2026-12-12`: the viewer's tip origin (`limb_tip_left.cad_pose.origin_B`) is x -105.64, the start of the
limb's straight tip (the sizing model's free length 182). The LimbClamp meshes start at x -76.14 and the limb ends at
x -58.6. So the clamp's mouth is about 29.6 mm further along the limb (s about 211.6). LIMB-ROOT's tip model is
the limb IN the clamp slot (exit edge at a = 0, slot floor at a = 17), but it is drawn with a = 0 at s = 182, and its
loads are the section resultants at s = 182 (`docs/fe/limb_root/loads.py`, S_CUT_TIP).
`px2_twin/sims/draw_force/root.py` TipGrip already has the CAD's grip (free length 212, STR-10). STR-03 section 4: the
CAD grip changes the root strain 0.7422 to 0.7394 %, so the sizing model's default stays as it is.

Do:
- Re-solve LIMB-ROOT's tip (2D, local, short) with the resultants at the CAD's clamp exit, for the states the twin shows.
  Old/new table. One solve at a time; FE-1212's solves have priority.
- Draw the tip field and its mesh lines where the clamp is. Between s 182 and the clamp mouth show the limb's beam
  strain from the same end force, with beam stations there.
- Check: the dense mesh columns at the clamp mouth and at the slot floor lie within 0.5 mm of the CAD clamp's mouth and
  of the limb's end, on all four limbs, at the CAD pose and at full draw. Check the root the same way (crown edges against
  the retainer).

## 3. Colour mode "weak point" (new)
- The stress view gets a colour choice: **Margin** (today's scale, default) and **Weak point** (each part against its own
  maximum). One small control beside the stress toggle.
- Weak point: colour = the part's stress at this sample / the part's highest stress over the whole shown cycle. So parts
  still ramp while cocking, and at its own peak each part shows red at its weakest spot. Use each part's allowable-ratio
  where a part mixes measures (limbs: strain).
- Same 12-band rainbow. The legend says it is relative to each part's own maximum and is NOT a margin; the dark-red
  over-limit colour is not used in this mode. Hovering or selecting a part shows its maximum in MPa (or %) and its margin.
- Not-converged spots (singular corners) do not set the maximum: use the part's governing converged peak, and keep the
  mask. A part with no load in the cycle stays neutral.
- Computed from data already sent, or sent once per payload: no per-frame server call.

## 4. Simpler menu
- Mesh: one choice **Off / Auto / Black / White** in place of the on/off toggle plus the edge colour.
- Go through the rest of the view menu for the same pattern (a switch plus a dependent setting, or two controls for one
  thing) and merge those. Nothing that can be done today may be lost. List before/after in the handoff.
- Keep the existing `PX2V` hooks that tests use.

## Rules
- **No test, budget, threshold or gate changed** (not authorised). If a test pins the old menu or the old limb case, stop
  with `needs_human`, the exact lines and the reason.
- `test_perf.py` is in this task's tests. The limbs now repaint as they load: keep the frame cost inside the budgets.
- LIMB-ROOT's and FE-LIMB's published root results do not change.
- **Draw budget (FIX-PERF2, 12-12):** with the FE view on the twin draws 517 calls, exactly its 517 limit, and 0 buffer
  uploads per step are allowed. Add no draw call and no per-step buffer upload: merge into existing meshes, and use
  uniforms or textures. See docs/handoffs/FIX-PERF2.md.

## Acceptance
- The four checks above with numbers; screenshots at brace, mid draw and full draw in both colour modes, and a close-up of
  the limb tip at the clamp.
- `docs/handoffs/TWIN-GAB5.md` with `## Decisions`.
