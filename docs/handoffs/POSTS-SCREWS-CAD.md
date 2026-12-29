# POSTS-SCREWS-CAD: limb posts on pins, thicker front holder and fewer screws are in his CAD

## Result (session 1, 2026-12-29)
Status: ready.
- **Every planned change is in his files, saved one by one, 0 rebuild errors:** limb posts on two pins, riser holes and flat, front limb holder 6 mm with a taller cushion, bolt hold bracket with its ear along the whole side, M3 hinge, lower front pin in the body, middle arm with one screw fewer and a thicker neck. None stayed out.
- 26 files changed, 2 new, 185 keep their hash. The bow has 11 parts fewer.
- **Whole bow:** 0 errors in both configurations, no new clash; only front holders and cushions moved (2.0 and 2.3 mm, planned). That clash check ran before the last two small saves (0.19 mm3 off the middle arm; PX2 again); places and errors were read again after them.
- **Lever folded:** middle arm to outer arm plate 1.02 mm (1.53 before; stop limit 0.4).
- **Went wrong, repaired:** PX2's second save left the left cam turned by 85.5 degrees in Load. PX2 was taken from the backup and saved once on the new parts; no cam moves over eight changes of configuration.
- **Found on the copy:** the taller cushion's sharp base edge stood on the holder's new round. An R0.6 on the cushion fixes it.
- Nothing was solved again: strengths are the studies'. No SolidWorks crash.
- Lists and bench sheet follow the CAD. Pictures: `docs/cad/POSTS-SCREWS-CAD/pictures/`.

Auditor first: `docs/cad/POSTS-SCREWS-CAD/CHANGE_LOG.md`, "PX2's cams", then the middle arm's volume (321.6, the study said 290).

## Numbers
Read from the CAD ("simulated"), files in `docs/cad/POSTS-SCREWS-CAD/`.
| Quantity | Value | Limit / target | Margin | Source file |
|---|---|---|---|---|
| Rebuild errors, Preload / Load | 0 / 0 | 0 | - | `px2_compare.txt`, snapshot |
| Parts, Preload / Load | 231 -> 220 / 233 -> 222 | - | - | same |
| Upper / lower post | 6341.7 mm3, 17.1 g / 6771.3 mm3, 18.3 g | computed 6339.9 / 6769.5 | +1.8: his crown's R0.6 ends kept whole | `real_runs.jsonl` |
| Riser half | 34400.6 mm3 | computed 34400.9 | -0.3 | same |
| Front holder | 2816.0 mm3 | 2816.0 | 0 | same |
| Bracket | 1453.1 mm3 | 1453.1 | 0 | same |
| Middle arm, neck's added metal | 321.6 mm3 | outline area x thickness 319 | 0.9 % | `midarm_edit.py` |
| Folded gap, middle arm to outer plate | 1.02 mm | 0.4 | 0.62 | `CHANGE_LOG.md`; `swing.json` (coarser layers) 1.08 |
| Front holder to limb / posts, at rest | 5.62 / 6.00 mm | no touch | - | `CHANGE_LOG.md` |
| Cushion to post / riser | 4.15 / 3.4 mm | no touch | - | same |
| Spring to hinge screw, as drawn | 0.15 mm | no touch | 0.15 | `real_runs.jsonl` |

Sketch quality, edit tests and patch audit of every part: `TABLES.md`; what its "no" rows mean: `CHANGE_LOG.md`, last section.

| Edit test, three of the named sizes | Old -> tried | Errors | Came back |
|---|---|---|---|
| `Post_R@Sketch2` (post) | 4.85 -> 4.95 | 0 | yes |
| `Plate_T@Boss-Extrude1` (front holder) | 6.0 -> 6.2 | 0 | yes |
| `LowEar_Z@Sketch_EarBend` (bracket) | 9.0 -> 9.2 | 0 | yes |

| My sketches | Fully defined | Editable | Agent standard |
|---|---|---|---|
| Sketch_PinHoles, Sketch_FlatEdge, Sketch_PostPins, Sketch_PocketFlat, Sketch_Csk, Sketch_Pin | yes | yes | yes |

| `patch_audit`, "yes" rows of mine | Why it stays |
|---|---|
| Cut-PostPins, Chamfer_PostPins (riser) | real operations: two reamed holes and their mouths |

## Decisions
- 2026-12-28 Decided: riser's flat as one added feature (coordinator); alternative his Sketch2; why: that outline isn't fully defined and the web hangs on it.
- 2026-12-28 Decided: the big hole under the post shrinks in Sketch5, not Sketch2; why: Sketch2's circle turns the whole front outline by 2 mm.
- 2026-12-29 Decided: the cushion's base edge rounded 0.6; alternative leave 0.16 mm3 of overlap; why: it must lie flat in the holder. Printed part, no work more.
- 2026-12-29 Decided: the bracket's countersinks as a cone cut; alternative keep the edge chamfer; why: the chamfer stops where the head runs into the bend, 0.63 mm3 short per hole.
- 2026-12-29 Decided: the neck is judged on its outline, not on the study's 290 mm3; why: both arcs stand at the solved centres and the outline gives 319.
- 2026-12-29 Decided: the middle arm's edge break is drawn (R0.25), not only a note; SolidWorks takes it.
- 2026-12-29 Decided: two dead suppressed screw copies in A. Handles removed with the third screw.
- 2026-12-29 Decided: PX2 restored from the backup and saved once; alternatives turn the cam back, change the mate's flip; why: both were tried, neither held.

## Next steps
For CAD-RESYNC-BOW: changed parts are in `data/cad_snapshots/2026-12-29_POSTS-SCREWS-CAD.json`, STEPs in `docs/cad/POSTS-SCREWS-CAD/step/`. The twin still shows the old parts.
