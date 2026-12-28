# POST-ONE-KIND: yes, left and right limb posts can be the same part

## Result (session 1, 2026-12-28)
Status: ready. **Yes: both pin holes alike, at s ±7.50, 5.02 to 5.035, drawn 5.03. One kind of upper post, one kind of lower post, each fits either limb. The table below replaces POST-WAY-ROUND's.**
- **Strength (simulated, worst dry fire 1540 N, thinnest pin 5.004):** with both holes at 5.03 / 5.04 / 5.05 the hole's mouth reads 213 / 214 / 215 MPa, u 0.77 to 0.78 on yield. Strength does not limit the size up to 5.05.
  Hard shot 1308 N at 5.04: tension 194 MPa, u 0.73 on fatigue (one density).
- **What limits the size is the hidden mark at the pin's end.** Gabriel accepted "under 0.1 mm deep". Depth on the coarse / fine mesh: 5.03 0.081 / 0.075 (what he accepted), 5.04 0.107 / 0.083, 5.05 0.141 / 0.096. So 5.05 to 5.07 is out for a loaded hole.
  5.035 is between the solved sizes: about 0.09 / 0.08 (straight line, not solved). Its strain at the worst dry fire is about half again the accepted one.
- **Fit (hand calculation):** at 5.035 the hole spacing of post and riser may differ by 0.023, the same as the left-and-right pair allowed; at 5.03 by 0.018; at 5.02 by only 0.008. So: mill 5.03, try the post, open both holes to 5.035 if it doesn't go on.
- The mark does not grow: a second dry fire at 5.04 adds about 0.001 % and no depth (simulated, one density).
- **Not measured:** how well his mill repeats a 15 mm spacing. One set-up per part and both hole rows along the same machine axis cancel most of it; I assume 0.01 to 0.015.
- With the spacing 0.02 off in 5.035 holes, the dry fire reads 225 MPa, u 0.81 (one coarse density; about 0.84 if corrected to the fine meshes).
- Nothing is in the CAD. Check first: `docs/retainer_flat/one_kind_cases.py`, and the `hole 5.04` / `hole 5.05` rows of `edge_results.json`.

![same post, left or right](../cad/POST-ONE-KIND/one_kind.png)

## Final sizes for POSTS-SCREWS-CAD
mm. Origin on the post's axis, s along the limb, n towards the limb. Bold: changed from POST-WAY-ROUND. Outline, crown, flat edge, pocket and M5 stay as in `RETAINER-FLAT.md`, "What to draw".

| Part | Size | Draw |
|---|---|---|
| Post, **both pin holes** | **5.02 to 5.035, at s ±7.50**, n +2.00 | **5.03** |
| Both holes | 4.6 deep (+0 / -0.05), flat floor with R0.5, 0.3 x 45 at the mouth | 4.6 |
| Riser web, pin holes | two 5H7 at **s ±7.50**, n +2.00, 0.3 x 45 both sides | 5.0 |
| Riser web, centre hole; web thickness | 6H7; 5.0 | 6.0; 5.0 |
| Pins, 4 in all | 5 m6 hardened, 13.5 long (+0.1 / 0), straight side 12.6 to 12.9, ends R0.3 to R0.5 | 13.5, ends R0.4 |
| Pin standing out of the riser | 4.2 to 4.3 on each side | 4.25 |

Two upper posts alike, two lower posts alike, no left or right mark. In the prepared scripts (`scripts/common.py`): `LOOSE_S = 7.5`, `SNUG = LOOSE = 5.03`; the `Right` configuration goes.

**On the bench**
1. Post: both pin holes in one set-up with the M5 hole. Riser: both pin holes in one set-up, milled under size in place, then reamed. Lay both parts with the two holes along the same machine axis.
2. Mill the post's holes to 5.03. Try it on the riser's pins by hand: it must lie flat, no gap all round. Too tight: open both to 5.035. Never pull a post down with the screw.
3. Try every post on both limbs before calling them alike.
4. Pins: length, ends and centring as in POST-WAY-ROUND, unchanged.

**Other ways to make it fit, not needed**
- One jig to ream post and riser: a reamer can't reach the flat floor of a blind hole (its tip leaves about 1 mm, AXLE-CAP-FLUSH), so the post's holes are milled anyway.
- Both 5H7 with a thinner pin (5 h6): no play at all at the worst sizes, so no spacing error allowed, and the pin gets loose in the riser.
- Drill press by eye: errors of 0.1 or more (assumed). Neither this nor the left-and-right pair takes that.

**Upper and lower the same part? No:** the upper one has the recess for the M5's head, the lower one has its thread. One part would need a nut and a pocket for it.

**Wrong ways left:** turned half a turn on its axis: blocked, overlap 1.3 mm at the easiest sizes. Upper post in a lower place: goes on, shows at once (no thread for the screw). Left and right swapped: no longer wrong.

## Numbers
Simulated: elastic unless noted, no friction, M5 at 5 kN, cushion's stiffness assumed. Limits: 276 MPa (6061 yield) for the dry fire, 264 (25 000 cycles, assumed) for the shot. Hole sizes on the thinnest pin.

| Quantity | 5.03 | 5.04 | 5.05 | 5.07 | Label | Key |
|---|---|---|---|---|---|---|
| Mouth, 1540 N, von Mises, MPa | 206 / 213 | - / 214 | 208 / 215 | 211 / - | coarse / fine mesh | 3b3742d2, 310b142c; 7feed601; ce758632, e0bdf975; 9f48612b |
| Floor corner, same, MPa | 166 / 166 | - / 180 | 186 / 185 | 214 / - | same | same |
| Largest tension, dry fire, MPa | 216 / 218 | - / 220 | 227 / 223 | 259 / - | same | same |
| Largest tension, 1308 N shot, MPa | - | 194, u 0.73 | - | - | one density, coarse | 969dfe75 |
| Pin's end, elastic, 0.2 mm from its edge, MPa | 179 / 177 | 196 / 196 | 215 / 211 | - | cut-out, coarse / fine, yielding allowed | `edge_results.json` |
| u there, dry fire | 0.65 | 0.71 | 0.78 | - | same | same |
| Mark, 1540 N: depth, mm | 0.081 / 0.075 | 0.107 / 0.083 | 0.141 / 0.096 | - | same | same |
| Mark, 1540 N: largest permanent strain, % | 0.088 / 0.105 | 0.100 / 0.202 | 0.138 / 0.422 | - | same; **not converged** | same |
| Mark, 1308 N: strain, % | 0.019 / 0.020 | 0.046 / 0.071 | 0.058 / 0.176 | - | same | same |
| Mark, second dry fire at 1540 N adds, % | under 0.001 | about 0.001, no deeper | - | - | one density, coarse | same |

| Spacing 0.02 off (thickest pin) | Von Mises / tension, 1540 N | u on yield | Key |
|---|---|---|---|
| Equal 5.035, holes further apart / closer than the pins | 225 / 229; 222 / 234 MPa | 0.81 | 9f4c83db, e9cafadf |
| Left-and-right pair, 5.02 and 5.05, same | 209 / 214; 216 / 217 MPa | 0.78 | 1550e97f, 6a682c95 |

All four: simulated, one coarse density, which reads up to 4 % under the fine ones at the mouth.
Spacing accepted (hand calculation, `docs/cad/POST-ONE-KIND/fit.json`): pair 0.023; equal 5.02 / 5.03 / 5.035 / 5.04: 0.008 / 0.018 / 0.023 / 0.028.

## Decisions
- 2026-12-28 Decided: equal holes, 5.02 to 5.035, drawn 5.03; alternatives the left-and-right pair, or equal holes to 5.05; why: same spacing error allowed as the pair, the mark stays under the depth he accepted, one kind fewer.
- 2026-12-28 Decided: the accepted size is read as the depth he was told, under 0.1 mm; why: that is what he said yes to. The strain is given beside it because it does grow.
- 2026-12-28 Decided: 5.07 solved on one coarse mesh only, its fine solve withdrawn from the queue; why: 5.05 already fails on the mark.

## Not covered
- A 5.04 hole that slips through is not scrap: u unchanged, the mark sits right at 0.1 mm in the worst case of everything at once.
- The mark was not solved with the spacing off; on the coarse mesh the pin's end reads 155 to 164 MPa there, against 153 (5.03) and 178 (5.05) with the spacing right.
- The cut-out carries 2 % less to 5 % more push than the global solve (5.04: 697 and 743 N against 709), so its coarse depths read a little high.
- Shape as solved by RETAINER-FLAT and POST-WAY-ROUND (27 December export); the CAD was not opened here.
