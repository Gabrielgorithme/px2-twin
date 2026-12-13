# TWIN-FE-TIME: the twin's stress colours follow the loads at every moment

Gabriel 12-13, his words: "In the twin, riser fea doesn't scale with time after the shot during the bouncing phase. Plates
also don't have their stress updated accurately during the shooting phase. Have a dedicated agent fix those and look for
similar things"

## 0. Remove the engineering look first
Gabriel 12-13: "Also remove the "engineering" display mode from the twin, I never use it". Remove the Engineering button
(`index.html`), the `ENGINEERING` look (`looks.js`) and every engineering branch (`animate.js`, `effort.js`,
`fe_stress.js`, the check pages and probes). Realistic becomes the only look. Nothing else may change appearance: the
realistic look, its colours and the FE colours stay identical (check with numbers: colours read from the scene before and
after). Tests that exercise the engineering look go with the feature he removed: drop or adapt only those parts, quote
his words in the commit, and list each test change in the handoff. Limits stay; the FE program count only goes down.

## The things he saw
1. **Riser after the shot.** In the bounce (after_shot and its ring_down segment, TWIN-RING), the riser's colours don't
   change with time. They should follow the riser's loads (limb and string forces from shot_dynamics' timeline and
   ring-down) at each sample.
2. **Plates during the shot.** The plates' stress isn't updated accurately while the string runs forward. Their colours
   should follow the plate loads (pins, carriage, latch release, string) through the shot.

3. **A grey zone on the right limb** (Gabriel 12-13: "And on the right limb there's a grey zone for some reason"). Find
   which vertices are grey and why: masked root or tip vertices (`n_masked_vertices` in the limb's field), the 30 mm move of
   the limb field and mesh in TWIN-GAB5, the mirror between the left and right limb, or a range gap. Fix the cause. Grey is
   right only where there truly is no valid value (say so in the panel); otherwise show the value. Check both limbs agree
   (mirror) at the same moment.

## Look for the same kind of fault everywhere
For every part with an FE field (`data/fe_fields/manifest.d/*.json`: 46 `linear`, 1 `moving`, 16 `none` today) and every
phase (rest, unstow, cocking, latched, the shot, after_shot / ring_down, the rear stop, a dry fire if the twin shows it):
- where the colour at that moment comes from (which field, which scaling channel, which sim value), and whether it
  follows the sim's load over time or sits frozen, jumps or uses the wrong channel;
- a table of part x phase: OK / frozen / wrong channel / no data, with the number that proves it (the colour scale factor
  against the sim's load channel over the samples).
Fix every gap with an honest rule (Gabriel's first rule: scientifically honest):
- `linear` scaling where the part stays linear-elastic and the load pattern is the same shape;
- a field per load pattern, or superposition (as GPU-MOVE and FE-MOVE did), where the load pattern changes;
- the existing "approximate" marking where neither holds.
Never show a colour that the data doesn't support: a part with no valid field at a moment shows "no data", not the last
colour. If a fix needs a new FE solve, batch it on Winder (free until 12-15 17:00, one at a time through the runner;
nothing over about 3 GB locally).

## Rules
- The look is his (rule 2): colours follow the data; no change to palettes, scales or menus.
- Keep within the twin's speed test (at most 4 FE programs, test_perf).
- FE-1212 (cam fields, mesh set px2_2026-12-12) and FE-MOVE3 (outer plates' moving loads during cocking) merge before this
  task starts. Build on their fields; don't redo them.
- Prove each fix with numbers per sample (scale factor vs load), not screenshots.

Hand in `docs/handoffs/TWIN-FE-TIME.md`: a plain summary first (what was frozen or wrong and what it does now), the
part x phase table before and after, then `## Decisions`.
