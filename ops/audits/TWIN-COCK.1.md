# Audit TWIN-COCK #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T17:24:40+01:00, branch `run2/TWIN-COCK`.

The stow fix is right and I found no blockers: **PASS-WITH-NOTES**.

**What I checked myself**
- **Diff scope:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. When `stow.arc_centre_x_B` is unset, the stow sim's cache key and output are the same as before, so other presets and p2_sized are untouched. The default contract is also unchanged, because the cushions are added in the smooth (display) layer only. In both part maps the only changes are the 10 "Oblong Slider" nodes moving out of `carriage` into the three cushion parts, plus the coverage counts. I read the centroids: all four rear sliders (including both 4.3x0) sit on the rear pin at z 6. The four front sliders sit on the front pin at (1.2853, -4.1127), and the two trimmed sliders on the closer rod.
- **Hand check:** the stowed front pin is 17.000 mm from (-15.2097, 0), which is R 17. Rear pin to front pin is 22.825 mm, which equals hypot(20, 11). The tilt is atan2(-10.113, 20.463) − atan2(11, 20) = -55.11°. The straight run before the curve is (-15.2097 − 20) − (-39.8506) = 4.641 mm. The front cushion's CAD angle of -104° is the clockwise tangent at the stowed pin.
- **Re-run of the stow sim on p2_pick, with and without the arc centre:** with the CAD arc, the stow ends at rear pin -19.1777, front pin (1.2853, -4.1127) and tilt -55.109°. The crank margin is 1.0877 mm against the 1.0 limit and passes. The rule box gives 4.05 vs -2.4 and passes. The pin stays on the arc to 4e-15 mm. All of this matches the handoff, the CAD and Run 1's `docs/stow/stow.md`. My own draw_force input didn't reproduce the twin's brace exactly, so I didn't use the return clearance. The stowed end state doesn't depend on the brace once the arc is fixed.

**Notes for Gabriel and later tasks**
- **Crank margin:** 1.088 mm against the 1.0 mm limit. This is the CAD's own value; the earlier 5.73 mm came from the shifted arc. It is thin for a stack-up.
- **`test_twin1b`:** the rule-box status assertion now follows its own value, so it no longer guards anything. The value-equals-sim assertion still carries the test, and the evidence justifies the change. Pinning `PASS` would be a stricter replacement.
- **Closer branch:** the checker's centreline for it is the closer rod's computed path, not a slot read from the CAD. Only its end cap is compared with the CAD, so that part of the check is partly against its own source.
- **Closer cushion in the CAD:** it sits 35.9° off its branch tangent (the CAD-STOW D6 artefact). The twin now turns it onto the tangent, so the twin and the CAD differ there by design.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Stow crank margin is now 1.088 mm against the 1.0 limit. It is the CAD linkage's own value (Run 1 stow.md 1.0877), not something this branch lowered; the earlier 5.73 came from the shifted arc. It is thin for a stack-up: worth showing Gabriel as a known small margin.",
    "test_twin1b: the stow_lever_floor status assertion now follows its own value, so it no longer guards anything. The value-equals-sim assertion carries the test. Justified by the evidence; pinning PASS (4.05 vs -2.4) would be a stricter replacement.",
    "The checker's closer-branch centreline is the closer rod's computed path, not a slot read from the CAD (only its end cap is compared), so 'cushion_closer on its slot' is partly checked against its own source.",
    "The CAD's closer cushion sits 35.9 deg off its branch tangent (CAD-STOW D6 artefact). The twin turns it onto the tangent, so the twin and the CAD differ there on purpose: worth a CAD fix later."
  ],
  "summary": "Re-ran stow_kinematics on p2_pick with and without arc_centre_x_B: end state rear pin -19.1777, front pin (1.2853,-4.1127), tilt -55.109, crank margin 1.0877 match CAD/stow.md; hand check of R 17.000, pitch 22.825, run 4.641 mm and tilt agrees; part-map split, cache-key invariance and default-contract invariance verified. PASS-WITH-NOTES."
}
```
