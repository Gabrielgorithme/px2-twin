# RETAINER-FLAT: session log

## Old Result (session 4, 2026-12-28)
Status: continue. **Everything stands but one spot: the hole's wall at the end of the loaded pin. Don't draw the pin holes yet.**
- **Unchanged yes:** flat underside, 6 mm riser hole, two 5 mm steel pins per side in blind holes, back 3 mm thicker, flat edge, snug hole on the limb-tip side. 6 M3, nuts and washers go; 18 holes become 12. One pin: no.
- **The question asked is answered: an R0.5 floor corner settles** at 173 / 193 / 200 MPa, u 0.73 (sharp: 188 / 227, rising); tension 210 / 221 / 223 MPa (sharp: 228 / 321). 1540 N, the dry fire with the hardest cushion; simulated, three densities. Ordinary shot 1015 N: tension 157 MPa at most, u 0.59 on 264 (one density).
- **The finer mesh showed a new spot:** the pin's end edge presses into the wall, 204 / 215 / 241 MPa, u 0.87 and rising. Rounding the pin's end R0.3 alone: 193 / 243, u 0.88, rising.
- **Shape change: holes 4.6 deep, pins 13.6 long, ends rounded R0.3 to R0.5.** Worst pin (R0.3, straight side 0.2 short), 1540 N: pin's end 198 MPa, u 0.72; mouth 213, u 0.77; floor 166; tension 218 (simulated, **one density**). 0.79 mm of metal left at the flank.
- **Why it isn't closed:** under a hard edge the elastic peak climbs with every finer mesh; a hand estimate puts it past yield in a strip of hundredths of a mm. Only a solve with yielding says if metal flows in a shot. It was queued on Winder and had not started.
- Today's part is over yield at the foot in an ordinary shot: 415 MPa of 276 (simulated, two densities). Nothing is in the CAD. Picture: `docs/retainer_flat/old_new.png`.


### Old next steps
Four solves; the first three are on Winder and need no waiting script, they land in `C:/PX2work/fe_cache/<key>`. Check for a finished `.frd` before anything else; never relaunch them.
| What (final shape, worst pin unless noted) | Key | How to read |
|---|---|---|
| Yielding allowed, one dry fire 1540 N | d94debd3a26d4b3d | `python -m docs.retainer_flat.cycle read1 KEY` |
| Yielding, 1308 N (ordinary shot, hardest cushion): load, unload, load | 890a8b67dd8cbcf7 | `python -m docs.retainer_flat.cycle read KEY` |
| Elastic, coarser mesh, 1540 N | 9ed5a07dcfef4d7d | `python -m docs.retainer_flat.run_post raw SPEC KEY`, SPEC = the 310b142c row's in `post_results.json` with `end=0.2` |
| Pin as drawn, 1540 N, elastic (set aside in the queue, optional) | 48024bc9b5b63bc4 | same, SPEC with `pe=6.8` |

1. Judge: metal flowing in the 1308 N shot? Report the largest permanent strain, how deep and long the strip is, what the second cycle adds, how much looser the pin gets, and stress at 0.2 and 0.4 mm on both elastic meshes against u 0.85.
2. The dry fire's second cycle: `cycle run d94debd3a26d4b3d`, only if metal flows there.
3. No flow in a shot and two meshes agreeing from 0.2 mm on: write it in the rows above, status ready. Flow in a shot: more shape first, else it is Gabriel's to accept.
4. Next shape lever (not solved): flange 5 mm thick instead of 4 lets the hole go about 1 mm deeper at the same 0.8 mm flank; cost: a taller stock, 1 mm less M5 thread in the lower post, the limb's height on the post to re-check. After that 7075 for the four posts (yield 460 instead of 276), which costs material.

## Shapes tried on the way (moved from the handoff, session 6)
Same loads and limits as the handoff; 1540 N unless a row says otherwise. "Same" follows the row above.

| Quantity | Today | New | u, new | Label | Case key |
|---|---|---|---|---|---|
| First depth, 4.3 with the R0.5 floor and a crisp 0.2 break on the pin: floor corner, von Mises / tension | - | 173, 193, 200 / 210, 221, 223 MPa (0.23, 0.13, 0.07 mm elements) | 0.73 / 0.84 on 264 | simulated, three densities, converged (+3.8 %, +0.9 %) | 284ae2f3, 2062300c, 5fefbbaf |
| Same: hole's mouth | - | 214, 216 MPa (0.38, 0.18 mm elements) | 0.78 | simulated, two densities, converged | 284ae2f3, 2062300c |
| Same: wall at the pin's crisp edge (**refused**) | - | 204, 215, 241 MPa | 0.87, rising | simulated, three densities, **not converged** | same three |
| Same depth, pin ends rounded R0.3 (**not enough**): wall at the pin's end | - | 193 / 243 MPa (0.26 / 0.13 mm elements); 193 / 185 at 0.2 mm from that edge, 155 / 145 at 0.4 mm | 0.88 | simulated, two densities, **not converged** at the edge; within 7 % from 0.2 mm on | 31575366, d132958d |
| First depth (4.3, crisp break), ordinary shot 1015 N: largest tension at the mouth / floor corner | - | 157 / 146 MPa | 0.59 / 0.55 on 264 | simulated, one density | 8fd01c50 |
| Same hole with a **sharp** floor corner (refused): floor von Mises / tension | - | 188 / 227; 228 / 321 MPa (0.36 / 0.22 mm elements) | 0.82, rising | simulated, two densities, **not converged** | b8d9f21d, 90ec232e |
| Same hole, pin with the shop's 0.8 mm taper: mouth | - | 228 / 227 MPa (0.28 / 0.15 mm elements) | 0.82 | simulated, two densities, converged | 510ba23e, dee1c576 |
| Same, where the taper starts | - | 196 / 243 MPa (0.42 / 0.19 mm) | 0.88 | simulated, two densities, **not converged**: taper refused | same |
| Loose hole on the tip side (wrong way round), 5.07 plain / 5.05 tapered | - | 238 / 248 MPa | 0.86 / 0.90 | simulated, one density | e97c2e78, 8e6428b2 |
| Slip, flat foot with today's three M3 | | 1.29 / 1.71 | over 1 | hand calculation | `slip.json` |

- Pins in their first place (n 1.2, 3.8 deep), now meshed at the peak: 220 MPa (0b5d19c2, 0.33 mm elements). Holes 4.8 deep: 212 MPa (dcef59f2), no better and too thin at the flank.
- 3 mm pins behind the post (the work ahead's pick) fail at the hole: 566 MPa on the coarse mesh, because a thin pin bends. 4 mm: 307. 5 mm: 231 (all three coarse at the peak, for comparison only). Back 2 mm thicker instead of 3: foot 260 MPa, u 0.94.
