# TENS-TOPO: session log

## Tried on "open" in session 2 (simulated, one density, ringing, low edge u as solved / +-3 %)
| Change | g | u |
|---|---|---|
| none, drawn again | 59.9 | 0.96 / 0.97 |
| rear edge further back at the knob (t1 12.5) | 61.5 | 0.98 / 0.95 |
| tie 3.2 wide, not 2.5 | 60.2 | 0.93 / 0.91 |
| tie 3.8 wide | 60.4 | 0.90 / 0.96 |
| tie 3.2, rear round R12 | 60.0 | 0.97 / 0.92 |
| tie 3.2, arm a little wider (t2 7.0) | 60.4 | 0.92 / 0.92 |
| tie 3.2, window's root inwards (point 3 above) | 62.0 | 0.85 / 0.86 |
| the same, t2 7.7 | 62.2 | 0.86 / 0.87 |
| the same, t1 11.5 | 63.0 | 0.85 / 0.86 |

The spot is pulled along the arm's edge, mostly by the first ringing shape (604 Hz on "open", 644 in the last three rows). A rounded low edge (R1.0) could be drawn but the mesher failed on it: not judged. Most window positions between "open" and the last rows fail in the modeller ("0 pieces", "chamfer"): try geometry alone first, about 2 s each.
The ringing needs `scratch/settle` (shot_swing, shot_ring) in the worktree: copied from `C:/PX2work/wt2/w5/scratch/settle`.

## Handoff as of session 4 (shapes before the blend; `swell` was dropped by Gabriel)

TENS-TOPO: the cable bar with Fusion's tip B, redrawn with smooth curves; waits for Gabriel's yes on the shape

### Result (session 4, 2027-01-01)
Status: needs_human (the look). His CAD and the twin are unchanged.
- **Gabriel's pick, 12:40:** Fusion's 3-axis tip, "B, cleaned up", no bumps (spec, "Gabriel's pick of the tip"; that section is on main).
- **Drawn:** `swell` in `tie.py`, `result/Tensioner_swell.step`, picture `docs/cards/TENS-TOPO_tip_clean.png` beside B as Fusion left it.
- The tip's outline is one cubic curve between the arm's two straight edges: curvature is continuous by construction. No mesh was copied. Widest about 5 mm behind the knob's axis (26.9 mm across), nose 12.7 mm ahead with its tightest round 5.1 mm.
- Underside: one flat face at z 9 and one broad ruled flank up to z 15. Top: one sweep from z 19 to z 23, then flat to the mount. Window without the tooth.
- **Different from B:** nose 2.7 mm longer and fuller, sweep straight across the arm instead of hollowed round the knob, underside flat.
- Computed: 58.0 g (today 78.8, `tie` 64.3). No new face hidden from above and below; thinnest up and down 4.5 mm. Smallest gaps to the neighbours as on `tie`.
- **Strength: nothing solved on this shape.** Its arm is 0.7 mm lower than on `tie`, whose u is 0.85 with no margin, so expect the root to need metal.
- Auditor first: the strength figures below belong to the older shapes, none to `swell`.

### Numbers
All simulated on assumed loads, nothing tested. u of 460 MPa in a dry fire, of 338 in shots.

| Quantity | today | raw B | open | tie | slim (fallback) | Limit | Source in `docs/tens_topo/` |
|---|---|---|---|---|---|---|---|
| Mass, g (computed) | 78.8 | 40 | 59.9 | 64.3 | 65.1 | none | `fit.json`, `mill.json` |
| Ringing, root's low edge, u (coarse / fine) | - / 0.92 | not run | 0.95 / 0.95 | 0.85 / 0.84 | 0.79 / 0.87, not converged | 0.85 | `judge.json` ring |
| The same, frequencies +-3 % | 1.02 | not run | 0.96 / 0.93 | 0.95 / 0.93 | 0.89 / 1.02 | 1 | same |
| Ringing, next highest spot away from the seat, u | 0.81 | not run | 0.81 | 0.80 (the tie) | 0.75 | 0.85 | same |
| 30 shots, worst of the bar, u (coarse / fine), cable 0.5 deg down; worst with frequencies +-3 % | 0.66; 0.71 | not run | 0.73 / 0.69; 0.73 | 0.61 / 0.62; 0.63 | 0.70 / 0.79; 0.83 | 0.85 | `judge.json` shot |
| Contact solve, corner top, MPa | 322 | not run | 368 (u 0.80), one density | 351 (u 0.76), one density | 349 / 351 at the arm | 391 | `judge.json` contact |
| Contact solve, seat, element mean, MPa | 279 (one spot) | not run | 319 (u 0.69) | 297 (u 0.65) | 264 / 275 | 391 | same |
| Sink at the knob, 5050 N, plain pull, mm | 0.41 | 0.72 | 0.47 | 0.42 | 0.45 | none | `judge.json` plain, `fusion/judge.json` |
| The same, arm swinging down, mm | 0.53 | 1.04 | 0.63 | 0.56 | 0.57 | none | same |
| Thinnest metal, mm | 5.1 | about 1.7 (tie) | tie 2.5 x 4.95 | tie 2.5 x 4.5 | 5.1 | 2 | `mill.json`, `tie.py` |
| The tie's push, kN, and when it would buckle | - | - | not read | 1.7; 3.6 times that (hinged ends, 26 mm) | - | 1 | by hand from the plain solve |
| Smallest hollow corner, mm | - | - | 1.2 under the tie, 2.2 in the window | 1.5, 1.6 | 2.5 | 1.1 | `tie.py` |

- **The seat's edge in the ringing model.** The knob is glued on there, so z 19 is the glue's edge: 0.81 and 0.89 on two meshes of "tie", 0.91 and 0.84 on "open", 1.19 with a finer patch. It does not settle and is not counted; the contact solve judges the seat. Today's bar reads 0.69 there on the same model, so the new seats do carry more.
- **Room at the recess.** The side handle's nose ends at x -224.4 from y 12.5 outwards, 3 to 4 mm behind the arm's edge. His round R8 by the side screw stays, then opens to R11 with no corner. R14 to R17 takes metal from the root: u 1.04.
- **Underside there** cannot go lower than z 17.9 before y 12.5: an outer body plate lies 0.28 mm below (today 0.29). The arms rise 0.7 mm outside the bolt holder's foot instead.
- **Milling the tie** (advice, not tested): top side first, window and tie walls cut while solid stock is below; then the underside, the cut under the tie last, in thin passes, with a 0.7 mm pad under the tie's top. The window needs a 4 mm cutter on "open", 3 mm on "tie".

### The three not-round ends (ringing, one density, highest u anywhere away from the knob; spot: low rear edge of the arm's root, near (-218.5, 13.1, 17.5))
| End | g | u as solved | u, frequencies +-3 % |
|---|---|---|---|
| A, drop | 63.5 | 0.85 | 0.91 |
| B, cut corners | 61.8 | 0.88 | 0.89 |
| C, swept forward | 63.7 | 0.89 | 0.93 |
| B, tie 3.2 wide, rear edge 13 from the knob's axis | 64.6 | 0.84 | 0.85 |
| A, the same | 66.9 | 0.83 | 0.88 |
| C, rear edge 13, tie 3.8 | 67.6 | 0.94 | 0.90 |

Gaps as on "tie", every face reached from above and below (`fit.json`, `mill.json`, the first three rows). On A, B, C the knob's foot is fully supported. Moving the rear edge out helps A and B, not C. `judge.json` ring: `drop`, `facet`, `horn`, `facet_t13`, `drop_r3`, `horn_t13`.

### Decisions
- 2027-01-01 Decided (Gabriel, through the coordinator): outcome 02 with the thin tie and a smooth root; looks before weight. The 65 g bar without tie (`slim`) is dropped on looks and kept as fallback.
- 2027-01-01 Decided: two versions handed in; he asked for slim arms, and the one that holds 0.85 has visibly fuller ones. Coordinator shows both.
- 2027-01-01 Decided: Fusion was driven by the coordinator by screen; its cost window said 11 cloud credits, "Required: -. Available: unlimited". Settings in `fusion/settings.json`.
- 2027-01-01 Decided: the tie 4.5 to 4.95 mm tall, 2.5 mm wide: thin from above; 3.5 tall gave 0.94 to 0.96 on the fuller arms.
- 2027-01-01 Decided: his mount, side screw, top face, knob seats and the two nose holes unchanged. Visible edges that changed: arms, tie, window and nose get 1.0 mm breaks outside and 0.6 in the window; lower edge 1.05 x 0.73 as his.
- 2027-01-01 Noted: `slim` was begun from a shape search of our own while Fusion was still computing; the two versions of B were not.
- 2027-01-01 Decided (Gabriel, relayed by the coordinator): "Both tensioner option look pretty much the same to me, but I don't like the perfect roundness of the know attach point. Since the required strength isn't radially symmetrical have it done not round". Work on "open" stopped.
- 2027-01-01 Decided (Gabriel's pick through the coordinator): B, cut corners, over drop and swept; replaced within minutes by his wish for a new optimisation of the tips.
- 2027-01-01 Decided: tip study held 25 mm behind the knob, not 28: further back the slice runs into the thin bridge.
- 2027-01-01 Decided: the knob's tipping goes in as a force pair (foot, screw), not a moment: that is what the contact solve shows, and it loads the metal in front.
- 2027-01-01 Decided: one version of B, cleaned up; arm top flat at z 23 (no 0.7 mm rise), because the sweep and its bevel stay one clean line.
- 2027-01-01 Decided: bridge's front at x -201.4 and 3.0 mm wide, so that the window is 5.1 mm wide for a 4 mm cutter.

### Next steps
1. Gabriel's yes on `docs/cards/TENS-TOPO_tip_clean.png`, through the coordinator. Other wishes: the control points are `ENDS["swell"]` in `tie.py` (`curve` the outline, `low` the keel).
2. First `judge plain swell` (was queued behind other tasks' long solves; stopped unsolved, nothing in `judge.json`) against `tie`'s row. Add `swell` spots to `HOT` in `judge.py`; without them it uses `tie`'s.
3. Then ring, shot and contact at two densities. If the root is over 0.85: `up` 0.7 back (the top bevel then failed in the modeller with every sweep tried) or more width, `t1` and `t2`.
4. `fit`, `mill`, the final picture (today, `outcome_02`, machinable) and one on the bow; compare mass, u, sink at the knob, milling.
5. The modeller is touchy: `soft` 2.5 breaks the union, 3.0 works. A corner about 1 mm long under the front edge, near (-199, 16.4, 15.4), has no edge break yet.
6. Ringing needs `scratch/settle` (shot_swing, shot_ring), copied from `C:/PX2work/wt2/w5/scratch/settle`. Solves side by side: give each its own `judge.OUT`, they all write `judge.json`.

## Session 5, the blend: variants tried (ringing, one density; worst u as solved / with frequencies 3 % off, always the low rear edge of the arm's root)
Base: outline of B, t1 13, root round r1 6, top flat at z 23, bridge 2.5. Each row changes only what it names.

| Change | u | Note |
|---|---|---|
| base | 0.91 / 1.00 | |
| r1 4 | 0.97 / 1.00 | tighter hollow, worse |
| r1 4, t1 14 | 0.97 / 0.99 | |
| r1 3.5, steeper ramp | 1.12 / 1.16 | |
| r1 10 | 0.94 / 0.94 | |
| top 0.7 higher | 0.88 / 0.90 | |
| the same, bridge 3.2 | 0.91 / 0.87 | |
| the same, wings 1.6 thicker | 0.90 / 0.85 | |
| the same, outline 1 mm fuller | 0.87 / 0.89 | looks like `swell` again |
| top 0.7, bridge 3.2, wings thicker, r1 8, softer merge (`pw` 3) | 0.85 / 0.88 | taken |

Slow-pull stress at that spot is 246 to 276 MPa in all rows read: the rest is how the arm's 720 to 760 Hz fall against the cable's swings.
A first ringing run read 1.00 at (-222.6, 9.0, 15.9): a step of a few tenths where the new underside met his old one. Cured by carrying his own section and bevel into the arm.

### After the contact solve
| Shape | Beside the hole, element mean, MPa | Root, ringing, u as solved / 3 % off |
|---|---|---|
| about B's outline, 21.1 wide at the hole | 488 | 0.84 / 0.87 |
| 0.9 wider all round | not read in time | 0.87 / 0.87 |
| 1.6 wider all round | 367 | 0.86 / 0.92 |
| 1.8 beside the hole, 0.6 at the nose, r1 9.5 | 370 | 0.85 and 0.88 on two coarse meshes, fine 0.88 / 0.92 |
| the same, t1 14.2 (taken) | 367 | fine 0.84 / 0.90, meshed again 0.87 / 0.92 |
| the same, t1 14.2, r1 7.5 | - | fine 0.86 / 0.90 |
| the same, t1 15.2, r1 8 | - | fine 0.88 / 0.92 |

One geometry meshed twice differs by 0.02 (fine) to 0.04 (coarse), so the single coarse runs in the table above do not rank shapes closer than that.

## Handoff as of session 5 (the blend; dropped by Gabriel on 1 January)

TENS-TOPO: Fusion's tip B blended into the arm as one body; waits for Gabriel's yes on the shape

Result (session 5, 2027-01-01)
Status: needs_human (the look). His CAD and the twin are unchanged.
- **Route 1, the blend, is drawn:** `docs/tens_topo/blend.py`, `result/Tensioner_blend.step`, picture `docs/cards/TENS-TOPO_blend.png` (B from his CAD above, blend below; his two views and the bow).
- Ledge gone: one turned sweep (hollow R5, top R9) from 15.1 mm behind the knob's axis. Underside: one spline surface from mount to nose. Nothing copied from the mesh, reflection lines run evenly.
- **At about B's width the knob's hole is too weak:** the blend drawn 21.1 wide there (B 21.7) read 488 MPa in contact, yield 460. Raw B itself was not solved. Now 24.4 wide, 1.4 more than B each side: 367, u 0.80; one point 422.
- **Arm's root, ringing: u 0.88 coarse, 0.84 and 0.87 on two fine meshes of the same shape. About at the 0.85 target, not shown to be under it.** Frequencies 3 % off: 0.90 to 0.93. Holds; today's bar 0.92 and 1.02.
- 30 ordinary shots, two densities: u 0.50, 0.53 with frequencies off.
- Gaps (computed): bolt holder's screw 1.63, sear 1.18, plates 0.30, cable 0.53 mm; none smaller than today's.
- 57 g (today 78.8). Every new face reached from above or below; smallest hollow underneath R2.6.
- **Route 2 is ready:** bodies, loads, settings in `docs/tens_topo/whole/README.md`. Fusion not started.
- Simulated on assumed loads, nothing tested. Auditor first: `judge.json` ring `blend`, `blend_fine`, `blend_fine_again`; contact `blend`, `blend_on_B_outline`.

Numbers
All simulated on assumed loads unless named. u of 460 MPa in a dry fire, of 338 in shots. `tie` is the round-ended bar of this morning.

| Quantity | today | tie | blend | Limit | Source in `docs/tens_topo/` |
|---|---|---|---|---|---|
| Mass, g (computed) | 78.8 | 64.3 | 57 | none | `fit.json` |
| Ringing, root's low edge, u (coarse / fine) | - / 0.92 | 0.85 / 0.84 | 0.88 / 0.87 and 0.84 | 0.85 target | `judge.json` ring |
| The same, frequencies +-3 % | 1.02 | 0.95 / 0.93 | 0.93 / 0.92 and 0.90 | 1 | same |
| Ringing, root's top, u (coarse / fine) | 0.81 | - | 0.81 / 0.81 | 0.85 | same |
| Ringing, bridge, u | - | 0.80 | 0.75 / 0.74 | 0.85 | same |
| Ringing, seat's edge (glued model, not counted) | 0.69 | 0.81 / 0.89 | 0.83 / 0.82 | - | same |
| 30 shots, worst of the bar, u; frequencies +-3 % | 0.66; 0.71 | 0.62; 0.63 | 0.50 / 0.49; 0.53 / 0.53 | 0.85 | `judge.json` shot |
| Contact, beside the hole, element mean, MPa | 279 (one spot) | 297 | 367 (u 0.80), one density; 488 when drawn at about B's width | 391 | `judge.json` contact |
| Contact, root's top, MPa | 322 | 351 | 344 (u 0.75), one density | 391 | same |
| Knob's sink in the glued model, 5050 N level, mm | - | 0.38 | 0.36 | none | ring, `knob_z_per_kN` |
| Gap to the sear / bolt holder's screw, mm (computed) | 0.60 / 1.52 | 1.18 / 1.63 | 1.18 / 1.63 | 1.0 / 0.3 | `fit.json` |
| Gap to the body plates, mm (computed) | 0.23 | 0.28 | 0.30 | 0.3 | same |
| Thinnest up and down, mm (computed) | 5.1 | 4.5 | 4.5 (bridge) | 2 | `mill.json` |

- The 0.17 mm overlap with the two middle plates at the mount is today's bar's own (known), unchanged.
- The window is 4.0 mm wide with R1.8 corners: a 3 mm cutter, as on `tie`.
- Under the bridge's foot his flat and the new surface meet 0.06 mm apart: a faint line, hidden.

## Handoff as of session 9 (`tipb`, before the thin bridge came back)

Result (session 9, 2027-01-01)
Status: needs_human (his look at the shape). His CAD and the twin are unchanged. Everything simulated on assumed loads.
- **The shape:** `result/Tensioner_tipb.step` (his part's frame; `tipb_frame_B.step` for the 3D page), one closed solid, 50.2 g (today 78.8). Picture `docs/cards/TENS-TOPO_tipb.png`.
- **The tip is his:** taken from "Tip B Fusion" as it is in his CAD (`tip/cad_heights.npz`), not from the raw mesh: there the land and rib are one true flat. Top 93 %, underside 88 % within 0.3 mm of it (median 0.02). Changed: the edges he marked are round, the land's upright walls lean.
- **The arm behind it** is the optimiser's, held to run on from the tip's flanks, saddle and rib. Ours: straight rear edge, R11 round at the mount, front edge, 0.7 rise on top, smoothing.
- **Not strong enough yet.** Corner where the arm leaves the mount (x -217 to -220, y 11 to 14): 426 / 427 MPa below and 413 / 429 on top, on two densities, u 0.93 of yield 460, target 0.85 (today 421 / 403, same plain solve).
- **Not solved: the wall beside the knob's hole.** An earlier drawing at this width read 488 MPa in contact, over yield. Contact, ringing, shots: after his yes.
- **Softer than today's:** knob sinks 0.64 mm against 0.54.
- **Milling:** nothing hidden from above and below (0.00 mm2). Thinnest 1.8 mm, at the wing's rim as in Fusion's. 0.8 % of the underside has hollows under R1.5 (down to R1.0, foot of the land).
- **Room:** bolt holder 0.00 (it sits there), outer plates 0.16 mm (today 0.29: still to be opened to 0.3), screw M3x8 0.40 (today 1.52), sear 1.45, cable 0.53 as today. Over the cycle, simulated (`whole/gaps.json`).

Numbers
| Quantity | New | Today | Limit | Label | Source |
|---|---|---|---|---|---|
| Mass | 50.2 g | 78.8 g | none | computed | `smooth.py`, joined |
| Corner, elements 2.0 / 1.4 mm | 426 / 427 MPa | 421 / 403 | 391 (u 0.85), yield 460 | simulated, linear, two densities | `whole/verify.py` |
| Top of the same corner | 413 / 429 MPa | | 391 | same | same |
| Work of the three load cases, half bar | 3591 | 2547 N mm | none | simulated | same |
| Knob sinks, ring_down | 0.644 mm | 0.541 mm | none | simulated | same |
| `blend` (dropped on looks), same solve | 417 MPa | | | simulated, one density | same |
| Corner round 7 / 11 / 14 mm | 493 / 397 / 465 MPa | | | simulated, one density, edge 0.7 to 0.85, before the bevel | R14 runs into the handle's nose |
| Gentle ramp from the thin middle to the deep arm | 533 MPa (493 without) | | | simulated, one density | not kept |

How: `docs/tens_topo/whole/README.md`, last section. An optimiser run took 50 s (0.56 mm, graphics card).

## Session 11, 2 January 2027: the last check
- The fine contact solve begun in session 10 was stopped by the memory limit at half load (13.2 GB). `_wall` (fine at the knob only) and `_spot` (0.4 mm at the two places) replace it: highest element mean 390 and 414.5, after 369.6 coarse. Climbing 6 % a step, hence the tip model.
- Tip model, worst flank, MPa: approved 445 / 440 / 461; R1.2 397 (mesh not centred on it); R1.5 415 / 432 / 450; flare R6 x 2.5 403 / 416 / 417; hollows filled to 10.9 mm 436; wall 11.5 431; wall 13.0 398; `tie` 306; today 259 (283 at one node of the other flank).
- Ringing of the wider tips, corner's lower edge: 11.5 mm 0.883 / 0.895 (and 0.917 in the middle, cable half a degree down), 13 mm 0.961 coarse. They carry the redrawn arms' 0.17 mm too.
- A trial run with `keep=1` wrote over `result/Tensioner_bridge.step` for half a minute; restored from git (SHA-256 dbef42ce...). The solve then under way had read the right file before.
