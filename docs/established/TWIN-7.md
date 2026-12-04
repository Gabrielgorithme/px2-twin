# TWIN-7: established (audit round 1 passed, 2026-12-04)

- The 3D viewer moves rigid parts by pose(u) o cad_pose^-1, exposed as PX2V.partMatrix(id); it matches cycle.place_rigid to 1.1e-13 mm (derived; px2_twin/web/3d/animate.js, test_animate.py)
- CAD limb (2026-11-15 export) free length 181.99 mm equals the contract limb length 182.00 mm; the drawn CAD limb is 5.3 mm from the sim's latched centreline and its tip is -25.0 deg against -21.0 deg simulated (derived; docs/handoffs/TWIN-7.md)
- Contract v1 on cad_baseline gives no cam, limb-tip, limb or string pose in samples 108-130 (latch, string beyond draw_force range) or in launch/after-shot; the viewer holds the last one, marked (derived from payload; docs/handoffs/TWIN-7.md)

## Superseded: do not use any more

- TWIN-PLAN section 7 TWIN-7: limb reference 'the sim centreline at the sample matching the CAD pose' -> the CAD limb's own centreline (no sample matches; docs/handoffs/TWIN-7.md Decisions 1)
