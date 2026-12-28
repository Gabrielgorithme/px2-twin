# SMALL-EDITS-CAD: the four small changes are in the CAD

## Result (session 1, 2026-12-28)
Status: ready.
- **In his CAD, saved one by one, 0 rebuild errors:** LEVER-RING, LEVER-MAGNET, SMALL-PARTS (all of it, the sear too), FRONT-SAFE's cushion and cam dot.
- **Whole bow:** PX2 reads 0 errors in Preload and Load. Only the intended parts are gone (8), new (4) or moved (lever pin 1.5 mm, mid arm's rear screw 5.73 mm).
- **Files:** 23 changed, 2 new, 218 with the same SHA-256. `PX2.SLDASM` itself was not saved. NutV2 untouched.
- **Full swing of the lever, old against new: no new contact, no gap smaller by more than 0.02 mm.** It ran on the rehearsal copy's shapes; his files have the same volumes, and the folded gaps were read again on them.
- **Sear:** its finer solve passes, highest u 0.765 (simulated, two densities), so it went in.
- No strength was solved here. The twin and the strength fields still show the old parts until the next resync.
- **Check first:** the two contacts in the swing that exist old and new alike (Numbers, last rows), and the sketch table's "no" rows.

Per part, with volumes: `docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md`. Record: `data/cad_snapshots/2026-12-28_SMALL-EDITS-CAD.json`.

## Numbers
All read from the CAD or computed on its nominal shapes ("simulated"), mm.

| Quantity | Value | Design | Source |
|---|---|---|---|
| Lever arm to mid arm, each side | 0.10 | 0.1 | `real_gaps` in the record |
| Magnet to magnet, folded | 2.40 (Load 2.39) | 2.39 | record |
| Magnet strip to mid arm, folded / over the swing | 1.87 / 1.875 | 1.65 | record, `swing.json` |
| Crank ring to the inner plates, folded | 1.03 | 1.05 | `swing.json`, 1 mm steps; same on the old plates |
| Arm to inner plate / outer plate, folded | 0.42 / 0.10 | - | record |
| Sear roller to each pad / sear to release block | 0.20 / 0.437 | 0.2 / 0.44 | `real_runs.jsonl` |
| Sear roller held, before / after the washers left | status 2 / 2 | same | `real_runs.jsonl`; its plane mate is on the sear, not on a washer |
| Sear pocket: flats / foot round | 17.71 mm2 twice / torus R3.30 | same | flats in `real_runs.jsonl`; `sear_edit.py` refuses to save unless the torus is 3.30 |
| Stop screw to nut / to sear; bracket to nut | 8.42 / 3.35; 7.75 | 5.0 over the nut's range | record, at rest |
| Highest sear stress, 408 N | u 0.765 (nose-dowel bore), 0.674 (roller axle bore) | 0.85 | `fe_stop.json`, key 8d7227aea9104b85 |
| Swing: mid arm on trigger halves at the rear stop | 0.02 mm2 in one layer, old and new | - | `swing.json`; depth not measured, CAD-GAB2C had 0.525 clear |
| Swing: hold arm on the carriage spacer | 19 mm2, old and new | by design | the carriage lifts this arm (BOLT-G); drawn at rest here |

Swing: 86 poses, 3 mm / 3 deg steps, cut at 62 heights. The folding handle is left out: cocking is done with it folded, 10.9 mm clear (HANDLE-CAD-ASM).

### Sketches (`sketch_quality`, on the copy; raw: `docs/cad/SMALL-EDITS-CAD/tables.json`)
| Sketch | Made here | Defined | Editable | Agent standard |
|---|---|---|---|---|
| Sketch_CrankRing, Sketch_CrankBore, Sketch_Strip, Sketch_Magnet, Sketch_StopTap, Sketch_Stud, Sketch_StringDot, Sketch Roller pad +Y | yes | yes | yes | yes |
| Sketch_LugPockets | no | yes | yes | yes |
| Sketch3 (bush), Sketch10 (mid arm), Sketch_Base, Sketch1 (cushion) | no | yes | yes | no: his default names |
| Sketch_EarHoles, Sketch_Profile (hold arm), Sketch8 (bar), Sketch7 (outer plate), Sketch1 (sear) | no | yes | **no**: older odd values or bare points | no |
| Sketch3 (PlateArm) | no | **no, as before** | not judged | not judged |

`Sketch Roller pad -Y` is fully defined, but the tool can't judge it (not an own 2D sketch).

| `edit_test`: named dimension | old -> tried | Volume | Came back |
|---|---|---|---|
| Ring_R@Sketch_CrankRing | 3.5 -> 3.4 | -1.67 | yes (1) |
| StripPocket_H / StripPocket_X@Sketch_LugPockets | 2.1 -> 2.2 / 3.45 -> 4.5 | -0.69 / 0 (it moves) | yes |
| MagnetPocket_Depth@Cut-Extrude1 | 2.2 -> 2.4 | -6.04 | yes |
| Tongue_L@Sketch_Base; Slot_W@Sketch3; Tail_L@Sketch_Profile | 6 -> 6.5; 1.2 -> 1.4; 3 -> 3.2 | +7.5; -0.34; +1.8 | yes |
| CheekPad_T@Roller pad +Y | 0.3 -> 0.25 | -1.08 | yes (1) |
| Head_R@Sketch_Stud; Dot_D@Sketch_StringDot | 2.2 -> 2.3; 4 -> 4.4 | +2.13; -1.52 | yes |

(1) The tool prints "not ok" only because Sketch3 / Sketch7 (arm) and Sketch3 (sear) are not fully defined; they weren't in the backup's files either.

`patch_audit` (features since 2026-12-28): none corrects an earlier one, except two "look" rows, `Roller pad +Y` and `-Y` on `Cheek-Extrude`. They stay separate on purpose: the nut runs between the cheeks higher up (SMALL-PARTS, Decisions). SolidWorks failed 1 comparison on the mid arm and 2 on the arm, so those two are a minimum.

## Decisions
- 2026-12-28 Decided: all four changes go in, none conflicts with another; proven on one copy first.
- 2026-12-28 Decided: PX2.SLDASM is not saved; alternative save it; why: it has no change of its own and reads 0 errors after its rebuild.
- 2026-12-28 Decided: the stud's sketch was drawn again right after its first save; why: three of its points hung on bare coordinates. Same volume, nothing moved.
- 2026-12-28 Decided: the bracket's countersunk M3x8 stay; the M3x6 was proposed, never scripted or tried. The 8 long ones end 0.1 mm into the inner plates' top edge (SMALL-PARTS).
- 2026-12-28 Decided: his older sketches that aren't editable or fully defined are left as they were; why: renaming and redrawing them is another job.
- 2026-12-28 Decided: M3x8 socket heads 6 -> 3 in the lists (one more for the hold arm, four fewer at the cushions).

## Next steps
None here. For the next resync: the sear, arms, plates, trigger halves, bush, hold arm, bracket, cushion and cams no longer match their twin meshes and fields.
Before four cushions are printed, print one and try the snap: its fit is only estimated (FRONT-SAFE).

Pictures, old against new, one per change: `docs/cad/LEVER-RING/old_new.png`, `docs/cad/LEVER-MAGNET/old_new.png`, `docs/cad/SMALL-PARTS/old_vs_new.png`, `docs/cad/FRONT-SAFE/cushion_old_new.png`, `docs/cad/FRONT-SAFE/cam_dot_old_new.png` (drawn from the designs the CAD now matches by volume; the trigger halves' 0.1 mm wider pin holes aren't pictured).
Lists: P53 magnets, P54 strip, P13 24 long, P18 / P35 / F02 / K02 / K21 out; `docs/mfg/MACHINING_NOTES.md`, last section.
