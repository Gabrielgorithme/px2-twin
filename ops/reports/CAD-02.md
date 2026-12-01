# CAD-02 As-built snapshot for the twin
Branch `task/CAD-02`, 7 commits, 2026-12-01. Read-only: no SolidWorks file was changed or saved. No file under `OneDrive\PX2` is newer than this task's backup zip. `python -m pytest -q`: 46 passed.

**PC event.** SolidWorks hung for 10 min at 100 % CPU on a read-only script (`cylinders()` helper over 16 components). I killed it with `taskkill` and restarted it; the event is logged. Every later call took under 15 s.

## Result
`data/cad_snapshots/2026-12-01_asbuilt.json` (75 kB). It is built by `data/cad_exports/tools/build_cad02.py` (deterministic, no SolidWorks needed) from the raw reads in `data/cad_exports/2026-12-01_CAD-02_raw/`. The builder exits 1 if a self-check fails: 18/18 pass. Change-log entry: `docs/cad/CAD_CHANGES_2026-12-01.md`.

Provenance: geometry read from the CAD, nothing measured. "Derived" values are computed from that geometry, with the method stated in the file. Material-card values are `assumed`. 0 values are `measured`.

| Headline | Value |
|---|---|
| Frame | Load world = B, landmark residual ≤ 0.0035 mm. Preload: x_B = x_P + 231.7239 |
| Load pose vs CAD-00 | identical (202 components, max 5e-6) |
| Linkage | R 86.4 (`D6@Sketch1@PlateArm`), L 125.4 (`D14@Sketch1@PlateMidarmV2`); geometry agrees to 1e-4. α stow 7.013°, tilt −55.109°, pitch 22.825, front pin C(20.000, 11.000), closer rod C(5.3225, 11.000) |
| Full draw (α 133.6°) | rear pin x **−180.794** (handoff −180.8), crank pin (−289.470, −56.568), front pin (−160.794, 17), closer rod (−175.472, 17) |
| Nut pivot | B(−185.9867, 16.0). The 1 mm discrepancy is a simulator configuration error (below) |
| Cam / string z | LeftCam z 23.279 Load / 23.400 Preload. Cause: `Parallel2` (0.1213 mm gap) vs `Coincident18` |
| Lever grip | ArmSpacer centroid B(−13.351, −4.186), **R 216.77**; ArmSpacer spans R 203.21–227.46; lever reach 227.462 |
| Materials as assigned | nut, sear, triggers 6061-T6; midarm 7075-T6 |

Things noticed and fixed or filed:
1. **The nut pivot discrepancy is resolved.** The CAD bore, its screw and all five plate holes are coaxial at z 16.0. The simulator's nut polygon lies on the CAD outline at the CAD position (mean 0.25 mm, max 0.61). Moved up 1 mm, the fit is worse (0.52 / 1.53). So the latch config put the pivot at the frame origin N(0,0) instead of at the bore N(0,−1). Filed to TRIG and CORE.
2. **The closer bushing cannot ride the straight slot as modelled.** `Parallel14` holds it vertical, 5.9 mm tall, so at full draw it cannot sit in the 4.2 mm slot at z 17. Filed to TRIG.
3. **The sear sits on a nut corner in the saved pose.** Gap 0.095 mm at the nut vertex B(−191.37, 16.93), radius 5.465 from the nut pivot. The parts are free, so this is not a latched result, but it matches the trigger-v1 failure pattern. Filed to TRIG.
4. **There is no nut stop in the CAD.** An empty Ø3 hole sits in MidPlate2 at B(−184.79, 19.82).
5. **API tessellation of spline edges is unreliable.** 22 of 102 spline edges had loose ends. None is on an exported latch face. The builder now checks loop closure, and those edges are excluded from the lever reach.
6. **The CAD-01 open item "Preload mate states" is closed.** The snapshot lists every PX2 mate as active or suppressed in both configurations.

## Acceptance
| # | Line | Result | Number | Command |
|---|---|---|---|---|
| 1 | Linkage, slots, pin paths, nut pivot, latch polygons, string anchors from the CAD, each with its source | **PASS**, with string anchors **partial** | See Result. Slot end caps Ø4.2 at −184.9697 / −17.7297 (z 6), −164.9697 (Out) / −179.6497 (Mid) (z 17). Pin paths: rear −183.5197…−19.1797; front straight from −163.5197, arc R 17.000 about (−15.2097, 0) over 104.000°. MidPlate slot loops are given as true lines and arcs. Latch polygons: nut, sear and both trigger halves, each as an outer loop of lines and arcs. Anchors: the string bodies give the string at the nut, x −183.643, and the secondary rear end, x −195.687. The anchor points inside the in-context sketches could not be read: the `ISketchLine` cast fails with "Member not found" | `python data/cad_exports/tools/build_cad02.py`; keys `linkage`, `slots`, `pin_paths`, `nut_pivot`, `latch_polygons`, `strings.anchors` |
| 2 | 1 mm nut pivot discrepancy resolved or explained | **PASS** (resolved: the CAD is right) | CAD z 16.0. Sim outline-to-CAD distance 0.252 / 0.605 mm as placed, 0.522 / 1.534 mm shifted 1 mm | key `nut_pivot.discrepancy_1mm` |
| 3 | CORE-1796070246 item 3 | **PASS**, 2 values partial and 1 not in the CAD, with reasons | 2x2 slider outer y end 14.5 (inner 10.5). 4.3x0 inner y end 3.2. PlateSliderV3 y 8.1…10.0, t 1.9. String seat: a 3 mm channel in C from (−2.656, 18.669) to (−3.025, 20.727); the handoff C(−2.8, 19.5) lies 0.005 mm off its axis. Nut stops: **not in the CAD** (no stop feature). Finger pad: **partial**; the trigger edge below the pivot spans R 17.86–23.61 and no feature marks the pad. Nut/sear contact radius 5.465 (saved pose, free parts). Limb width 25.0, card E 40 GPa (`assumed`). Load string length: primary 460.0–461.3, secondary 288.0–289.3 each | keys `y_extents`, `string_seat`, `nut_stop_angles`, `trigger_finger`, `nut_sear_contact`, `limb`, `strings` |
| 4 | Items 1 and 2: name what makes the offsets | **PASS** | Midarm: A. Arm `Coincident3` (plates face to face) plus `Distance1` = 0.55 mm to PlateArm-1. Face-to-face is as designed. The +0.5 offset reads as an error; 1.05 would centre the pair. Handles: HandleMiddle `D1@Boss-Extrude1` = 21.1 against a 21.0 body, with PX2 `Coincident5` on one side only, giving 0.05 mm. Reads as a modelling choice, not intent. No edit made | key `midarm_and_handles_offsets` |
| 5 | Full-draw pose as a third set of transforms, without saving | **PASS, with a caveat** | Transforms for 31 components (lever, midarm, carriage, front and rear sliders, closer bushings), from CAD geometry by rigid placement, **not a SolidWorks solve**. The rear pin lands at −180.794 against −180.8. The groups now move apart: lever −126.59°, midarm +25.10°, carriage +55.11°, front sliders −76.00°, rear sliders 0° (translation). Why not a solve: no Load mate drives the lever angle, so a temporary mate is needed (not an edit I make in a read-only task). Logged as a decision | key `full_draw_pose`; checks `fd_*` |
| 6 | CORE-1796080245: grip point and materials | **PASS** | Grip point = ArmSpacer centroid B(−13.351, −4.186), R 216.774 from the pivot (an assumption: no grip feature exists). ArmSpacer spans R 203.214–227.462. Materials as assigned: NutV2, Sear, TriggerLeft/Right 6061-T6 (SS); PlateMidarmV2/_M 7075-T6 (SN) | keys `lever_grip`, `materials` |
| 7 | STR-1796079948: z band, cam z, the mate behind the 0.12 mm | **PASS** | Load: cam z 23.279, string z 23.889–26.889. Preload: 23.400 and 24.000–27.000. Cause: `Parallel2` (Load, 0.1213 mm gap, z held by `Concentric19`) vs `Coincident18` (Preload, contact). Reads as an error in Load | key `cam_and_string_z` |
| 8 | "measured from CAD" replaced in 3 files, strings only, pytest green | **PASS** | 0 hits left. The positions json is identical with `provenance` removed (CRLF kept). 46 passed | `grep -n -i "measured from CAD" docs/cad/CAD-00_baseline_2026-11-30.md data/cad_snapshots/2026-11-30_CAD-00_positions.json ops/reports/CAD-00.md` prints nothing; commit 1912be1 |

## Assumptions
- **Grip point.** The hand acts at the ArmSpacer centroid (`assumed`; no CAD feature defines it). The bounds 203.21–227.46 are CAD.
- **Full draw** is α = 133.6° exactly (CAD_CHANGES_2026-11-29 §1). Pin-centre travel is the slot end cap ∓ 1.45 (handoff rule; it reproduces −183.52 and −19.18 to 2e-4).
- **Closer bushings.** At full draw they are translated only, because `Parallel14` is active. This is why the slot fit fails (finding 2).
- **String length bounds.** Volume/(πr²) and area/(2πr) bracket the centreline length. The sweep ends are not planar caps, so neither is exact.
- **Limb card.** E 40 GPa and 900 MPa are the "typical" values typed into the CAD material: `assumed`.
- **Landmark reference values** come from HANDOFF §2 (`assumed` constants, checked here).

## Alternatives considered
- **Full-draw pose: SolidWorks solve with a temporary lever mate, or offline placement.** I chose offline. It needs no mate edit, reproduces −180.8, and is deterministic. A SolidWorks-solved set can replace it in CAD-03 (decision logged).
- **String seat: the nearest hook arc or the channel axis.** I chose the channel. The two R1.5 quarter arcs make a 3 mm channel, and a single arc would have given a seat 0.84 mm off the handoff value for no physical reason.

## What I did not do or check
- **No interference check at full draw.** The pose was never put into SolidWorks.
- **String anchor points inside the in-context sketches were not read** (API cast failure). Only body extents, the 3D sketch line and lengths were.
- **Nut stop angles do not exist in the CAD** and are not invented. The finger pad is listed as candidate segments only.
- **No arc fit on spline edges.** The 11 PlateArm spline edges with loose ends were dropped, so if one of them bulged past the vertices the lever reach would be under-read. The farthest vertex is 227.462, the same as CORE's value.
- **The MidPlate slot loops contain 1 unreliable spline edge each, in the closer branch.** They are flagged `unreliable_spline_edges`.
- **I did not correct** any of the offsets, the `Parallel2` gap or the materials. That is CAD-03 or later, after SUP/TRIG-05.
- **No pytest reads the new snapshot.** The drift detector (CORE-01, not merged) will exit 3 on the new file until it is classified. Request CORE-1796084558.

## For the next lane
- **CORE.** Snapshot keys: `y_extents`, `string_seat.value_C` (on the channel), `lever_grip`, `materials`, `limb`, `strings`, `nut_pivot`, `nut_stop_angles.status = "not read"`. Add the file to `KNOWN_SNAPSHOTS`.
- **TRIG.** Nut pivot z 16.0. Check the latched nut/sear contact is not on the nut corner at R 5.465. Closer bushing orientation at full draw (`Parallel14`). There are no nut stops.
- **STR.** Use the Preload string z (24.0–27.0). The Load 0.12 mm drop is a mate error.
- **VIS / BAL.** `full_draw_pose.transforms` uses the same convention as CAD-01 `transforms.json` (`p_B = p·R + T`). Components not listed keep their Load transform.
- **CAD-03.** Candidate edits, for SUP to decide: `Distance1` 0.55 → 1.05 (A. Arm); `Parallel2` → coincident (PX2, Load); HandleMiddle 21.1 → 21.0 or a centred mate; ground a body part; closer bushing orientation.
- **Backup.** `OneDrive\PX2\_backups\PX2_backup_2026-12-01_CAD-02_SW.zip` (157 files, testzip None, sha256 0c6b1d17…543e).
