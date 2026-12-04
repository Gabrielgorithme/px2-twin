# CAD mass record 2026-12-04_TWIN-1C_cam (task TWIN-1C)

Read-only SolidWorks read of the drawn cam D after CAD-FIX (LeftCam `Fillet4` restored), 2026-12-04.
One file: `cam_mass_properties.json`, the CAD-01 `mass_properties.json` component entry format (frame B, mm, g,
inertia about the centre of mass, positive products) for `A. Cam-1/LeftCam-1` and `MirrorA. Cam-3/MirrorLeftCam-1`,
plus each part's own-frame values (`part_frame`) and the Load transform used to place them in frame B.

| | LeftCam | MirrorLeftCam |
|---|---|---|
| material (as set in the part) | 7075-T6 (SN), 2.81 g/cm3 | 7075-T6 (SN), 2.81 g/cm3 |
| volume | 6170.655 mm3 | 6170.647 mm3 |
| mass | 17.3395 g | 17.3395 g |
| CoM, part frame | (-6.4229, 1.3800, 0.7583) mm | (-6.4229, 1.3800, -0.7583) mm |
| I about the axle (part z through the origin) | 6556.90 g mm2 | 6556.89 g mm2 |
| radius of gyration about the axle | 19.446 mm | 19.446 mm |
| CoM in frame B, Load | (-58.822, 82.986, 24.076) mm | (-58.822, -82.986, 24.076) mm |

**How it was read.** PX2.SLDASM open, configuration Load active. For each part: `IModelDocExtension.CreateMassProperty2`
(IMassProperty2, system units) and the toolbox `part_check(d, rebuild=False, sketches=False)` (no rebuild errors,
one body, material); `GetMomentOfInertia(0)` (about the CoM) and `(1)` (about the part origin). The axle axis is the
part z axis through the origin: the Ø10.000 axle bore (concave full cylinder R5.0, axis (0,0,1), centre (0,0)).
The Load transform is the component's `Transform2` in the open assembly (frame B, p_B = p_part @ R + T; phi
174.609 deg, the CAD-A2 pick pose). No rebuild, no save, no configuration switch; no window opened or closed. Both
part documents were already marked modified in the session before the read (not by this task) and were left as they were.

**Provenance.** Masses, CoM and inertias are `assumed`: CAD volume x the SolidWorks database density. Nothing weighed.

**What reads it.** `data/twin/builds/p2_pick.json` `cam_mass_properties` -> `px2_twin.twin.build.cam_mass_overrides`
-> shot_dynamics moving-mass overrides. The file is deliberately not called `mass_properties.json`, so that
`shot_energy.masses.latest_cad_export()` (cad_export "auto", used by the engine and `p2_pick_strbal`) still reads the
CAD-01 pack `2026-11-30_v1`, which is untouched.
