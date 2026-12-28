# POST-WAY-ROUND: the looser hole moves to -7.0; a wrong post stays about 4 mm up

## Result (session 1, 2026-12-28)
Status: ready. **Yes: the looser pin hole and its pin go from s -7.5 to -7.0, in the posts and the riser. POSTS-SCREWS-CAD draws the table below (`LOOSE_S = 7.0` in its scripts, pin 13.5 instead of 13.6).**
- **Strength: no cost (simulated).** Worst dry fire, 1540 N, same mesh sizes before and after: loaded hole 206 and 206 MPa, u 0.75; tension 216 and 217, u 0.82 on 264; foot 205 and 209, u 0.76.
  Moved hole at its own worst push (about 535 N): 108 MPa, u 0.39. Riser web beside it: 100 MPa, u 0.22 on 460.
- **Fit (hand calculation):** the right post goes on as before (pin spacing may be 0.023 out at the worst sizes). A post of the other hand is held by the pocket's round wall and overlaps the pins by 0.11 mm at the most helpful sizes.
  **-7.2 is not a fallback:** only 0.014 there.
- **It is the pocket's wall that blocks it,** because both hands have the same spacing, 14.5. The room round the foot (0.15 drawn) would have to reach 0.48 before a wrong post went on.
- **One wrong way still goes on, harmless:** a limb's whole pair turned upside down on the other limb. The snug hole is still on the tip's side; the screw's head shows underneath.
- **Pin's end play:** at the old sizes it could be -0.05 mm. A pin 0.1 shorter with a straight side of 12.6 to 12.9 always leaves 0.15 to 0.65. Hole depth stays 4.6, so the flank keeps its 0.79.
- Nothing is in the CAD. Check first: `docs/cad/POST-WAY-ROUND/fit.py` (what blocks a wrong post) and `docs/retainer_flat/way_cases.py`.

![right and wrong post](../cad/POST-WAY-ROUND/way_round.png)

## Final sizes for POSTS-SCREWS-CAD
mm. Origin on the post's axis, s towards the limb's tip, n towards the limb. Bold: changed here. Everything not listed stays as in `RETAINER-FLAT.md`, "What to draw" (outline, crown, flat edge, pocket, M5).

| Part | Size | Draw |
|---|---|---|
| Post, snug hole (limb-tip side) | 5.02 to 5.03, at s +7.50, n +2.00 | 5.025 |
| Post, looser hole (other side) | 5.05 to 5.07, at **s -7.00**, n +2.00 | 5.06 |
| Both holes | 4.6 deep (+0 / -0.05), flat floor with R0.5, 0.3 x 45 at the mouth | 4.6 |
| Riser web, pin holes | two 5H7, at s +7.50 and **s -7.00**, n +2.00, 0.3 x 45 both sides | 5.0 |
| Riser web, centre hole; web thickness | 6H7; 5.0 | 6.0; 5.0 |
| Pins, 4 in all | 5 m6 hardened, **13.5 long (+0.1 / 0), straight side 12.6 to 12.9**; that makes the ends R0.3 to R0.5 | 13.5, ends R0.4 |
| Pin standing out of the riser | **4.2 to 4.3 on each side** | 4.25 |

Four posts, two hole patterns: upper left and lower right are drilled alike, upper right and lower left are the mirror image.

**Metal left at the moved hole** (measured on the solved shape with `walls.py 7.0 2.0 4.6`; riser computed), before and after: post's flank 0.79 and 1.09; face towards the limb 0.89 and 0.91; M5 hole 2.71 and 2.23 (2.20 with the looser hole's size);
riser's centre hole 2.26 and 1.78. The snug side is unchanged, so 0.79 stays the thinnest.

**On the bench**
1. Pins: cut, colour the last 2 mm with a marker, round the ends until the untouched straight side measures 12.6 to 12.9.
2. Push them into the riser until 4.2 to 4.3 stands out on each side.
3. **Lay each post down by hand before its M5 goes in: it must lie flat, no gap all round.** A 4 mm gap: wrong post. A hair's gap: a pin is too long or off-centre. Never pull a post down with the screw.

## Every wrong way to fit a post
| Wrong way | What happens |
|---|---|
| Post of the other limb, same height | blocked: pins miss, about 4 mm up |
| Upper post in the lower place of the same limb, or the reverse | blocked, same reason |
| Right post turned half a turn on its axis | blocked: overlaps by 3.3 mm, crown faces away from the limb |
| Post upside down, crown end on the riser | blocked: no pin holes in that end |
| Upper post in the lower place of the other limb, alone | goes on the pins. Shows at once: that limb has two upper posts (no thread) or two lower ones (thread at both ends, no recess for the head) |
| Both posts of a limb, turned over as a pair, on the other limb | goes on and works; screw head underneath. Same strength. Rule: the post with the head's recess goes on top. Room for the head underneath not checked |
| A pin left out | the post lies flat and nothing shows: step 2 on the bench is the check |

## Numbers
All simulated ones: elastic, no friction, M5 at 5 kN, cushion's stiffness assumed. Limits: 276 MPa (6061), 264 (25 000 cycles, assumed), 460 (7075).

| Quantity | Before | Moved | Limit, u | Label | Key |
|---|---|---|---|---|---|
| Loaded hole's mouth, 1540 N | 205.8 MPa | 206.2 | 0.75 | simulated, one density, same mesh sizes | 371f1e14, be036035 |
| Same, largest tension | 216.1 | 216.5 | 0.82 on 264 | same | same |
| Same hole on RETAINER-FLAT's finer meshes | 213; tension 218 and 219 | not re-solved | 0.77; 0.83 | simulated | 310b142c, 9ed5a07d |
| Foot of the post, 1540 N | 204.8 | 208.5 | 0.76 | simulated, one density | 371f1e14, be036035 |
| Riser web at the loaded pin, on its edge / 0.5 mm away | 287 / 184 | 285 / 188 | 0.62 / 0.41 on 460 | simulated, same mesh sizes; the edge itself does not converge (309 on a finer mesh, RETAINER-FLAT) | 2c6a0191, 6f93f98b |
| Moved hole, 1040 N in the post's middle | - | 108 | 0.39 | simulated, one density | 76cdc32f |
| Riser web at the moved hole, same push | - | 100 | 0.22 on 460 | simulated, one density | 6badd897 |
| Push on the moved pin | 518 N | 536 N | - | hand calculation, 1036 N at s 0 (hardest cushion, straight line) | `crown.json` of the work ahead |
| Loaded hole with the pin slid 0.3 to one side | - | 213; tension 226 | 0.77; 0.85 on 264 | simulated, one density | 67858bf9 |
| Wrong post's overlap, sizes on target / most helpful | goes on | 0.165 / 0.112 mm | over 0 blocks | hand calculation; milled rounds ±0.05 assumed | `fit.json` |
| Pin's end play, least / most | -0.05 / 0.55 mm | 0.15 / 0.65 | over 0 | hand calculation; web ±0.05 assumed | `play.json` |

## Decisions
- 2026-12-28 Decided: looser hole at -7.0; alternatives -7.5 with marks, -7.2; why: costs nothing, and -7.2 leaves 0.014 mm of block.
- 2026-12-28 Decided: pin 0.1 shorter with a closed window on its straight side; alternatives a deeper hole (eats the flank) or a smaller floor radius; why: the straight side is what meets the floor's R0.5, and 12.6, the shortest, is what RETAINER-FLAT solved, so the accepted mark at the pin's end does not change.
- 2026-12-28 Decided: pins centred to 4.2 to 4.3 on each side; why: slid 0.3 the tension rises 4 %, which on the finer meshes' 219 would be about 228, u 0.86 on 264. Within 0.1 of centre it is about 1.4 %, u 0.84.
- 2026-12-28 Decided: before and after compared on one coarse mesh instead of re-solving the fine one (queued behind long jobs, withdrawn before it started); why: the same mesh sizes show the change directly, and the coarse mesh reads within 4 % of the fine ones.

## Not covered
- The mark at the pin's end was not re-solved: same push, same shortest straight side.
- The posts' and riser's shapes are RETAINER-FLAT's and the work ahead's solids from the 27 December export; the CAD was not opened here. The pocket's wall was read on that riser solid: full round except at the flat, 3.8 high plus its chamfer.
