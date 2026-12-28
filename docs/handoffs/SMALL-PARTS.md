# SMALL-PARTS: all four small changes hold; shapes, checks and edit scripts are ready for SMALL-EDITS-CAD

## Result (session 1, 2026-12-27)
Status: ready. No SolidWorks was opened (split of 12-27 19:00). **The scripts have never run**: they only pass the static check of `tools/cad_rehearse.py`.
- **Hold arm: goes in, as a plain M3x8 cap screw, head up, in a 6 x 6 tongue of the bracket;** the arm rests on its head. Nut 5.0 mm away over its real range. The M2 screw of the proposal can't be reached (the arm lies on its socket).
- **Sear: goes in.** Cheeks 0.3 thicker inside the roller's pocket only, pocket R3.8 to R4.05, its R0.75 round made again. Axle bore 265 to 227 MPa, u 0.78 to 0.67; highest spot unchanged, u 0.77 (simulated, 408 N, limit 338). Washers out.
- **Bush: goes in, slot across the offset**, not along it: along it, the lever's hub covers the slot at the set point.
- **Release block's pin holes 1.0 to 1.1: go in.**
- Six live files' SHA-256 (all but the assemblies) match the records the export of 12-25 stands on.
- **Riskiest step: `sear_edit.py`**, the two rounds that must take a new edge after the pads. If one refuses: close without saving, keep today's sear and washers, the other three still go in. Never leave the foot sharp (u 0.87).

Auditor first: `docs/cad/SMALL-PARTS/fe_stop_A.json` against `fe_stop_sharp_foot.json` and `docs/fe/sear_stop/rounds.json`; `shapes.py`.
Picture: `docs/cad/SMALL-PARTS/old_vs_new.png`.

## Numbers
All in `docs/cad/SMALL-PARTS/`. Fatigue limit 338 MPa at 408 N, 460 MPa at 600 N; target u 0.85; 0.2 mm between moving outlines (guideline).

| Quantity | Old | New | Margin | Label | File |
|---|---|---|---|---|---|
| Sear, roller-axle bore, 408 N | 265 MPa, u 0.78 | 227, **u 0.67** | +21 % to target | simulated, two densities (note 1) | `fe_stop_A.json` |
| Sear, nose-dowel bore / nose-arm corner / face foot | u 0.77 / 0.76 / 0.71 | 0.77 / 0.76 / 0.71 | +10 % | simulated, two densities (note 1) | same |
| Sear, foot of the pocket (layer step) | 184 MPa, u 0.54 | 185, u 0.55 | +35 % | simulated, one density | same |
| Sear, axle bore, 600 N stop / latched | u 0.76 / 0.60 | 0.65 / 0.51 | +23 % | scaled from today's solves | `hand_calcs.json` |
| Sear pad to release block, drawn / whole swing | - | 0.44 / **0.40 mm** (0.30 with the trigger's rest 0.6 deg further back) | 0.10 | simulated, rigid | `sear_swing.json` holds 0.44 and 0.30; the 0.40 is `sear_swing.py`'s scan started at the drawn trigger rest (0 instead of -0.6 deg), rerun by the auditor |
| Sear pad to trigger halves / block's pin | - | 1.1 / 1.4 mm | | simulated, rigid | same |
| Roller's side play, total | 0.4 mm | 0.4 mm | same | from the CAD | |
| Pull, from the roller rubbing on 7075 | - | about +0.01 N, at most +0.7 N at 408 N | not a change of feel | hand, friction 0.15 assumed | (note 2) |
| Roller axle, 408 / 600 N | u 0.80 / 0.69 | 0.76 / 0.65 | +11 % | hand | (note 2) |
| Stop screw and tongue to the nut, 10 deg closed to 55 open | - | **5.0 mm** (0.14 only at 80 deg closed, which its stops prevent) | | simulated, rigid | `stop_screw_room.json` |
| ... to the sear / nut's sleeve / middle plates / Tensioner (fixed) | - | 2.7 / 1.8 / 1.8 / 0.33 mm | | simulated, rigid | same |
| ... to the carriage and string at the rear stop | - | 6 mm / about 9 mm | | simulated / from the CAD | |
| Spring on the stop | 22 N | 10 N, tongue 6 MPa of 193 | | hand | `hand_calcs.json` |
| Dry fire, string on top of the arm | 278 N | 128 N, tongue u 0.37 | | hand | same |
| Dry fire, string under the arm, 188 N on the screw | - | M3 u 0.75, tongue u 0.72 (M2x10: 1890 MPa of 640, bends) | the string stops 8 mm short in the 60 runs | hand, load assumed | same |
| Foot pushed down by hand | - | tongue bends at about 52 N | | hand | same |
| Foot height, 0.1 mm | 6 deg of turn | 11 deg | | geometry | same |
| Flat blade in the bush's slot, lever mounted, 34 to 42 deg | none fits | gap 0.22-0.54 mm (5 x 1.0 blade), 0.02-0.42 (6 x 1.1) | | simulated, rigid | `bush_blade.json` |
| Slot's walls, blade 6 / 5 wide | - | 87 / 193 MPa of 460 | | hand | `hand_calcs.json` |
| Trigger wall beside the pin hole | 0.40 mm, u 0.41 | 0.35, u 0.47 | +45 % | scaled from TRIG-CHEEK-REJUDGE | same |
| Volumes: arm / bracket / bush / sear, mm3 | 636.601 / 1222.882 / 102.168 / 959.171 | 624.681 / 1307.391 / 107.996 / 963.151 | | from the CAD | `shapes.json` |

Note 1: density A is the final shape; the finer density B is an earlier version whose pocket foot was still sharp. Away from that foot they agree within 2.1 %, as today's two densities do. Density B of the final shape waits in Winder's queue (key 8d7227aea9104b85): read it, don't launch it again. Nothing decided here hangs on it.
Note 2: from the work done ahead (`C:/PX2work/scratch/ahead/SMALL-PARTS/AHEAD.md`); only its order of size was checked here.

## Decisions
- 2026-12-27 Decided: M3x8 screw instead of the M2x10 of the work ahead: same room, u 0.75 instead of bending if a string ever hits it, and it is in his kit.
- 2026-12-27 Decided: tongue part y -2 to 4, hole 1.0 off the arm's middle, 6.5 ahead of the pivot. A centred tongue ran 0.5 into the ear's bend zone and would warp in the bend.
- 2026-12-27 Decided: arm tail 5.0 to 3.0, one dimension. The 2.2 of the work ahead leaves no room for the R1.1 round behind the pivot (2.7 needed).
- 2026-12-27 Decided: the pads are two new features, not a change of `Cheek-Extrude`: that one carries the cheek everywhere, and the nut (3.31 half wide) runs between the cheeks higher up.
- 2026-12-27 Decided: bush slot across the offset. It looks the same half turned, so he marks the thin-wall side (rear and down) with a dot.
- 2026-12-27 Corrected: BENCH-BODY's "set it with the arm lifted" doesn't work (a vertical key needs 80 deg, the spring would yield). The knurled head is turned from the free +y side with small pliers, a 0.15 strip under the foot, then one drop of threadlocker at the tongue.
- 2026-12-27 Proposed, not scripted: the bracket's three countersunk M3x8 become **M3x6**. The 8 long ones end 0.1 mm into the inner plates' top edge and near the sear spring; 6 long leaves 3.5 mm of thread in the 7075 Tensioner, for a load of about 10 N.

## Next steps (for SMALL-EDITS-CAD)
1. Each script on a copy first, one at a time, in this order: `trigger_pin_edit.py`, `bush_edit.py`, `arm_edit.py`, `bracket_edit.py`, `sear_edit.py`, then `asm_edit.py` (assemblies: with `sw_run_script`, since `cad_rehearse.py` was only tried on parts). Each reads the part back first, stops if it isn't the one designed on, and checks volume, holes and errors at the end.
2. Arm and bracket go in together or not at all. `asm_edit.py` does both assemblies: if the sear stays out, call `handles(root)` only.
3. Where a script may stop: `bracket_edit.py`, if D2 (18.15) hangs on more than the front line; `sear_edit.py`, if the pocket's face or the 13 / 10 round edges differ. Nothing is saved then.
4. Print there, they can't exist before the run: `sketch_quality` table; `edit_test` on `Tongue_L@Sketch_Base`, `Slot_W@Sketch3`, `CheekPad_T@Roller pad +Y`; `patch_audit` (the two pads and `Cut-StopTap_M3` are the only new features).
5. After: `clearance` sear to release block 0.44, screw to sear, tongue to sleeve 1.8, nut at rest. The sear no longer matches its twin field until the next resync.
6. M3x6: copy `M3x8 Countersunk.SLDPRT` to `M3x6 Countersunk.SLDPRT`, length 8 to 6, in place of `M3x8 Countersunk-1/-4/-5` in A. Handles.
7. Lists, `docs/procurement/SHOPPING_LIST.md` by line, and the same ids in `shopping_list.csv`, `screws_from_kits.csv`, `tools_list.csv`:
   - 13-14, 141, 457 (P35): out; the sear is two milled 7075-T6 halves since SEAR-CAD.
   - 129, 539 (K21 washers): out. 214, 258, 537, 558 (F02 / K02 set screw): out. 319 (P18): out; 318 (P11): now two uses, no stop pin.
   - 540 (K03-K07): M3x8 6 to 7, total 18 to 19, "one is the hold arm's stop, in the bracket's tongue". 541 (K08): 13 to 10, plus a line M3x6 countersunk, 3 (or cut from M3x8).
   - 263, 321 (threadlocker): "the hold arm's stop screw". T04: M2 is for the bracket's ear, M3 also for its tongue.
8. `classification.json`: `"<date>_SMALL-EDITS-CAD.json": "not read yet: SMALL-EDITS-CAD change record (sear cheeks 0.3 thicker in the roller's pocket, bracket tongue with an M3 stop screw, plain hold arm, bush with one slot, 1.1 pin holes in the trigger halves): hashes before/after, volumes, clearances; no drift row comes from it"`.
9. At assembly: grease the roller's ends; it must turn freely with the halves screwed together.
