# CAM-DRYPROOF: the best 7075 cam sits right at yield in a dry fire, for 0.06 J and 1.9 g per cam; none reaches the 0.85 target

## Result (session 1, 2026-12-23)
Status: ready.
- Best 7075 shape (`d11`), dry fire at its own load (cable 3434 N, string 1706 N per side): u 0.99 / 1.01 on yield 460 MPa (two densities, simulated, linear). The surface node reads 463 MPa on the finer mesh, so **it does not pass u < 1 strictly**; the elastic-plastic solve on that mesh gives zero permanent strain. Today's cam: 1.43 (one density; 1.42 established). So it is at the limit with nothing to spare.
- What stops it is the string post's own neck (2.5 mm radius at the bottom of its groove). Only the frozen string track could change it. Everything else on d11 is at u 0.91 or lower.
- Price: 12.64 J -> 12.58 J upper; about 11.2 J best estimate for both (assumed losses), still over 11 J. Mass 17.7 -> 19.6 g per cam. The 190 gr shot gets easier too: u 0.51 on fatigue 338 MPa.
- All machinable by the cutter model (3-axis, his tools); nothing else in the bow would have to move.
- His CAD, the twin and every limit are unchanged. The accepted small mark stands until he picks.
Auditor first: `run_fe.py` load and mesh route, `fe.json` rows `d11_own_mid`, `d11_own_fine`, `d11_own_ep`; the 0.05 mm cutter graze in Decisions.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Today, dry fire 3481 N | 658 MPa, post foot | 460 yield | u 1.43 | simulated, one density | `docs/cam_dryproof/fe.json`; 38 places over 0.8 in `spots.md` |
| c1 (wider arm), 18.0 g | 1.23 | 460 | u 1.23 | simulated, one coarse density | `fe.json`, `curve.json` |
| m1 (arm + wall + rib), 18.9 g | 1.06 own load | 460 | u 1.06 | simulated, one coarse density | same |
| **d11 (all of it), 19.6 g, own load** | **454 mid, 463 MPa fine** | 460, target 0.85 | **u 0.99 / 1.01**, misses both by a hair / by 0.16 | simulated, two densities, 2.2 % apart |
| d11, elastic-plastic, own load | 0 % plastic strain | 0 | at the limit | simulated, one density (hardening 460 to 529 MPa at 5 %, assumed) | same |
| d11, hottest place off the post neck (-4.9, 14.4, beside the cable post) | 418 MPa | 460 | u 0.91 | simulated, two densities (0.92 / 0.91) | same |
| d11, 190 gr shot | 173 MPa | 338 fatigue | u 0.51 (margin 1.95; >= 1.3) | simulated, one density | `fe.json` |
| d11 on the nominal cord (EA 272) / the shot-speed factor at its high end | u about 0.93 / 1.06 | 460 | - | scaled by string force from `ea_load.json` | hand calculation |
| Bolt energy 190 gr, upper: today / c1 / m1 / d11 | 12.64 / 12.63 / 12.59 / 12.58 J | > 11 J | - | simulated, limb E 35, cord 222.5 kN | `price.json` |
| Same, best estimate | 11.2 for all four (-0.01 / -0.05 / -0.06 J) | > 11 J | about 0.2 J; range 10.2 to 11.7 before and after | assumed losses (TWIN-HONEST) | `curve.json` |
| Inertia about the axle, today / d11 | 6615 / 7033 g mm2 | - | +6 % | simulated | `shapes.json`, `price.json` |
| Cutter room today, head 6 / shank 2.9 | string post 0.09 / 0.15 mm; cable post -0.21 / -0.15 mm at the last 4.6 mm of one run-out | > 0 | - | geometry, head 3 mm thick assumed | `cutter.json` |
| Cutter room d11 | string post as today; cable post shank 1.70 mm, head grazes the new round by 0.05 mm | > 0 | - | geometry | `cutter.json` |
| Cords to new metal, d11 | string eye 0.195, cable run to hub 0.24 (as today), cable eye 0.29, free cable 0.73 mm | 0.2 guideline | met within precision | simulated, thickest cord | `clear.json` |

**What was added in d11** (part frame, nothing removed from either track): string post's arm widened on the pull side; plate between hub and cable post widened with a full-height wall on it; notch under the hub filled; unused arc of the hub's cable groove filled with an R2.5 round; the lightening window by the string's dead end 0.8 mm smaller.
**Machining:** outline mills, ball end mills (diameter 5 and 3 mm), r 0.7 foot, the same T-cutter grooves, same set-ups. One leg of the cable groove's run-out becomes a slot milled from the cable side.
**Room:** new metal stays inside z +-4.2 mm and 25 mm of the axle, where only the cords and the axle pass; the 0.4 mm to the limb clamps is unchanged.

**Levers on today's cam** (`spots.md`): post foot 1.43 -> wider arm; plate by the cable post 1.33, 1.21, 1.10 -> wider plate and wall; hub step 1.24, 1.19 -> rib; pocket 1.05 -> fill; rim 0.98 -> smaller window; string post groove 0.94 to 1.01 -> none, frozen track.

**Other routes**
- Steel pin in the string post: no. DRY-FIX solved it: a bonded 4 mm core lowers the post root 3.9 %, a whole steel post moves the peak to the joint, and the other places stay. Drill, press and bond on his mill.
- Ti-6Al-4V, today's shape: u about 0.74 (stress scaled, yield 828 MPa handbook minimum, assumed), but 28.0 g, 12.2 J upper and **10.8 J best estimate, under 11 J**: shown, not recommended. Not made on his mill without slow, risky passes with the small T-cutter.
- 7075 with a steel insert at the worst spot: no, by judgement. Six separate places are over yield, so one insert cures one of them, and its pocket and joint go where the plate is 1.2 mm thick.

Curve: `docs/cam_dryproof/curve.png`. Simple picture: `docs/cards/CAM-DRYPROOF.png`.

## Decisions
- 12-23 Decided: the best shape is d11, not lighter; alternatives c1 (1.23), m1 (1.06); the last 0.8 g brings it to yield and costs 0.01 J.
- 12-23 Decided: rib round R2.5 instead of R1.5 (d10); the finer mesh showed d10 at 1.01 there, d11 reads 0.83 to 0.88.
- 12-23 Decided: the groove cutter's 0.05 mm graze on that round is accepted for a study; it is a shallow scallop at machining precision, by hand calculation from the 0.13 mm the cutter model gives with R1.5 (the model's own -0.79 mm for d11 is a horizontal distance on an almost flat surface).
- 12-23 Decided: d11 uses d9's price and own load; mass differs by 0.04 g and inertia by 0.2 g mm2.
- 12-23 Decided: solves ran on this PC with at most 112 000 nodes (Winder reserved for Gabriel); refinement sits in balls on the hottest places, the rest is coarse.
- 12-23 Decided: one elastic-plastic run on d11 because its finer linear read is 1.01: no integration point reaches 460 MPa, so nothing yields; 463 MPa is the value extrapolated to the surface. The coarse rows of c1 and m1 can read low: d10 went 0.90 to 1.01 and d11's post neck 0.80 to 1.01 on refinement.
- 12-23 Decided: not modelled: fitting the string and cable eyes over the flanges, and the cords' path past brace (the timelines stop there).

Shapes are rebuilt with `python -m docs.cam_dryproof.shapes d11` (11 MB each, not committed).
