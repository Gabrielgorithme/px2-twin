# TENS-TOPO: Fusion's tip B blended into the arm as one body; waits for Gabriel's yes on the shape

## Result (session 5, 2027-01-01)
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

## Numbers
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

## Decisions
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
- 2027-01-01 Decided (Gabriel): B as Fusion left it is kept, its sharp edges softened, blended into the arm; `swell` is dropped. A new study of the whole bar stays a live second route.
- 2027-01-01 Decided: the blend is drawn from functions, not repaired on B's mesh: one outline, one turned sweep, one spline underside. Patches on the mesh would keep its dents.
- 2027-01-01 Decided: arm top 0.7 mm higher outside the bolt holder (as on `tie` and B's own arm) and bridge 3.2 wide: the root came down from 0.91 to about 0.86 with them. This replaces "arm top flat at z 23".
- 2027-01-01 Decided: wings under the tip 4 to 5 mm thick instead of about 3: weight is no issue, calmer hollows.
- 2027-01-01 Decided: whole-bar study recommended as "most stiffness at 65 g", not least mass: least mass gave arms that sank 0.72 mm.
- 2027-01-01 Decided: the ring beside the knob's hole is 1.4 mm wider than B's each side (24.4 against 21.7 in all; nose 0.9 longer). Drawn 21.1 wide, the contact solve reads 488 MPa there, over the 460 yield. A lug's flanks carry the pull, the nose little, so the nose stays slim.
- 2027-01-01 Decided: stopped at root u 0.84 to 0.88. The steps left are smaller than the meshes' scatter; the rest waits for his yes on the shape.

## Next steps
1. Gabriel's yes on `docs/cards/TENS-TOPO_blend.png`, through the coordinator. Wishes: all shape numbers are `BLEND` in `blend.py` (`curve` the outline, `s1`, `s2` the sweep, `tongue`, `rim` the hollows, `edge` the lower edge, `t1` the arm's width at the root). A build takes about 10 s.
2. Route 2, if wanted: the coordinator runs `whole/README.md` in Fusion and reads the cost line first. A ring as slim as B's came out too weak at the hole: look there first in what Fusion returns.
3. After his yes: `judge contact blend_fine` (about 20 min on Winder); root under 0.85 on two fine meshes, read each twice because they scatter by 0.02 (coarse 0.04); then the final picture (today, optimised, machinable, mass and % of limit) and the comparison.
4. Variants tried and what they gave: `_log/TENS-TOPO.md`. Starting the ramp under the arm earlier makes the root worse.
5. `judge plain` cannot mesh this shape: its post brings back the old round D22 seat, which stands out past the nose. Use `ring` (sink) and `contact`.
6. Solves side by side: give each its own `judge.OUT`, they all write `judge.json`. The ringing solves queue one at a time, about 1.5 min each for a fine mesh.
