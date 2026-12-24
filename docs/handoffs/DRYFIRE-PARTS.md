# DRYFIRE-PARTS: joint chosen; no Tensioner shape is both strong enough and fits yet

## Result (session 1, 2026-12-24)
Status: continue. **The acceptance is not met yet**: no solved Tensioner reaches u 0.85 (best 0.89 at the slot, 1.07 at the rear corner), and the draft pick, not solved in contact, **cuts into three neighbours**. No STEP for the CAD. `Simulated` on `assumed` loads, one density.
- **Knob joint chosen:** a stock shoulder screw, Ø8 x 12 with M6 thread, and a plain ring as knob; the thin lip is gone. Screw u 0.47 shoulder, 0.53 thread at 5050 N (it was 1.10). The knob still reads 717 MPa on its sharp bore edge; the draft has a 0.5 mm chamfer there, not solved.
- **Tensioner draft:** slot 8.1, nose R14, 4 mm thicker, rear corner R6 with metal under it. That corner reads u 0.75 (simplified linear model), but the shape overlaps the SafetyBolt by 0.1, OutPlateV2 by 0.53 and MidPlate2 by 0.3 mm. 3 mm thicker without that metal fits.
- **The normal shot at SHOT-CORD's 1520 N does not govern:** new screw u 0.41 at most by hand (today's 0.97), Tensioner 0.46, knob 0.64.
- **Clamp cap: leave it.** A rounded mouth reaches 0.15-0.20 %, not 0.1 %, and strains the slot face more (0.27-0.82 % at a node; he was told 0.20 %).
- Cable option, five-line break test and one way to lower the load: `docs/dryfire/parts/README.md` 5 and 6.
- **It shows at arm's length** (deeper arm, screw head 5.5 mm proud) and needs two bought screws: Gabriel sees it before his CAD.

Check first: README 2 (solved, not solved), then the shot's hand sums in README 1.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Slot edge, nose 14, +3 mm | 408 MPa at 5050 N | 391 (0.85), 460 yield | 0.89 | simulated, one density | `docs/dryfire/parts/tens.json` |
| Same, nose 13, +2 mm / nose 12, +0 | 437 / 558 MPa | 391 | 0.95 / 1.21 | simulated, one density | same |
| Rear corner in those three | 517 / 491 / 500 MPa | 391 | 1.12 / 1.07 / 1.09 | simulated, one density | same |
| Front edge kink, nose 14, +3 mm | 592 MPa | 391 | 1.29, rounded R8 in the pick | simulated, one density | same |
| Rear corner alone, CAD / pick | 483 / 345 MPa | 391 | 1.05 / 0.75 | simulated, linear, simplified load | `root.json` |
| Pick in contact, 5050 and 5350 N | - | 0.85 / 1.0 | **not solved** | - | - |
| Knob, over the groove / bore's sharp edge | 480 / 717 MPa | 391 | 1.04 / 1.56, before the chamfer | simulated, one density | `tens.json` |
| Screw 12.9, shoulder / thread core | 507 / 572 MPa | 1080 | 0.47 / 0.53 | simulated, one density | `tens.json` |
| Screw in the normal shot, 1520 N | ±53 MPa x 2 (notch) | ±256 | 0.41 | assumed, by hand | README 1 |
| Clamp cap mouth, now / R1 / R2 | 0.289 / 0.203 / 0.149 % | 0.1 % | not reached | simulated, one density (now: two) | `clamp.json` |
| Cable eye, 14 / 18 / 20 strands | u 1.06 / 0.91 / 0.85 | 0.85 | speed cost up to 0.25 m/s | simulated load, assumed strength | `strands.json` |
| Knob that gives at 4000 N | cable peak 4030 N, moves 0.63 mm | - | eye 0.84 | simulated | `slip.json` |
| Bolt energy, 190 gr | 14.4 J, unchanged | > 11 J | 1.31 | simulated | `strands.json` |
| Screw head to cable | 0.59 mm | touch | was 1.55 | simulated, mesh distance | `clear.json` |
| Draft against its neighbours | overlaps 0.1 / 0.53 / 0.3 mm | no touch | **does not fit** | simulated, mesh distance | `overlap.py`, README 2 |

CAD: the hashes of Tensioner b1686a72, CableKnob 46afc14e and LimbClamp d8b72cd8 match `docs/cad/DRYFIRE-GAINS/readback.json`.

## Decisions
- 2026-12-24 Decided: shoulder screw Ø8 / M6 and a plain knob; alternatives M8 countersunk, knob with a spigot, Ø6.5 / M5; why: stock part, nearly five times the bending section, the thin lip disappears.
- 2026-12-24 Decided: go on from nose R14 with an R8 front blend and rear corner R6 cut 0.5 into the block; alternatives nose 12-13; why: those stay further over 0.85. Depth still open, 3 to 4 mm.
- 2026-12-24 Decided: the rear corner needs metal under it, not only a larger radius; why: R6 alone got worse in the linear model (591 MPa). The drafted metal must be trimmed to clear the plates.
- 2026-12-24 Decided: clamp cap unchanged; alternatives mouth round R1 or R2, longer cap; why: 0.1 % not reached, the slot face gets worse, no room beside the cam.

## Next steps
1. Make the shape fit, in `geom.py`. Under the rear corner (`rear_corner`, `low` and `rcove`): nothing below the block's underside for y < 10.9 (the 0.3 mm overlap strip of the refill sticks out there), and today's R1.5 for x > -214.3. Wing: 3.4 mm deeper everywhere, or 4 mm with a 0.6 mm relief round the SafetyBolt at (-210 to -209, 16.4 to 17.3).
2. Check it: `geom.py` to STL, `python -m docs.dryfire.parts.overlap old.stl new.stl`, then the corner in `root.py` (30 s each, local).
3. Put it in `PICKED` (`tens.py`) and run `python -m docs.dryfire.parts.tens pick`. If every spot is at or under 391 MPa: `pick_fine` and `pick_5350` (under 460 MPa). `pick_wrap` loads the knob as a wrapped rope. Solves took 13-26 min each plus Winder's queue.
4. Slot edge still over: nose 14.5 with another front blend (R4 and R6 fail in the CAD kernel). Knob still over: `zt=23` (5 mm tall).
5. `post` in `tens.py` has no row for the wing's root at y 18-21, x < -214 (351-358 MPa in two solved shapes): read it too.
6. `export` (STEP), `clear`, README 2, 3, 7, then `python -m docs.dryfire.parts.picture old.stl new.stl` (works, not committed because it shows a shape that does not fit).

## Open for Gabriel
Nothing yet. Once a shape passes: "Are you okay for changing the cable mount (thicker arm, a thicker screw whose head stands 5.5 mm above the knob, two screws to buy), for the purpose of it not bending in a dry fire?"
