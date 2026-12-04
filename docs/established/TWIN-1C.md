# TWIN-1C: established (audit round 1 passed, 2026-12-04)

- Drawn cam D (LeftCam after CAD-FIX, 7075-T6): mass 17.3395 g, I about the axle 6556.9 g mm2, CoM (-6.423, 1.380) mm in the part frame; MirrorLeftCam agrees to 1e-6; assumed (CAD volume x database density); data/cad_exports/2026-12-04_TWIN-1C_cam/cam_mass_properties.json
- p2_pick on cam D: 154/250/400 gr 50.32/41.22/33.28 m/s, dry-fire nock 123.60 m/s, E_shot 15.068 J; simulated; docs/handoffs/TWIN-1C.md section 2
- p2_pick dry fire EA 300 peaks Tp/Ts/axle/clamp 862/1705/2231/1859 N; 154 gr 668/1322/1741/1450 N; simulated; docs/handoffs/TWIN-1C.md section 2

## Superseded: do not use any more

- TWIN-1B 'frozen cam -> cam D moves loads <= 3.4 %' (mass only, k kept) -> mass + inertia + CoM: dry-fire axle +3.94 %, clamp +4.75 %, Ts +2.85 %
- p2_pick shot on the frozen cam (19.168 g, 7710 g mm2: 154 gr 50.22 m/s, dry fire 122.97 m/s, axle 2146 N) -> cam D values above; the frozen-cam numbers live on as p2_pick_strbal (STR-03/BAL-04)
