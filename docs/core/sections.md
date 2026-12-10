# Limb section modes

Code: `px2_twin/core/sections.py` (`limb_second_moment(width, thickness, mode)`). Schema: `LimbsStringsSpec.section_mode`. Units mm, mm⁴.

The limb bends through its thickness about the mid-thickness axis. All modes are symmetric about that axis: no product of inertia, extreme fibre at t/2, so strain = M·(t/2)/(E·I) keeps its form.

| Mode | Section | I | w 20, t 5 | w 20, t 6 |
|---|---|---|---|---|
| `scaled_25mm` (legacy: frozen and history presets) | 25×t stadium, I scaled by w/25 and (t/5)³; not a real section at w ≠ 25 | I₂₅·(w/25)·(t/5)³ | 191.21 | 330.41 |
| `stadium` (default; the build) | flat w−t + two half-round ends | (w−t)t³/12 + πt⁴/64 | 186.93 | 315.62 |
| `ripped_one_edge` (CORE-08) | 25 mm stadium stock ripped on one edge to w: flat w−t/2 + one half-round end | (w−t/2)t³/12 + πt⁴/128 | **197.63** | 337.81 |
| `rectangular` | both round edges ripped off | wt³/12 | 208.33 | 360.00 |

All values `simulated` (closed-form geometry, no measurement). The picked build (`p2_pick`, preset `str03_pick_camD_30x5`) is the 30 × 5 full-width `stadium` strip, no rip: I 291.1 mm⁴ per limb, the same as the measured 30 × 5 blank (`docs/tests/limb_bending_2026-12-09.md`). The 20 mm columns above are the worked example from CORE-08 (the old ripped plan, history).

## `ripped_one_edge` derivation

Rectangle of width w−t/2, full thickness t, centred on the bending axis: (w−t/2)t³/12. Half-disc of radius r = t/2 whose diameter lies across the thickness: the bending axis is a symmetry axis through the parent disc's centre, so it carries half of πr⁴/4, i.e. πr⁴/8 = πt⁴/128. No parallel-axis term. The result is also exactly the mean of `stadium` and `rectangular` (two round ends, one, none).

Valid range t/2 ≤ w ≤ 25 − t/2 (22.5 at t 5). A wider rip cuts into the stock's far round end; the function raises `ValueError` there rather than return a wrong I.

Independent check (`tests/test_sections.py`): area, centroid, I and product of inertia from Green's theorem on the section outline with a 20 000-point arc agree with the closed form to 1e-6 for six (w, t) pairs.

## Against STR's form

STR (docs/strings/baseline.md §6.1 on `task/STR-01`) writes I = (w−2.5)t³/12 + πt⁴/128 = 197.6 mm⁴ at w 20, t 5. Identical to this one at t = 5 for every w. At t ≠ 5 it keeps the flat at w−2.5 while the end grows to radius t/2, so the overall width is no longer w: at w 20, t 6 it gives 346.81 mm⁴ (a 20.5 mm wide section) against 337.81 here. Use the t/2 form.

## Where it is used

`px2_twin/sims/draw_force/sim.py::_compute_I` (STR-owned) has its own copy of the first three modes and raises on `ripped_one_edge` until STR-06 adds it there; calling `limb_second_moment` is the intended route. A test holds the core copy bit-identical to `_compute_I` for the three existing modes.
