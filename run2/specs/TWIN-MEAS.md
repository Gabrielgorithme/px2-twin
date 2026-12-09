# Spec for TWIN-MEAS: measured data in the twin, and the carriage close-up's curved slots

Added 2026-12-09 19:15 by the coordinator, from two remarks by Gabriel about the twin.

## 1. "Measured 0, bench tests pending" is out of date
Gabriel: "can be replaced since I did the tests this morning. Also the string datasheet can be trusted as measurements".
- The workstation header (`px2_twin/web/3d/ws/workstation.js` `renderHead`, about line 396) hard-codes "measured 0 /
  bench tests pending".
- The decisions are in `run2/DESIGN_LOCK.md` §2, "What counts as measured":
  - the limb modulus (`docs/tests/limb_bending_2026-12-09.md`: 35.5 GPa measured, nominal 35 kept) is measured;
  - the 12-09 first-damage strain is measured;
  - the string's maker datasheet values are measured.
- Do:
  - Set the **provenance** of those inputs to `measured` where it is stored: `limbs_strings.E_provenance` in the presets
    and builds, and the string datasheet fields, wherever the string model keeps their provenance. Use the
    calibration path (`px2_twin/core/calibration.py`, `CalibrationData`/`CalibrationItem`) where it fits.
  - Cite the source: the test doc, and the datasheet file or reference already in the repo.
  - **Do not change a value.** E stays 35.0; the string values are unchanged. Show that the main results (energy, bolt
    speed, limb strain, check statuses) are identical before and after.
  - Where a simulation's `validation_level` follows `E_provenance` (draw_force), let it flip, and say what flipped.
  - The header shows the real count of measured inputs in force, from the payload, not a hard-coded number.
    For example "measured 3 · limb E, first damage, string datasheet", with a tooltip listing each item and its
    source. Any other "assumed"/"bench pending" label that contradicts this in the twin's panels gets the same
    update.
  - Classify any new DesignSpec field in `px2_twin/core/drift.py`. Regenerate generated files (builds, presets) with
    their generator; never edit them by hand.

## 2. The carriage close-up shows straight slots
Gabriel: "The carriage closeup panel doesn't show any curves in the tracks, it just show straight slots which clashes
with the 3D View".
- `px2_twin/web/3d/ws/mech.js` `CarriageSection` (and `LinkageSection` if it draws the same slots) draws the slots
  as straight bands from `slot_width_mm` plus the rear-slot end.
- Since TWIN-COCK (`docs/handoffs/TWIN-COCK.md`), the 3D view runs the dowels and cushions along the machined slot
  paths, including the curved stow arc.
- Do:
  - Draw the slot outlines in the 2D panel from the same CAD slot geometry the 3D view and TWIN-COCK use (the
    `SliderBody` plates' slot paths, `M.slots`), arcs included, in the panel's frame.
  - The pins and cushions in the panel sit on those paths at every sample, as in 3D.
- Checks by number:
  - the panel slot centrelines vs the CAD slot paths (max deviation, mm);
  - the pin centres vs the drawn slot centreline over the cocking samples (max offset, mm);
  - both against a threshold stated up front.

## Acceptance
- The header and panels show the measured inputs (count, names, sources) from the payload. Provenance is `measured`
  for limb E, first damage and the string datasheet values. Results are numerically identical before and after.
- The carriage close-up draws the true slot shapes, curves included, matching the 3D view, with the checks above
  passing.
- The tests of the files you changed pass, and `tests/test_cycle_contract.py` and `tests/test_twin_motion_check.py`
  stay green.
- `docs/handoffs/TWIN-MEAS.md` with `## Decisions`.
