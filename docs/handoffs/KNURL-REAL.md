# KNURL-REAL: both side woods show the round grooves the 2 mm ball leaves

## Result (session 1, 2027-01-01)
Status: ready. All numbers simulated geometry, read from the CAD.
- **`HandleWoodLeft` and `HandleWoodRight` are saved with round grooves:** 2 mm ball, 0.8 deep below the skin (0.79 to 0.81 measured in the model), same middle lines, pitch 4.4, round ends where a pass stops. 0 errors, 0 warnings, two bodies each as before.
- **Three shared values drive it:** `Ball_D`, `Depth`, `Pitch`. No imported body.
- **Cost:** a wood rebuilds in 3.0 to 3.1 s (1.1 before; line about 10 s). In the twin's mesher it goes from about 3 600 to 27 300 triangles; both woods add 13 % to the whole twin at the next resync. So no light configuration.
- `A. Handles` (both) and `PX2` (both configurations): 0 messages, no part moved. Against the tested backup only these two files changed.
- **Limits:** at Depth 0.9 or Ball_D 1.9 `Path_Border` shows a warning, the shape follows. Pitch 4.6 fails one end round (`Ends_Up25`); 4.2 to 4.5 work, with the sketch warning at 4.2 the old knurl also gave. Ball_D 2.2 failed two end rounds in an earlier version, not tried again.
- SolidWorks had two internal faults, both in my reading of triangles, after the save. Nothing lost.

Auditor first: `docs/cad/KNURL-REAL/CHANGE_LOG.md`, `knurl_round.py`, picture `docs/cards/KNURL-REAL_old_new.png`.

## Numbers
| Quantity | Old | New | Limit / target | Label | Source |
|---|---|---|---|---|---|
| Groove depth below the skin, normal to it, mm | 0.8 along y | 0.79 to 0.81 (165 places left, 174 right) | 0.8 | simulated, on copies made by the same script | this file |
| Groove width at the skin, mm | 1.5 | 1.96 | 1.96 | by geometry: 2 mm ball, 0.8 deep | spec |
| Rebuild, left / right, s | 1.14 / 1.15 | 3.0 / 3.1 | about 10 | measured on this PC | this file |
| Triangles, left / right | 3 588 / 3 632 | 27 352 / 27 290 | "grows a lot" | simulated, twin mesher 0.05 mm | `docs/cad/KNURL-REAL/check.json` |
| Whole twin today, triangles | 352 310 | about 399 700 after a resync | | simulated | same |
| File, kB, left / right | 980 / 975 | 3 513 / 3 551 | | measured | |
| Volume, left / right, mm3 | 5579.3 / 6382.3 | 5612.2 / 6415.5 | | simulated | `data/cad_snapshots/2027-01-01_KNURL-REAL.json` |

**Where the ball cannot keep the depth: nowhere on the knurl.** The skin leans at most about 34 degrees along or across a pass. One thing is not drawn: on the uphill wall the cutter's shank takes up to about 0.06 mm that the drawn round leaves (worked out by hand, not measured).
Pass `Up01`, 2 mm long in the border's top corner, has no rod: the other grooves already take all but 0.06 mm3 of it.

### sketch_quality (left copy; the right has the same sketches)
Every sketch: editable yes, agent standard yes. The whole part, both woods: the tool's default call says NO to both, only because it counts `Surface_Skin`, `Surface_BallPath`, `Curve_Border`, `Curve_Down` and `Curve_Up` as patches: helper surfaces and curves that remove nothing (before: editable yes, agent standard NO, for `Surface_Skin` and `Move_KnurlFloor`). Corrected by the auditor.
| Sketch | Editable | Agent standard |
|---|---|---|
| Sketch_PassBorder, Sketch_PassesDown, Sketch_PassesUp (kept; Pitch now follows the shared value) | yes | yes |

### Sizes changed and put back (on copies, by hand with the same steps as `edit_test`; volume change in mm3)
| Value | Tried | Left | Right | Errors | Came back |
|---|---|---|---|---|---|
| Pitch | 4.5 | +6.79 | +6.84 | 0 | yes |
| Pitch | 4.2 | +6.53 | +5.97 | 0, one old sketch warning | yes |
| Depth | 0.7 | +82.96 | +84.92 | 0 | yes |
| Depth | 0.9 | -59.01 | -59.68 | 0, `Path_Border` warning | yes |
| Ball_D | 1.9 | +23.12 | +24.14 | 0, `Path_Border` warning | yes |

### patch_audit
Right copy, features made on 2027-01-01: no "yes" row. Five "look" rows, `Surface_Skin`, `Surface_BallPath`, `Curve_Border`, `Curve_Down`, `Curve_Up`: surfaces and curves without volume, they correct nothing. The tool says 592 of its body comparisons failed, so its rows are a minimum. Left not run: same script.

## Decisions
- 2027-01-01 Decided: each pass is a rod swept along the ball centre's path, ends rounded, then cut; alternatives: sweep cuts with flat ends, rounds at the foot of the cuts; why: the only one that gives round ends everywhere and survives a change of size.
- 2027-01-01 Decided: depth is kept square to the skin, not along the cutter's axis; why: that is what a ball following the skin at one depth does.
- 2027-01-01 Decided: a pass's round tip stops on the line where the old pass ended, so the smooth rim stays as wide; alternative: the ball's centre stops there, 1 mm longer grooves.
- 2027-01-01 Decided: no light configuration; why: 3 s and +13 % triangles are under the spec's line.

## Next steps
None for this task. The twin shows the old knurl until the next CAD resync.
