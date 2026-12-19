# CAD-STALE: established (audit round 2 passed, 2026-12-19)

- Pad contact point B(-205.187, 2.248), on the CAD-D3 12-03 outline, is 1.023 mm outside the real TriggerLeft (split face z -5.25): the real edge lies 1.02 mm inside the old outline; measured from CAD 12-19; docs/cad/CAD-STALE/before_after.json
- Frame plates' top over the trigger (x -205..-185) is 25.38-25.40 mm (MidPlateV2 25.397, OutPlateV2/MidPlate2 25.379), not 23.0 mm; measured from CAD 12-19; docs/cad/CAD-STALE/before_after.json
- Sear roller is Ø7.0 mm at (-201.845, 0.646), not Ø6.0; measured from CAD 12-19; docs/cad/CAD-STALE/before_after.json

## Superseded: do not use any more

- CAD-D3 12-03 trigger outline (trig faces) -> trigL_faces_2026-12-19.json / trigR_faces_2026-12-19.json, loaded by hw_geom through data/cad_sync/derived.json
- 11-30 plate envelope top 23.0 mm -> trigger_zone_envelope_2026-12-19.json (25.4 mm)
- trigfix_spec 12-03 sear body + Ø6 roller -> sear_rest_2026-12-19.json (silhouette 123.55 mm², roller Ø7)
