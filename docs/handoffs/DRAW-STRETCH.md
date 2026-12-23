# DRAW-STRETCH: the strings' stretch takes 2.5 % off the draw force and 0.5 % off the bolt energy

## Result (session 1, 2026-12-23)
Status: ready.
- draw_force has a `stretch` option (`px2_twin/sims/draw_force/stretch.py`), off by default. Off, the output is byte-identical to main on 8 solves. EA 1e9 kN gives today's curve within 2e-6 N.
- With EA 170 kN at limb E 37: latched force 389.7 -> 379.8 N, latched energy 16.32 -> 16.02 J, limb strain at full draw 0.747 -> 0.732 % (with membrane). EA 145 to 195 gives 378.2 to 381.0 N. All simulated; EA assumed.
- No limit is crossed; every maximum gets more room. The brace is unchanged, because the lengths are taken as true at brace tension.
- The 190 gr bolt loses 0.05 to 0.07 J (13.25 -> 13.18 J at EA 222.5), and the lumped model's cable peak falls 1416 -> 1355 N.
- Proposal: on by default at EA 170, at the next rebuild that re-solves the build anyway, together with the shot start and the hand-over. The switch is not made here.
- To watch at the switch: the low end of the latched band goes 331 -> about 323 N, so the worst-tolerance trigger pull could go 10.4 -> about 10.1 N against his 10 N (scaled by hand).
- Auditor, check first: `eqs` and section 2b in `draw_force/sim.py`, and `_with_stretch` in the study (the shot's start).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Latched force, E 37, EA 170 (145-195) | 379.8 N (378.2-381.0), was 389.7 | 600 N | u 0.63, was 0.65 | simulated | docs/strings/DRAW-STRETCH/results.json |
| Rear stop force on the hooks | 415.3 N, was 426.6 | none | | simulated | same |
| Energy latched, limbs + strings | 16.02 J, was 16.32 | none | | simulated | same |
| Limb strain, full draw on the hooks, with membrane | 0.732 %, was 0.747 | 0.77 % | u 0.95, was 0.97 | simulated | same |
| Cocking peak strain, rear stop, with membrane | 0.751 %, was 0.766 | 0.81 % | u 0.93, was 0.95 | simulated | same |
| Highest hand force | 91.4 N, was 93.4 | 120 N | u 0.76, was 0.78 | simulated | same |
| Bolt energy 190 gr, EA 222.5 / 145 | 13.18 / 12.21 J, was 13.25 / 12.26 | > 11 J | +2.2 / +1.2 J | simulated, without BAL-11's extra losses | same |
| Page's E 35: latched force, energy | 359.9 N, 15.17 J, was 368.9 N, 15.45 J | | | simulated | same |

Steps: draw 0.5 against 0.25 mm, no difference; limb and cam steps refined twice, 0.0002 N; shot 0.5 against 0.25 us, under 0.04 N.
Tables, the curve to compare with a scale, and the proposal: `docs/strings/DRAW-STRETCH/README.md`.

## Decisions
- 2026-12-23 Decided: lengths are true at brace tension; alternatives no load (1.6 N lower) or a jig tension (can be given); why: STR-SIZE's build lengths are brace lengths (`core/string_model.py`).
- 2026-12-23 Decided: one EA for string and cable, as the shot model has; alternative each string's own strand count; why: the two differ by 0.1 N at the latch.
- 2026-12-23 Decided: the option's extra output is a subclass, not new fields; why: the default output stays byte-identical.
- 2026-12-23 Decided: the shot's effect is computed in the study only, `shot_dynamics` unchanged; why: the spec asks for the effect, and the shot start should switch together with the default.
- 2026-12-23 Decided: `U_J` of a point stays the limbs' energy and `stored_energy_J` is limbs + strings; why: `U_J` is documented and computed as the limbs' energy; the strings' part is in `string_stretch.energy_J`.
