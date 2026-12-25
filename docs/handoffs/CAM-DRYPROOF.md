# CAM-DRYPROOF: the best 7075 cam he can machine sits right at yield in a dry fire, for 0.06 J and 1.9 g per cam; none solved reaches the 0.85 target

## Result (session 1, rework 1, 2026-12-23)
Status: ready.
- Best 7075 shape (now `d12`; `d11` could not be cut as solved), dry fire at its own load (cable 3434 N, string 1706 N per side): u 0.99 / 1.01 on yield 460 MPa (two densities, simulated, linear). The surface reads 463 MPa on the finer mesh, so **it does not pass u < 1 strictly**; the elastic-plastic solve on that mesh gives zero permanent strain. Today's cam: 1.43 (one density; 1.42 established). At the limit, nothing to spare.
- What stops it on this shape is the string post's own neck (2.5 mm radius, bottom of the frozen groove). Everything else on d12 is at u 0.91 or lower, the new rib round included (0.91 on two densities).
- Price: 12.64 J -> 12.58 J upper; about 11.2 J best estimate for both (assumed losses), still over 11 J. Mass 17.7 -> 19.6 g per cam. The 190 gr shot gets easier too: u 0.51 on fatigue 338 MPa.
- Machinable by the cutter model: the groove cutter's head touches the new metal by 0.006 mm at most, in 3D on the solid (d11: 0.32 mm). Nothing else in the bow would have to move.
- A steel core glued in the string post would take the neck to u 0.78 if the bond were perfect, but the bond would have to carry about twice what glue holds: not counted.
- His CAD, the twin and every limit are unchanged. The accepted small mark stands until he picks.
Auditor first: `cutter.json` d12 `head_3D`; `fe.json` rows `d12_own_mid`, `_fine` (post neck), `_fine2` (rib round and plate), `_ep`, `d12core_own_fine`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Today, dry fire 3481 N | 658 MPa, post foot | 460 yield | u 1.43 | simulated, one density | `docs/cam_dryproof/fe.json`; 38 places over 0.8 in `spots.md` |
| c1 (wider arm), 18.0 g | 1.23 | 460 | u 1.23 | simulated, one coarse density | `fe.json`, `curve.json` |
| m1 (arm + wall + rib), 18.9 g | 1.06 own load | 460 | u 1.06 | simulated, one coarse density | same |
| **d12 (all of it), 19.6 g, own load** | **454 mid, 463 MPa fine** | 460, target 0.85 | **u 0.99 / 1.01**; misses the target by 0.16 | simulated, two densities, 2.1 % apart | same |
| d12, elastic-plastic, own load | 0 % plastic strain | 0 | at the limit | simulated, one density (hardening 460 to 529 MPa at 5 %, assumed) | same |
| d12, rib round (-4.3, 12.5) / plate by the cable post (-5.2, 14.3) | 420 / 413 MPa | 460 | u 0.91 / 0.90 | simulated, two densities (mid 0.912 / 0.895, fine 0.912 / 0.898) | same |
| d12 with a bonded 4 mm steel core: post neck / whole cam | 358 / 419 MPa | 460 | u 0.78 / 0.91 | simulated, one density, same balls as the plain fine mesh (1.01 / 0.91), perfect bond | `fe.json` d12core |
| Bond round that core, in the groove (z 0.6 to 3.6) | shear 43 mean, 83 MPa peak | about 25 (retaining compound, typical data sheet, assumed) | fails | simulated, one density | `core_bond.json` |
| d12, 190 gr shot | 172 MPa | 338 fatigue | u 0.51 (margin 1.96; >= 1.3) | simulated, one density | `fe.json` |
| d12 on the nominal cord (EA 272) / the shot-speed factor at its high end | u about 0.93 / 1.06 | 460 | - | scaled by string force from `ea_load.json` | hand calculation |
| Bolt energy 190 gr, upper: today / c1 / m1 / d12 | 12.64 / 12.63 / 12.59 / 12.58 J | > 11 J | - | simulated, limb E 35, cord 222.5 kN | `price.json` |
| Same, best estimate | 11.2 for all four (-0.01 / -0.05 / -0.06 J) | > 11 J | about 0.2 J; range 10.2 to 11.7 before and after | assumed losses (TWIN-HONEST) | `curve.json` |
| Inertia about the axle, today / d12 | 6615 / 7032 g mm2 | - | +6 % | simulated | `shapes.json`, `price.json` |
| Cutter room today, head 6 / shank 2.9 | string post 0.09 / 0.15 mm; cable post -0.21 / -0.15 mm at the last 4.6 mm of one run-out | > 0 | - | geometry, head 3 mm thick assumed | `cutter.json` |
| Cutter room d12 | string post as today (0.09 / 0.15 mm); cable post shank 2.00 mm, head 3D overlap 0.006 mm (d11 0.32; d9, m1 0.00) | 0.05 mm | - | geometry, from the solid | `cutter.json` (`head_3D`) |
| Cords to new metal, d12 | string eye 0.22, cable run to hub 0.24 (as today), cable eye 0.29, free cable 0.73 mm | 0.2 guideline | met | simulated, thickest cord | `clear.json` |

**What was added in d12** (part frame, nothing removed from either track): string post's arm widened on the pull side; plate between hub and cable post widened with a full-height wall on it; notch under the hub filled; unused arc of the hub's cable groove filled with an R2.0 round; the lightening window by the string's dead end 0.8 mm smaller.
**Machining:** outline mills, ball end mills (diameter 4 and 3 mm), r 0.7 foot, the same T-cutter grooves, same set-ups. One leg of the cable groove's run-out becomes a slot milled from the cable side.
**Room:** new metal stays inside z +-4.2 mm and 25 mm of the axle, where only the cords and the axle pass; the 0.4 mm to the limb clamps is unchanged.

**Levers on today's cam** (`spots.md`): post foot 1.43 -> wider arm; plate by the cable post 1.33, 1.21, 1.10 -> wider plate and wall; hub step 1.24, 1.19 -> rib; pocket 1.05 -> fill; rim 0.98 -> smaller window; string post groove 0.94 to 1.01 -> none on this shape, frozen track.

**Other routes**
- Steel pin in the string post (screened on d12, 4 mm core right through post and arm): **works only with a bond he cannot make**. Perfectly bonded, the neck falls from u 1.01 to 0.78 and the whole cam to 0.91 (then the rib round governs, so 0.85 is still missed). DRY-FIX's -3.9 % was the old foot, not this neck. To make: drill and ream 4 mm through on his mill, glue in a ground pin; +0.5 g per cam; 0.5 mm of aluminium left round it at the neck. The glue would see 43 MPa mean and 83 peak shear against about 25, and a press fit tight enough to replace it would overstress the 0.5 mm wall (judgement). Once the bond slips, the aluminium neck is a thin ring; that case was not solved.
- Ti-6Al-4V, today's shape: u about 0.74 (stress scaled, yield 828 MPa handbook minimum, assumed), but 28.0 g, 12.2 J upper and **10.8 J best estimate, under 11 J**: shown, not recommended. Not made on his mill without slow, risky passes with the small T-cutter.
- 7075 with a steel insert at the worst spot: no, by judgement. Six separate places are over yield, so one insert cures one of them, and its pocket and joint go where the plate is 1.2 mm thick.

Curve: `docs/cam_dryproof/curve.png`. Simple picture: `docs/cards/CAM-DRYPROOF.png`.

## Decisions
- 12-23 Decided: the best shape is d12, not lighter; alternatives c1 (1.23), m1 (1.06; its wall foot would also need d12's 0.2 mm trim for the string cutter); the last 0.8 g brings it to yield and costs 0.01 J.
- 12-23 Decided (rework): the rib tip stands 3.47 mm off the cutter's last axis position, with an R2.0 round, because d11's R2.5 round was cut 0.32 mm deep by the head; alternatives R1.5 (d10, u 1.01 there) and R2.5 further back (it would leave the round under the hub's lip, where no ball mill reaches). My 0.05 mm hand figure for d11 was wrong: the wall had not moved at the tip.
- 12-23 Decided: d12 uses d9's price and own load; mass differs by 0.05 g and inertia by 1.4 g mm2. The core's +0.5 g is not priced.
- 12-23 Decided: solves ran on this PC with at most 112 000 nodes (Winder reserved for Gabriel); refinement sits in balls on the hottest places. To stay under that, the finer density is two solves: one on the post neck, one on the rib round and plate.
- 12-23 Decided: one elastic-plastic run because the finer linear read is 1.01: no integration point reaches 460 MPa, so nothing yields; 463 MPa is the value extrapolated to the surface. The coarse rows of c1 and m1 can read low (the post neck went 0.80 to 1.01 on refinement); the curve and the card say so.
- 12-23 Decided: the steel core stays at one density, since the whole cam stays above u 0.90 with it.
- 12-23 Decided: not modelled: fitting the string and cable eyes over the flanges, and the cords' path past brace (the timelines stop there).

Shapes are rebuilt with `python -m docs.cam_dryproof.shapes d12` (11 MB each, not committed).
