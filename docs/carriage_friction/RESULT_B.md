# Carriage friction, independent check (B), 2026-12-29

## Answer
- **His path is real, but only for a carriage whose two sides are free.** The string squeezes the two hooks **towards each other**, not apart: each side gets the leg's outward pull minus the middle span's inward pull, `Fy = T (1 - sin a)` inward, 128 N per side at full draw. Free sides lean on the middle plates' top edge and rub: 63 to 79 N at mu 0.2.
- **The link removes all of that** (the 128 N becomes compression in the spacer, 0 N on the liners), about 40 % of the total.
- **The larger part is not on his path and the link does not touch it:** the string pulls 19.4 mm above the pin line and the two pins are only 20 mm apart, so the carriage tips and presses its pin sliders on the slot walls with 1.4 times the pull (543 N at full draw). That costs **42 / 109 / 169 N at mu 0.08 / 0.20 / 0.30, or 11 / 29 / 45 % of the pull**, linked or not.
- No jamming: it would need mu above 0.5 (pin spacing / twice the string height). Sideways guide: length 28.7 over width 20, far from binding.

## Forces across the bow and friction (script `carriage_fbd.py`, numbers in `carriage_fbd.json`)
Per side: `Fx = T cos a` forward, `Fy = T sin a - T` (leg out, middle span in). Whole carriage: sum Fy = 0; what is left is `dT sin a` and a yaw `dT cos a x 4.4 mm` when the legs differ by dT. Slots: `Rf = H h / (L - mu zf)`, `Rr = Fm sin b - Rf`, friction `mu (|Rf| + |Rr|)`; h 19.39, L 20, zf 11, b the midarm's angle.

| Position | Leg tension T, angle to the slide | Pull H | Per side, inward | Slot walls, front / rear (mu 0.2) | Friction linked, mu 0.08 / 0.20 / 0.30 | Friction, free sides (old hook place) |
|---|---|---|---|---|---|---|
| Start of draw | 30 N, 89° | 1 N | 0 N | 1 / 1 N | under 1 N | under 1 N |
| Half way (70.6 mm) | 67 N, 56° | 75 N | 12 N | 82 / 1 N | 7 / 17 / 27 N (9 / 22 / 36 %) | 9 / 23 / 38 N |
| Full draw (141.1 mm) | 203 N, 22° | 377 N | 128 N | 411 / 132 N | 42 / 109 / 169 N (11 / 29 / 45 %) | 68 / 175 / 272 N (18 / 46 / 72 %) |
| Rear stop, latching | 211 N, 21° | 395 N | 136 N | 430 / 171 N | 46 / 120 / 187 N (12 / 30 / 47 %) | 74 / 192 / 299 N |
| Shot | string on the nut, carriage stowed in front | 0 | 0 | 0 | 0 | 0 |

Labels: T, angle, H simulated (twin `draw_force.hook_points`, file `run2_state/twin_build_cache/p2_sized_43e0dc33c4537c1f75c22d24.json`). Geometry read from the CAD export of 12-27 (`data/meshes/px2_2026-12-27/px2.glb`). mu, the old hook place (y 10) and "free sides" assumed. The shot row is assumed from the cycle description.

## Movement inside the gaps (CAD nominal)
- Channel 3.0 wide, plate 1.9, one 0.5 liner: 0.6 in total. **In the CAD both liners sit on the same (left) face of their plate**: left plate 0.00 from its liner, right plate 0.10. Linked, the carriage shifts 0 to the left and 0.5 to the right, where it meets **bare aluminium** (right outer plate, face contact).
- Yaw: 1.0° (0.5 over 28.7 mm), contact on the plate's end edges. Roll: the pin sliders pinch in their slots first, at 0.23° (0.05 play at 12.5 mm), 0.09 mm at the plate's top.
- Free side at full draw: 163 N on the **top edge** of the middle plate, 17 mm above the pins, edge contact; 35 N at the front end on the outer wall.
- Plates' bending: the outer plates are free over 189 mm, 9 to 37 N/mm at mid stroke; the middle plates 53 to 213 N/mm (beam formulas, assumed supports). With the link they carry almost nothing.
- Where the sides join: one M2.5x16 through the spacer (face about 5.3 mm square), plus the two pins in 1.9 mm bores, which give little. Spacer 204 kN/mm in compression. In bending the joint carries 2.1 N m at full draw; it starts to open at 1.1 and tips at 3.4 (preload 1140 N assumed from 0.57 N m).

## Ranking at full draw, mu 0.2
| Cause | Newtons |
|---|---|
| Tipping on the slot walls (string height, midarm angle) | 109 |
| Sideways squeeze, free sides only | 63 to 79 (liner); more on bare aluminium |
| Link 0.05 mm wider than the channel, at the stroke's ends only | 7 to 54 (0.5 to 2 N at mid stroke) |
| 50 N sideways by hand, if all of it reached the carriage | 10 on a liner, about 25 on aluminium |
| String held unevenly on the teeth (most that friction can hold, 55 N) | 7 |
| Limbs 5 % apart | 1.3 |
| Pin bending tilt | 0.5 |
| Closer bushing on the nut, string on the guide | not sized |

Most sensitive input: mu on the slot walls, about 6 N of friction per 0.01 of mu at full draw. Next: the ratio string height / pin spacing (pins 30 mm apart would halve it: 56 N; 1 mm lower string: -8 N).

## Bench test
Bow held nose down, no string, lever link off. Lift the carriage by its rear pin with a spring scale, with 10 kg hanging on it three ways: (1) from the rear pin; (2) from the hooks, cord straight down; (3) from the hooks by one cord looped round both, its legs spread 22° by a bar. Friction = reading - weight. Expected (hand formula, straight pull, so no help from the midarm's angle): (1) about 0; (2) 16 / 43 / 68 N for mu 0.08 / 0.20 / 0.30, which also measures mu; (3) the same as (2) if the link works, 16 to 20 N more with free sides at mu 0.2. Loose carriage dragging at the ends of the travel only = the link's width.

## Doubts
- Prototype 1's geometry is not in the repo; "free sides" uses today's parts without the spacer. Its wall forces are a least-total estimate, so a lower bound.
- The liners' side in the CAD may be a modelling slip; check the build.
- The joint opening partly at full draw (2.1 against 1.1 N m) rests on an assumed preload and face size.
- Midarm below the pin line over the whole draw is assumed from the full-draw pose; lever sizes are from a 12-01 document.
- String against the bolt guide's top and the closer's force were not checked.
