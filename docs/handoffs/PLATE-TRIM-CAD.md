# PLATE-TRIM-CAD: the middle plate no longer shows past the new handle

## Result (session 1, 2027-01-01)
Status: ready. Saved in his CAD: `Components/SliderBody_MidPlate2.SLDPRT` only; the other 261 files are byte-identical.
- **The triangle and the strip under the handle are gone.** The plate's rear outline now runs inside `HandleLeft`'s own lower edge: 0.5 mm under the handle, 0.19 to 0.66 mm along the curve. Nothing of it lies past the handle's outline (276 mm2 did).
- **His original sketch is corrected:** 12 features before, the same 12 after. The step's inside corner is R1.5. Forward of x -265 the outline is the same.
- **The corner and the empty hole had no job.** No screw, pin, mate or contact was on them. Both M4 screws and the riser, handle and bow-piece faces still touch as before.
- **Strength:** highest u on the plate 0.444 (0.446 before), at the nut pin; at the handle end 0.198 (0.189 before). Target 0.85, on fatigue 338 MPa. Simulated, one density.
- **Bow:** 0 rebuild errors, no warning, in PX2 Load and Preload, A. Slider, A. Handles and A. Riser, read from disk.
- **His 0.2 mm fillets on `StopBlock98A`:** part untouched, rebuilds clean, details below. They take 11 % of the landing face's area at first touch.

Picture: `docs/cards/PLATE-TRIM-CAD_before_after.png`. Auditor first: `docs/cad/PLATE-TRIM-CAD/CHANGE_LOG.md`, `neighbours.json`, `strength.json`.

## Numbers
Files in `docs/cad/PLATE-TRIM-CAD/`.

| Quantity | Before | After | Limit / target | Label | Source |
|---|---|---|---|---|---|
| Plate past the handle's side outline | 276 mm2 | 0 | 0 | measured in CAD | `gap.py` |
| Set-back from the handle's edge: straight; curve | - | 0.5; 0.19 to 0.66 mm | 0.3 to 0.5 asked | measured in CAD | `gap.py` |
| Volume; mass, each plate | 8125 mm3; 22.8 g | 7226 mm3; 20.3 g | - | simulated (CAD) | `CHANGE_LOG.md` |
| Latched, 600 N at the nut: nut pin hole | 151 MPa, u 0.446 | 150 MPa, u 0.444 | 0.85 | simulated, one density | `strength.json` |
| Same: M4 holes (held) | 36.6 MPa, u 0.108 | 37.3, u 0.110 | 0.85 | same | same |
| Cocking, rear stop: M4 holes (held) | 63.8 MPa, u 0.189 | 66.8, u 0.198 | 0.85 | same | same |
| Same: new lower edge, by the step | 20.7 MPa, u 0.061 | 35.3, u 0.104 | 0.85 | same | same |
| Plate height at the M4 screws, x -272.6 / -279.3 | 23.4 / 24.2 mm of metal | 21.5 / 21.5 | - | measured in CAD | `gap.py` outline |
| Nearest grip half (bone) to the plates, handle down | 0.31 / 0.26 mm | 0.57 / 0.55 | grows | measured in CAD | `neighbours.json` |

Loads as in FE-HANDLE, with two changes: held at the two M4 screws really there (it held four), and 600 N in place of 517 N. Each plate carries its whole side (assumed, upper bound). Allowable: 7075-T6 fatigue at 25 000 cycles, 338 MPa, assumed (`px2_twin/core/allowables.py`, lock row 24). Session 1 used the superseded 369.8 MPa, so its u were 9 % too low; the stresses are the same cached solves.
**Knock on the grip, by hand, not solved:** it goes from the bow piece into `HandleMiddle`, `HandleLeft` and `HandleRight` by the M6 screws, and on to the riser by the M4x18. The plates only add a strip of seat behind the bow piece: their rear faces went from about 24 to 20 mm long, 3 mm wide each, about 3 % of the whole seat (assumed areas).

### StopBlock98A (read only)
| Quantity | STOP-BLOCK-KEEP | Now | Label |
|---|---|---|---|
| Change | - | one fillet feature, 0.2 mm on 9 edges; volume 166.927 -> 166.667 mm3 | read from CAD |
| Landing face (same plane) | 30.375 mm2 | 27.135 mm2, both long edges rounded | measured in CAD |
| Sear's first touch; gap at rest | -33.4 deg; 0.900 mm | -33.4 deg; 0.900 mm | measured in CAD |
| Gap to spring coil; to spacer on pin D; to trigger | 0.325; 0.066; 1.84 mm | the same | measured in CAD |
| Hook on the steel bar | no overlap | two inside corners rounded 0.2 overlap the bar's square corners, 0.04 mm3 each | measured in CAD |

Does a fillet eat contact that counts? A little: 11 % less area at first touch. The rounds are 0.2 mm deep and the block is squeezed about 35 % in a shot (SEAR-CAD, simulated), so they should close early (judgement, not solved).
The hook's corners are soft print on a square bar; if it binds, break the bar's two corners with a file.

### Sketches
| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|
| Sketch_RearOutline (was Sketch5) | yes | 8 | 10 | 0 | 0 | 0 | yes | yes |
| Sketch_M4Holes (was Sketch8) | yes | 0 | 5 | 0 | 3 | 0 | yes | yes |

| `edit_test` | Change | mm3 | Errors | Came back |
|---|---|---|---|---|
| LowEdge_X@Sketch_RearOutline | 2.5 -> 2.7 | +17.47 | 0 | yes |
| LowCurve_R@Sketch_RearOutline | 37.85 -> 38.35 | -29.47 | 0 | yes |
| StepRound_R@Sketch_RearOutline | 1.5 -> 1.2 | -0.05 | 0 | yes |

`patch_audit`: 7 rows, the same features as before this task, none new (`Cut-Extrude2`, `Fillet1`, `Fillet2`, `Boss-Extrude2`, `Cut-Extrude4`, `Fillet3`, `Fillet6`; his own, left by CAD-SKETCH-SWEEP). `Boss-Extrude2` is the one whose sketch was corrected.

## Decisions
- 2027-01-01 Decided: one R37.85 arc for the handle's curve; alternative a copy of its spline; why: real arcs only. The handle's edge waves 0.2 mm about that arc, so the set-back is 0.19 to 0.66 mm, not an even 0.3 to 0.5.
- 2027-01-01 Decided: the rear face stays flush with the handle's rear face; why: the bow piece seats on it.
- 2027-01-01 Decided: a 45 degree step at x -265.9, just behind the outer plate's end; why: forward of x -265 must not change.
- 2027-01-01 Decided: no 0.5 soft edges added; why: every new edge sits inside the handle.
- 2027-01-01 Decided: the second empty M4 hole, (-299.3, 13.0), stays; why: hidden under the handle and not asked.
- 2027-01-01 Decided: PX2 and the sub-assemblies not saved; why: nothing in them changed. Against positions read before the edit, parts moved at most 0.006 mm in Preload and 0.002 in Load (free play and re-solving).

## Next steps
None here. The twin still draws the old corner until the next CAD resync.
Nut, accepted: Gabriel's own save at 10:21 (before this task) rewrote `NutV2.SLDPRT` with the same shape (53 of 53 faces, 0.0 mm apart); its new SHA-256 ec32d7f4... is in `run2/frozen_cad.json` (see `run2/lock/3_trigger.md`). This task did not save the nut.
