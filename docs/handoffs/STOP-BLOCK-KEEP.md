# STOP-BLOCK-KEEP: the printed stop block now hooks round its steel bar and needs no glue

## Result (session 1, 2026-12-23)
Status: ready. Saved in his CAD: `Components/StopBlock98A.SLDPRT` only, the other 205 files are byte-identical.
- **A printed clip (wall 1.2 mm) goes round the bar's end at pin D and 2.5 mm back over the bar's back.** It is part of the block, 4.65 mm long, at the -y end.
- **Held in every direction by shape:** off the bar and along the bar one way by the hook; along the bar the other way by the spring spacer, 0.07 mm behind it;
  sideways by the -y plate (touching) and the spring's coil (0.33 mm).
- **Landing face unchanged** (same plane, 30.375 mm2, same place). **Stiffness +0.5 to +1.6 %** (limit 5 %), simulated, one density, small push.
- **Smallest gap to a moving part: 0.33 mm to the spring's coil, 1.53 mm to the sear, 1.65 mm to the trigger** (spec: 0.3).
- **The tight spot: 0.066 mm to the fixed printed spring spacer on pin D.** Both stand still, but a print that comes out fat will touch it.
  It can't be wider with a 1.2 mm wall: only 1.27 mm lies between the bar's corner and the spacer.
- 0 rebuild errors, sketches fully defined. Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_STOP-BLOCK-KEEP_run2.zip`.
- `cad_sync` refuses the read, for this block (+32 % mass, expected) and 16 other parts this task did not touch (Next steps).

Picture, old against new: `docs/cards/STOP-BLOCK-KEEP_done.png`. Auditor first: `docs/cad/STOP-BLOCK-KEEP/CHANGE_LOG.md`, `sw_check.json`, `room.json`.

## Numbers
Files in `docs/cad/STOP-BLOCK-KEEP/`. Room for a clip, step 1 of the spec, is measured from the bar:

| Side of the bar | Free room, mm | A 1.2 mm wall fits? | Label |
|---|---|---|---|
| End near the sear | 0.91 to the sear at 10 deg open (`docs/cad/SEAR-BACKER.md`) | no (1.5 needed) | measured in CAD |
| Behind, y +2.6 to -0.5 | 0.34 to the spring's coil (SEAR-MARGIN) | no | simulated 2D |
| Behind and round the pin D end, y -0.85 to -5.5 | 1.27 to the fixed spacer; trigger 2.8 or more | **yes, used** | measured in CAD; trigger = clip gap + 1.2 |

| Gap of the clip, mm | Least | Where | Limit | Label | File |
|---|---|---|---|---|---|
| SearSpring's coil | 0.325 | along y, always | 0.3 | measured in CAD | `sw_check.json` |
| Sear | 1.53 | 48.5 deg open, end of its room | 0.3 | simulated, rigid, 2D cuts | `room.json` |
| Trigger halves | 1.65 | safe stop, -1.1 deg; grows with the pull to 5.33 at 21.75 | 0.3 | measured in CAD | `sw_check.json` |
| SearSpringSpacerA (fixed) | 0.066 | the bar's back corner | none (fixed) | measured in CAD | `sw_check.json` |
| Pin D (fixed) | 1.07 | same corner | none (fixed) | measured in CAD | `sw_check.json` |

The whole block to the sear is as before the edit at -5, 0, 10, 20, 30 and 33 deg: 0.712, 0.900, 0.941, 1.200, 0.356, 0.042 mm (`docs/cad/SEAR-BACKER.md`).

| Block force at a 0.5 mm push | Old | New, hook free | New, hook held on the bar | Limit | Label |
|---|---|---|---|---|---|
| Face slides | 413 N | +0.9 % | +1.6 % | 5 % | simulated, one density, E 100 MPa assumed (ratios only) |
| Face gripped | 516 N | +0.5 % | +1.2 % | 5 % | same |

Limits of that check: linear, 0.5 mm. A 1.0 mm and a 1.4 mm large-displacement solve did not converge on the old block, so the ratio at the
real squeeze (about 35 % in a shot, simulated by SEAR-CAD) is not solved.

Jolt, by hand: the block weighs 0.20 g (98A at 1.2 g/cm3, assumed), so 2.0 N at 1000 g. The lip as a cantilever at the softest 98A (40 MPa) is about 5 N/mm:
it opens 0.4 mm at its tip and still covers 2.5 mm of the bar (assumed, hand).

## Decisions
- 2026-12-23 Decided: an open hook round the pin D end; alternatives a closed loop, a hook at the sear's end; why: 0.91 mm at the sear's end leaves no room for wall and gap.
- 2026-12-23 Decided: keep the spec's 1.2 mm wall and accept 0.066 mm to the fixed spacer; alternative a 1.07 mm wall there with 0.2 mm; why: the spec's wall is met, and
  a light touch between two still printed parts does no harm (shave the corner if it binds).
- 2026-12-23 Decided: draw the hook on the bar's nominal size, no squeeze; why: no print of this TPU has been measured.
- 2026-12-23 Decided: a second sketch and boss, not Sketch1; why: the clip is shorter than the block.
- 2026-12-23 Decided: rehearse on a copy on this PC; why: Winder's SolidWorks bridge did not answer.
- 2026-12-23 Decided: leave the build sheets alone; why: the spec's file list does not include them.

## Next steps
Coordinator:
1. `docs/trigger_hw/bench_sheet.md` section 2 step 5 and `docs/procurement/SHOPPING_LIST.md` P33 still ask for the drop of glue. New text: "slide the flat through the block's
   hook, block's end against the -y plate; no glue. Print it standing on its -y end (hook at the bottom). If the hook binds on spacer A, shave its outer corner."
2. Take the block into CAD-RESYNC-LAST: `data/cad_sync/pending/2026-12-23_stopblockkeep.pending.json`. Until then the twin draws the old block. No simulation input moved
   (landing face, place, bar).
