# PlateMidarmV2 raw reads (CAD-03 session 3, 2026-12-01 14:44–14:45)

These were read from `OneDrive PX2/Components/PlateMidarmV2.SLDPRT`, with the part open alone and nothing edited. The part was in its pre-edit state (volume 9166.421 mm³). They are geometry read from the CAD, not measured. They are written down for CAD-15, which does the midarm stow fix. CAD_CHANGES_2026-12-01.md C3-5 explains them.

| File | What |
|---|---|
| `sketch1_pre.json` | `Sketch1`: constrained status (2 = under-defined), 33 segments, 60 relations and 13 dimensions. Coordinates are in sketch mm. Lines are `p` = [x1, y1, x2, y2]; arcs are `c`, `r` and `se`. `pid` holds the point IDs. Relation `type` is `swConstraintType_e` (5 vertical, 6 tangent, 7 parallel, 4 horizontal, 12 midpoint, 1 distance, 3 radius, 15 diameter, 2 angle). Entities are given by segment ID; a `?` is a point whose ID was not resolved. |
| `fillet7_pre.json` | `Fillet7`: R 1.5, tangent propagation, its 2 edges (part frame, mm) with their two adjacent faces (feature, surface type, plane or cylinder parameters), and the faces it creates. |
| `otherfeat_pre.json` | Edge lists of `Chamfer2` (1 edge, the top-edge line's z 0 edge), `Fillet5`, `Chamfer3`, `Fillet9` and `Fillet10`. |
| `prefs_orig.json` | SolidWorks user toggles before any edit: 9 automatic relations, 10 input dimension value, 11, 98, 100 and 101 over-defining dimensions, 520, 693. Restore them after an edit. |

Sketch to part frame (from the Chamfer2 edge): part x = −y_sketch, part y = x_sketch, z = extrusion.

Do not loop over every face of this body. That read crashed SolidWorks in this session (SLDEXITAPP 'quit unexpectedly', 14:46).
