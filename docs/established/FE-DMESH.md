# FE-DMESH: established (audit round 1 passed, 2026-12-07)

- SliderBody_MidPlateV2#1 & MirrorSliderBody_MidPlateV2#1 px2.fe_dmesh v1.0 surface meshes: 39,768 full / 9,924 lite vertices, 79,584 / 19,896 triangles, 0 open edges, +0.0431 % area vs twin, longest full edge 1.982 mm, 0 % >10 mm (measured, docs/handoffs/FE-DMESH.md)
- MID-BR L1 display-mesh governing peak on SliderBody_MidPlateV2#1: 110.85 MPa (u = 0.2436, corner node on boundary surface at 0.000 mm in both lite and full) vs 108.03 MPa on coarse twin mesh (simulated, data/fe_fields/SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075.dmesh.vm.f16)
- Headless Chrome SwiftShader FE-DMESH gates: lite downloads 25.19 % of full bytes via 206 Range, sample-step ratio 1.056x (<=1.15x), vertex-probe max_abs_err 1.192e-7 at lite and full, 1 shared BufferGeometry across load cases, scaleTest15 (12 single + 3 multi-load) 0 uploads/compiles over 300 steady frames (measured, px2_twin/web/3d/ws_v/a/fe_check.js)
