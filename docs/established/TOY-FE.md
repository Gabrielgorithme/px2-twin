# TOY-FE: established (audit round 1 passed, 2026-12-20)

- The MidPlateV2 moving-field check list is kept per mesh set: main's in SliderBody_MidPlateV2/_check (px2_2026-12-17, 61,450 vertices), the 12-14 plate's in SliderBody_MidPlateV2/px2_2026-12-14/_check (58,838 vertices, simulated); /api/fe_check?mesh_set= picks it and returns 404 for a set with no list (px2_twin/api/server.py fe_check_file).
