# Spec for TWIN-GAB4: Gabriel's twin requests, 12-10 and 12-11, in one task

Added 2026-12-11 by the coordinator. Gabriel asked for these by name. DESIGN_LOCK section 1 lets items 1–3 change the
default view; nothing else in the look changes (tag `twin-look-2026-12-09`). Say in the handoff exactly what the
default view now shows differently.

## 1. Strings around the cams and the cable knobs (12-10)
- "The twin should show the string and cables wrapping the cams and knobs."
- Today the strings stop where they leave the cams and knobs.
- Draw the wrapped part with the existing string model: `px2_twin/core/string_model.py`, the STR-HAND / TWIN-SNAP paths, and the CAD-STR geometry (`docs/cad/CAD-STR/`). Follow the cam groove and knob groove at every frame of the cycle.
- Take the cam and knob poses from the twin's own posed geometry, so a later CAD export (CAD-GAB3 fixes the left cam and the knob string) is followed with no code change.
- Numbers:
  - wrap angle at each cam and knob, at brace, full draw and rear stop;
  - drawn length vs the string model's length (≤ 0.5 mm, stated up front);
  - frame time before and after. No perf budget is loosened.

## 2. Limb colour scale at 0.78 % (12-10)
- "Allowable strain 0.78 in the twin so the limbs don't display as red."
- The limbs' displayed utilisation becomes strain / 0.78 %, the measured first-damage strain (12-09 bench).
- This is a **display allowable only**: the design rule stays 0.77 % at full draw (DESIGN_LOCK section 2, Gabriel 12-09 "Damage is fine let's keep 0.77").
- Check that the limb check rows still judge 0.77, and say so.
- Label it in the legend or tooltip in the existing style.
- State the limb peak and its colour before and after.

## 3. FE mesh on by default in the FE stress view (12-11)
- "MESH should be on by default in the twin when viewing FE stress, off by default when you switch to another viewing mode. Mesh should be white or black selectable."
- VIEW-MESH's toggle:
  - turns on when the view mode becomes FE stress;
  - turns off on any other mode.
- A user toggle inside a mode still works until the next mode change.
- Add a white / black edge colour choice next to the toggle, in the existing control style. Pick the default that reads best on the Abaqus rainbow in each theme, and say which.
- Keep the mesh lazy-loaded. If FE stress is the mode the twin opens in, state the open-time cost. If a perf or FE test budget can't hold with the mesh on at open, hand in `needs_human` with the numbers. Never edit a budget.

## 4. Sear stress that stays after the shot (12-11)
- "The sear shows big and persistent stress right after shooting and stays after the shot, that doesn't make sense."
- Find why. Candidates:
  - the field held at its last latched value;
  - load keyed to the wrong phase;
  - the release interpolation;
  - a load that is really there, such as a spring.
- Show the sear's load and peak stress, from the twin's own channels, at:
  - latched;
  - the release frame;
  - +1, +5 and +20 ms after;
  - at rest.
- Fix it so the sear's stress follows its real load. Unloaded means the rest colour.
- If part of it is real (e.g. a sear spring), say how much and why, with numbers.
- Check the other latch parts (nut, trigger halves, release block, pins) for the same fault, and fix them the same way.

## 5. Release block allowables to 7075 (TRIG-NOBLOCK section 6.4, DESIGN_LOCK section 3)
- `docs/fe/trig/loads.py`: the release block's `block_static` 1000 and `block_fatigue` 763.5 become 7075-T6 values (Sy 503, `assumed` handbook; state the fatigue value and its source). This tightens a limit; it does not loosen one.
- State the FE-TRIG block stress (172.6 MPa) against the new limits.
- If a twin colour or check changes, say which.

## Rules
- Labels honest (`simulated` / `measured` / `assumed`).
- No threshold, check or test loosened.
- Frozen files stay frozen.
- Twin look otherwise unchanged.

## Acceptance
- Items 1–5 done with their numbers.
- Tests green.
- `docs/handoffs/TWIN-GAB4.md` with `## Decisions` and before/after tables.
