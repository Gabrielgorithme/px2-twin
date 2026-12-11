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

# Session 2 (2026-12-11, 16:00–17:00): sketches defined, saddle trimmed, inserted in Load, gaps, sheet

Backup for this session (orchestrator): `OneDrive\PX2\_backups\PX2_backup_2026-12-11_BOLT-VANES_run2_round2.zip`.
Files saved: `Components\BoltFletch.SLDPRT` (twice), `Assemblies\PX2.SLDASM` (once, 16:2x). No other file saved, renamed
or deleted. STEP: `OneDrive\PX2\STEP\BoltFletch.step`, `STEP\Bolt_B250.step` (exported after the last save).

## BoltFletch sketches (all four fully defined, design-intent dimensions, by hand, no hang)

`sketch_define` was not used again (session 1's crash). Each sketch was dimensioned by API in seconds:

| sketch | relations | dimensions |
|---|---|---|
| `VanePlus60Sketch`, `VaneMinus60Sketch` | root and tip lines horizontal, trailing edge vertical | root line r 2.85 from the origin, trailing edge 29 from the origin, tip line r 10.5, tip chord 12, root line 34.95 (same set as `Vane0Sketch`) |
| `SaddleSketch` | both arcs centred on the origin, end lines horizontal | R3.15, R2.55, **end lines 1.0 above the origin** (both) |

The `D1 = 29 mm` / `D1 = 60 deg` that `sketch_describe` lists first in these sketches are the reference planes' own
dimensions (`VaneStationPlane`, `VanePlus60Plane` / `VaneMinus60Plane`), not sketch dimensions.

## Saddle trimmed flat 1.0 above the axis (was: half shell to the axis)

The swept check below found the half-shell saddle's edge faces (at axis height, |y| 2.55–3.15) passing **0.663 mm**
over the BoltGuide's zone B wall top (B z 25.31–25.34, 1.84 above the trough bottom, BOLT-G) for the last 45 mm of the
stroke. BOLT-WING had flagged it (≈ 0.66); the spec asks ≥ 1.5. `SaddleSketch`'s end lines were moved from the
horizontal through the axis to 1.0 above it (two "horizontal points" relations replaced by two 1.0 dimensions).
The vanes did not move. Result: volume 600.251 → **556.100 mm³**, 0.744 → **0.690 g** PLA; one body; vanes still fused
(lowest vane-root corner at z 1.079 > 1.0); body box y ±9.293, xi 29–65, z 1.0–10.5; `inventory_diff` clean. The two
flat faces are coplanar and become the print-bed face (better than before). The bore opening below is now 4.69 wide
(< Ø5): the saddle goes on over the bolt tip, not snapped over the shaft.

## Inserted in PX2 Load

`Bolt_B250-1` (configuration B250) and `BoltFletch-1`, top level, **fixed**, one transform for both (part X → B −y,
part Y → B +x pitched up 0.1743°, part Z → B +z pitched):

- origin (tang rear face on the axis) at **B (−181.635, 0, 25.5546)** = BOLT-G's axis (trough bottom line + 2.5 =
  25.5016) **+ 0.053**: on BOLT-G's line the rod overlapped the CAD BoltGuide trough by 10.49 mm³ (contact at
  x −12.8, the front of zone A). A bisection on the interference volume put the rest height at +0.0525…0.0528; 0.053
  was used, so the rod now rests on the trough with no overlap.
- **Suppressed in Preload** (the bolt is not seated at brace; the Preload world is B shifted −231.72 in x).

## Interference (Load, coincidence not counted)

| new part | against | volume mm³ | min distance mm | reading |
|---|---|---|---|---|
| Bolt_B250 | BoltHoldArm | **1.278** | 0 | **designed**: BOLT-G 3.1 puts the pad's lowest point 0.15 above the tang top with the arm on its stop, 1.0 ahead of the tang step, so the Ø5 shaft lifts the arm 0.35 (foot 1.54 N, BOLT-G established). The CAD arm sits on its stop. Not a clash |
| Bolt_B250 | BoltGuide | 0 | 0 (rests on it) | |
| Bolt_B250 | LoadPrimaryString_ext | 0 | 0.539 | |
| Bolt_B250 | NutV2 | 0 | 0.143 | |
| Bolt_B250 | MidPlateV2 (both), FrontLock, Tensioner | 0 | 1.866, 2.094, 20.9 | |
| BoltFletch | every part whose box comes within 1 mm (string, PlateArm ×2, limbs) | 0 | ≥ 7.127 | |

`ToolsCheckInterference2` also flags the string against both new parts, but the volume check finds none (the string
virtual part's own bodies); the volume check is the one recorded.

## The four gaps (BoltFletch, Load, final pose)

| gap | asked | CAD | where |
|---|---|---|---|
| BoltHoldArm | ≥ 2.0 | **2.133** (static; the arm is behind the vanes, so the stroke only opens it) | top vane trailing edge tip (−152.667, z 36.14) to the arm body front x −154.80, horizontal |
| NutV2 | ≥ 20 | **26.773** static; ≥ **21.5** to the nut's swept circle (r 13.44 about (−185.99, 16.0), BOLT-G) | nearest fletch point x −152.667, z 26.64 |
| string at the latch | ≥ 4.0 | **7.127** | LoadPrimaryString_ext (BOLT-WING's 4.36 was to the simulated string path) |
| BoltGuide | ≥ 1.5 | **1.716** minimum over the whole stroke (3.236 at the latch) | saddle flat edge over the zone B wall top, stroke 94–137 mm |

Sweep: the fletch translated along its axis from 0 to 175 mm in 5 mm steps (plus 92–96 and 138–142 by 1–2 mm),
minimum distance to every part whose box meets the swept box (20 parts); transform restored to < 1e-16 m. Per part
minimum: BoltGuide **1.716** (final pose, re-measured at 0 / 96 / 110 / 135 mm after SolidWorks crashed during the full final-pose sweep; the full sweep before the 0.053 rest correction gave 1.663 over 94–137 mm, the gap is vertical so it adds 0.053); from that full sweep: BoltHoldArm 2.133 (latch only), MidPlateV2 ×2 3.626, FrontLock 4.074, PlateSliderV3 ×2 4.344, IgliCoating 5.593, FrontSpacer ×2 6.012, OutPlateV2 ×2 7.093, string 7.095, PlateArm ×2 23.70, limbs 64.8. Table in `data/cad_snapshots/2026-12-11_BOLT-VANES_bolt_fletch.json`.

## Checks

- `part_check`: BoltFletch clean, 556.100 mm³, 0.690 g PLA, no under-defined sketch; Bolt_B250 clean, B154
  3241.025 mm³ / 9.107 g, B250 3460.936 / 15.328, B400 3189.974 / 25.041.
- `asm_check` PX2: Load and Preload, no What's Wrong, no mate error (the suppressed mates are the existing
  per-configuration sets).
- `nothing_moved` against the positions before the insertion: **Load nothing moved**; Preload 38 components by
  ≤ 2.6 µm / 4.9e-5 rad (SearNeedles, sliders, cam fasteners: the flexible A. Slider and free-spinning fasteners
  re-solving on the configuration switch; the subassembly files were not saved).
- Print-and-glue sheet: `docs/cad/BOLT-VANES/print_and_glue.svg` (from `print_sheet.py`).

**SolidWorks crash (about 16:50, second session).** During the read-only final-pose sweep (the fletch moved along its
axis in memory, nothing saved) SolidWorks hung on a crash window; the coordinator killed it at 16:55 and restarted it.
Everything above had been saved before (BoltFletch 16:1x, PX2 16:2x, STEP after). PX2 reopened from disk in Load with
both parts fixed at B (−181.635, 0, 25.5546), BoltFletch 556.1 mm³, no What's Wrong. The BoltGuide gap was then
re-measured at 0 / 96 / 110 / 135 mm of stroke: 3.236 / 1.716 / 1.716 / 1.716.
