# BOLT-VANES CAD change log (2026-12-11, session 1: two new parts; SolidWorks crashed once)

Backup taken before the first edit by the orchestrator: `OneDrive\PX2\_backups\PX2_backup_2026-12-11_BOLT-VANES_run2.zip` (14:20).
No existing part or assembly was edited. Two **new** part files were created in `OneDrive\PX2\Components\`.

## New parts

Both parts use the same part frame, so one transform places both: origin on the bolt axis at the tang's rear face,
**+Y along the bolt to the tip, +Z up (tang height, top vane), +X = frame B −y** (the PX2 part template is Z-up:
Front plane = YZ, Top = XY, Right = XZ).

| Part | Features | Material | Volume mm³ / mass g | State |
|---|---|---|---|---|
| `Bolt_B250.SLDPRT` | `RodProfileSketch` + `Revolve-Rod` (Ø5, overall length D3, cone 10 by equation `D2 = D3 − 10`); `TangHeightSketch` + `Cut-TangHeight` (z ±2, 18 long); `TangPlanSketch` + `Cut-TangThickness` (2.5 wide, R1.25 full-round rear end, 18 long). Configurations **B250** 191.9 Ti-6Al-4V (STA, SS), **B154** 180.7 7075-T6 Plate (SS), **B400** 178.1 AISI 1045 cold drawn | per configuration | B154 3241.0 / 9.107; B250 3460.9 / 15.328; B400 3190.0 / 25.041 | saved 14:42:57; zero rebuild errors; all three sketches fully defined (`sketch_define`) |
| `BoltFletch.SLDPRT` | `VaneStationPlane` (29 from the rear face); `SaddleSketch` + `Boss-Saddle` (half tube bore 5.1, wall 0.6, 36 long, upper half); `Vane0Sketch` + `Boss-Vane0` on the Front plane; `BoltAxis`; `VanePlus60Plane` / `VaneMinus60Plane` (60° about the axis); `VanePlus60Sketch`/`VaneMinus60Sketch` + bosses. Vanes 0.8 mid-plane, trailing edge xi 29, tip chord 12 at r 10.5, leading edge on the line root chord 36 at r 2.5 (drawn from r 2.85, inside the saddle wall, so the vane fuses to it) | PLA black (3D printed), PX2 Materials | 600.25 / 0.744 (+0.06 g CA) | saved 14:45:30 with zero rebuild errors; **three of four sketches not yet fully defined** (`Vane0Sketch` done) |

Rod masses against the twin (rod = complete bolt − 0.871 g fletch): B154 9.107 vs 9.108, B250 15.328 vs 15.331 (SolidWorks Ti
4.429 g/cm³ vs 4.43), B400 25.041 vs 25.034 (178.1 rounded from 178.15). The CAD fletch is 0.067 g lighter than the twin's
0.871 g: the twin counts the full trapezoid from r 2.5 and the saddle separately (BOLT-WING's count), the solid counts
the overlap once. The twin's figure is kept: it is the heavier, BOLT-WING's number, and the difference is 0.4 % of B154.

Placement in Load (not done yet), from BOLT-G and BOLT-WING: rear face at x_B −181.635, axis z_B 25.502 at the rear face
(trough bottom 23.5543 + 0.003043 x + 2.5), axis pitched up 0.1743° (atan 0.003043), tang vertical, top vane up.
Part → frame B rotation (before the pitch): part X → B −y, part Y → B +x, part Z → B +z.

## What happened

1. `Bolt_B250` built, configured, `sketch_define` clean, saved.
2. `BoltFletch` built and saved (zero rebuild errors), closed and reopened, `sketch_define` started at about 14:46.
3. `sketch_define` ran for 17 minutes and then the COM call `EditSketch` failed with "The remote procedure call failed";
   at 15:04 there was **no SLDWORKS.exe process**. SolidWorks had crashed. The session also held three windows I did not
   open (`TopCylLimbRetainer`, `BottomCylLimbRetainer`, `CylLimbRetainerStock`, probably LIMB-ROOT's); any unsaved change
   in them is lost.
4. I did not restart SolidWorks. Gabriel restarted it; the coordinator told me to carry on. `BoltFletch` reopened clean
   (600.251 mm³, zero errors, not dirty). `sketch_define(d, sketches=["Vane0Sketch"])` then ran in seconds and fully
   defined it (root line r 2.85, TE 29, tip line r 10.5, tip chord 12, root line 34.95); saved 15:2x, closed.
   `SaddleSketch` and the two ±60° sketches stay under-defined: `sketch_describe` credits each with its plane's dimension
   (`29 mm : ?`, `60 deg : ?`), the likely cause of the hang. Not retried this session.

## Left to do (next CAD session)

- Open `BoltFletch`, fully define its four sketches (try `sketch_define(d, sketches=["SaddleSketch"])` one sketch per
  call to find which one hangs; the two on the angled planes are the suspects; dimension them by hand if needed:
  TE 29 from the origin, root line r 2.85, tip line r 10.5, tip chord 12, leading-edge angle 18.435° to the tip line).
- Insert both parts in `PX2` Load as fixed components at the transform above (B154/B400 by configuration).
- Interference against every part in Load; confirm BoltHoldArm ≥ 2.0, NutV2 ≥ 20, `LoadPrimaryString_ext` ≥ 4.0 at the
  latch, BoltGuide ≥ 1.5 (BOLT-WING: 2.17 / ≥ 27 / 4.36 / about 0.66 at the saddle edge vs the zone B wall top — note
  that 0.66 < 1.5: that last gap needs reading against the spec before it is called a failure).
- Print-and-glue sheet; STEP export; snapshot under `data/cad_snapshots/`.
