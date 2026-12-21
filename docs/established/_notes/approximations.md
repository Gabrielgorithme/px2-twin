# Where the model still leans on guesses (kept 2026-12-21)

The 12-10 approximations register (`run2_state/APPROXIMATIONS_2026-12-10.md`, outside the repo) was a one-off survey, read in two sessions and stale on several items (E40, the 154 gr bolt, the `p2_pick` front page). It is no longer a register anyone must read. These are its items that still held on 2026-12-21, without the numbers that have since moved: take today's values from the task files in `docs/established/` and the decision log in `run2/lock/`.

This file sits in a subfolder on purpose: the files directly in `docs/established/` are written by the orchestrator after an audit, and the twin reads their first lines.

Why it matters for precision: most inputs below are uncertain by 10 to 50 %, which is why results are given to 3 significant figures and two-mesh convergence is asked for only where u ≥ 0.6 or the spot decides something (`run2/DESIGN_LOCK.md`, "Precision").

1. **Launch efficiency is not measured.** The twin's efficiency comes from its own model; published evidence for this kind of bow sits well below it. The 11 J floor depends on it. One chronograph shot plus a luggage-scale draw curve settles it. (`assumed`)
2. **String stiffness EA is a typical value, not a published one:** band about 159 to 270 kN around the 222.5 kN build value. It moves bolt energy and every dry-fire load. A pull test on one finished cable fixes it. (`assumed`)
3. **The 0.77 % limb limit is a literature value** (range about 0.4 to 1.2 %), next to Gabriel's one bench specimen, first damage at 0.78 to 0.79 % (`measured`, 12-09). Permanent set and repeat loading are not measured.
4. **Home-made string length:** ±2 mm assumed, plus primary creep. Each mm short on a cable adds about 0.02 % limb strain, and a short cable can't be corrected. Build long and set on the Tensioner. (`assumed`)
5. **String creep is a rule, not data:** static load kept under 10 % of the strand sum; no measured creep rate for this cord. (`assumed`)
6. **The nut-sear contact rests on an assumed pin tilt and an assumed nut hardness;** the delivered D2 nut's hardness has not been checked. Check the current margin in the latch task files before relying on it.
7. **Material allowables are handbook or sourced values; no coupon was tested.** Most margins ride on 7075-T6 yield and fatigue values.
8. **Nothing has been weighed.** Bolts, cams and tip assemblies are CAD volume times database density. A kitchen scale closes it.
9. **FE simplifies joints and corners:** bolted seats fused, sharp corners masked or given the tool's real radius, screw preloads assumed or zero, some fields tagged approximate in the twin.

Out of date and dropped: the front page on `p2_pick` (fixed by TWIN-FIX3, 12-10), and the E40 and 154 gr figures (E37 and 190 gr since 12-14 and 12-17).
