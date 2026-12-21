# ALLOWABLE-7075: old -> new tables

Written by `docs/allowable_7075/table.py` against commit a1533f89. Stresses simulated (or hand, as their row says) and unchanged; allowables assumed. u = stress / allowable.

## Every recorded u that crosses 0.85 or 1.0

| kind | what | stress MPa | u | crosses | shape |
|---|---|---|---|---|---|
| field, FE peak | Tensioner/dry_fire_2300N_ep_c_leg2 (FE peak, not on a twin vertex) | 470.1 | 0.935 -> 1.022 | over 1 | **old shape** (before his R3.5 fillet, 12-21); replaced by TENSIONER-FILLET-REJUDGE, dry-fire load by DRYFIRE-REJUDGE |
| effort row | cam_h1_boss_root, dry fire, string EA 270.2 kN | 394.0 | 0.783 -> 0.857 | over 0.85 |  |
| effort row | cam_h1_boss_root, dry fire, string EA 300.0 kN | 420.2 | 0.835 -> 0.913 | over 0.85 |  |
| effort row | cam_post_root, dry fire, string EA 300.0 kN | 404.6 | 0.804 -> 0.880 | over 0.85 |  |
| effort row | sear_stop_lug_408 at its 408 N reference | 292.4 | 0.791 -> 0.865 | over 0.85 |  |
| contact, TRIG-NOBLOCK | release block line contact at 600 N (shakedown) | 906.0 | 0.780 -> 0.853 | over 0.85 |  |
| verdict | e37_switch H3: Tensioner (TENS-ROOT2), N4 root at (c): peak vs Sy | 419.38 | 0.834 -> 0.912 | over 0.85 |  |
| verdict | e37_switch H6: cam H1 boss root, trial 13 (Gabriel's LeftCam): part max vs Sy (FE-1212, at Ts 1404 N = E35, old tip) | 399.68 | 0.795 -> 0.869 | over 0.85 |  |
| verdict | e37_switch D1: Tensioner T6 wing +2.5 mm at knob C (DRY-FIX): peak at EA 270 vs Sy | 482.76 | 0.960 -> 1.049 | over 1 | **old shape** (before his R3.5 fillet, 12-21); replaced by TENSIONER-FILLET-REJUDGE, dry-fire load by DRYFIRE-REJUDGE |
| verdict | e37_switch F2: cam H1 boss root, trial 13: 250 gr shot, 0 -> max | 290.28 | 0.809 -> 0.859 | over 0.85 |  |
| verdict | bolt_190 H2: Tensioner (TENS-ROOT2), wing at (c): peak vs Sy | 397.9 | 0.791 -> 0.865 | over 0.85 |  |
| verdict | bolt_190 F1: cam H1 boss root, trial 13: fatigue 25 000 cycles, 0 -> max | 352.8 | 0.983 -> 1.044 | over 1 | **old shape** (before the 12-20 floor end); replaced by the ramp rows of `docs/cam_floor/factors.md` |
| verdict | platefix: SliderBody_OutPlateV2 (+ mirror), front slot round rear end, cycle peak, E40 (old design case) | 300.6 | 0.840 -> 0.893 | over 0.85 |  |
| verdict | cam_floor floor_end, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | 0.966 -> 1.026 | over 1 | **old shape** (before the 12-20 floor end); replaced by the ramp rows of `docs/cam_floor/factors.md` |
| verdict | cam_floor floor_end, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | 0.810 -> 0.860 | over 0.85 |  |
| verdict | cam_floor floor_end, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | 0.843 -> 0.895 | over 0.85 |  |
| verdict | cam_floor zone_any, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | 0.966 -> 1.026 | over 1 | **old shape** (before the 12-20 floor end); replaced by the ramp rows of `docs/cam_floor/factors.md` |
| verdict | cam_floor part_max, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | 0.966 -> 1.026 | over 1 | **old shape** (before the 12-20 floor end); replaced by the ramp rows of `docs/cam_floor/factors.md` |

## Cam rows that had margin 1.3 and no longer do (ledger row 26)

- cam_h1_lobe, dry fire, string EA 270.2 kN: margin 1.38 -> 1.26
- cam_post_root, dry fire, string EA 270.2 kN: margin 1.33 -> 1.21
- cam_post_lug, dry fire, string EA 300.0 kN: margin 1.39 -> 1.27

## Effort rows (allowable only; u depends on the load of the moment)

| row | allowable old -> new | u changes by | active |
|---|---|---|---|
| cam_post_root | 503 -> 460 | x1.093 | yes |
| cam_post_root_r025 | 503 -> 460 | x1.093 | no |
| cam_post_groove | 503 -> 460 | x1.093 | yes |
| cam_post_groove_r025 | 503 -> 460 | x1.093 | no |
| cam_post_lug | 503 -> 460 | x1.093 | yes |
| cam_post_lug_r025 | 503 -> 460 | x1.093 | no |
| cam_h1_boss_root | 503 -> 460 | x1.093 | yes |
| cam_h1_boss_root_r025 | 503 -> 460 | x1.093 | no |
| cam_h1_groove | 503 -> 460 | x1.093 | yes |
| cam_h1_groove_r025 | 503 -> 460 | x1.093 | no |
| cam_h1_hole_wall | 503 -> 460 | x1.093 | yes |
| cam_h1_hole_wall_r025 | 503 -> 460 | x1.093 | no |
| cam_h1_lobe | 503 -> 460 | x1.093 | yes |
| cam_h1_lobe_r025 | 503 -> 460 | x1.093 | no |
| cam_bore_sleeve_bearing | 503 -> 460 | x1.093 | yes |
| cam_bore_shear_out | 290.231 -> 265.42 | x1.093 | yes |
| cam_bore_hub_groove_wall | 503 -> 460 | x1.093 | yes |
| limbclamp_half_bore | 276 -> 460 | x0.600 | yes |
| cableknob_groove | 276 -> 460 | x0.600 | yes |
| cableknob_countersink | 276 -> 460 | x0.600 | yes |
| tensioner_slot_bearing | 276 -> 460 | x0.600 | no |
| tensioner_ligament | 159.252 -> 265.42 | x0.600 | no |
| tensioner_ear_root | 276 -> 460 | x0.600 | no |
| limbclamp_slot_wall | 503 -> 460 | x1.093 | yes |
| limbclamp_exit_edge | 840 -> 768 | x1.094 | yes |
| limbclamp_end_wall | 276 -> 460 | x0.600 | yes |
| limb_end_face_bearing | 276 -> 460 | x0.600 | yes |
| slider_notch_r15 | 503 -> 460 | x1.093 | yes |
| slider_spacer_bearing | 503 -> 460 | x1.093 | yes |
| trigger_cheek_shear_out | 290.4 -> 265.42 | x1.094 | yes |
| sear_stop_lug_408 | 369.8 -> 338 | x1.094 | yes |
| sear_stop_backer_408 | 369.8 -> 338 | x1.094 | no |
| midarm_shank | 503 -> 460 | x1.093 | yes |
| midarm_rear_eye_bearing | 503 -> 460 | x1.093 | yes |
| midarm_rear_eye_net | 503 -> 460 | x1.093 | yes |
| midarm_rear_eye_shear_out | 290.231 -> 265.42 | x1.093 | yes |
| midarm_crank_eye_bearing | 503 -> 460 | x1.093 | yes |
| midarm_crank_eye_net | 503 -> 460 | x1.093 | yes |
| midarm_crank_eye_shear_out | 290.231 -> 265.42 | x1.093 | yes |
| lever_arm_bending | 276 -> 460 | x0.600 | yes |
| lever_inboard_axial | 276 -> 460 | x0.600 | yes |
| lever_crank_bore_bearing | 276 -> 460 | x0.600 | yes |
| lever_pivot_bore_bearing | 276 -> 460 | x0.600 | yes |
| body_plate_pivot_bore_bearing | 276 -> 460 | x0.600 | yes |
| slot_flank_front | 276 -> 460 | x0.600 | yes |
| slot_flank_rear | 276 -> 460 | x0.600 | yes |
| trigger_sear_bore_bearing | 655 -> 460 | x1.424 | yes |

## FE fields (peak on the twin)

| what | stress MPa | allowable MPa | u | crosses |
|---|---|---|---|---|
| CableKnob/dry_fire_brace_knob | 46.4 | 276 -> 460 | 0.168 -> 0.101 |  |
| CableKnob/latched_rear_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| CableKnob/shot_peak_brace_knob | 46.4 | 276 -> 460 | 0.168 -> 0.101 |  |
| CableKnob_2/dry_fire_brace_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| CableKnob_2/latched_rear_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| CableKnob_2/shot_peak_brace_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| EccentricBush/trigger_overtravel_45N_bush | 5.5 | 503 -> 460 | 0.011 -> 0.012 |  |
| EccentricBush_2/trigger_overtravel_45N_bush | 5.5 | 503 -> 460 | 0.011 -> 0.012 |  |
| LeftCam/dry_fire_EA300_b_plastic | 573.3 | 503 -> 460 | 1.140 -> 1.246 |  |
| LeftCam/latched_E35_p2_sized | 131.2 | 503 -> 460 | 0.261 -> 0.285 |  |
| LeftCam/shot_154gr_E35_p2_sized | 334.3 | 503 -> 460 | 0.665 -> 0.727 |  |
| LimbClamp/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| LimbClamp_Lower/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| MirrorLeftCam/dry_fire_EA300_b_plastic | 573.3 | 503 -> 460 | 1.140 -> 1.246 |  |
| MirrorLeftCam/latched_E35_p2_sized | 131.2 | 503 -> 460 | 0.261 -> 0.285 |  |
| MirrorLeftCam/shot_154gr_E35_p2_sized | 334.3 | 503 -> 460 | 0.665 -> 0.727 |  |
| MirrorLimbClamp/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| MirrorLimbClamp1_Lower/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| MirrorSliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075 | 134.8 | 455 -> 460 | 0.296 -> 0.293 |  |
| MirrorSliderBody_OutPlateV2/latched_rear_stop_E40_cock | 114.8 | 276 -> 460 | 0.416 -> 0.250 |  |
| MirrorSliderBody_OutPlateV2/moving_cocking_outplate_E40 | 151.5 | 276 -> 460 | 0.549 -> 0.329 |  |
| PlateArm/latched_rear_stop_E40_cock | 84.0 | 276 -> 460 | 0.304 -> 0.183 |  |
| PlateArm__M/latched_hand_peak_E40_cock | 120.5 | 276 -> 460 | 0.437 -> 0.262 |  |
| PlateMidarmV2/latched_rear_stop_E40_cock | 125.7 | 503 -> 460 | 0.250 -> 0.273 |  |
| PlateMidarmV2_M/latched_rear_stop_E40_cock | 126.5 | 503 -> 460 | 0.252 -> 0.275 |  |
| PlateSliderV3/latched_rear_stop_E40_cock | 239.9 | 503 -> 460 | 0.477 -> 0.521 |  |
| PlateSliderV3_M/latched_rear_stop_E40_cock | 281.8 | 503 -> 460 | 0.560 -> 0.613 |  |
| RiserLeft/dry_fire_EA300_E40 | 339.5 | 503 -> 460 | 0.675 -> 0.738 |  |
| RiserLeft/latched_E40 | 25.6 | 503 -> 460 | 0.051 -> 0.056 |  |
| RiserLeft/shot_154gr_E40 | 31.0 | 503 -> 460 | 0.062 -> 0.067 |  |
| RiserRight/dry_fire_EA300_E40 | 338.6 | 503 -> 460 | 0.673 -> 0.736 |  |
| RiserRight/latched_E40 | 25.9 | 503 -> 460 | 0.051 -> 0.056 |  |
| RiserRight/shot_154gr_E40 | 31.1 | 503 -> 460 | 0.062 -> 0.068 |  |
| SliderBody_MidPlate2/latched_517_mu030 | 90.8 | 276 -> 460 | 0.329 -> 0.197 |  |
| SliderBody_MidPlate2_2/latched_517_mu030 | 90.8 | 276 -> 460 | 0.329 -> 0.197 |  |
| SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075 | 134.8 | 455 -> 460 | 0.296 -> 0.293 |  |
| SliderBody_OutPlateV2/latched_rear_stop_E40_cock | 114.8 | 276 -> 460 | 0.416 -> 0.250 |  |
| SliderBody_OutPlateV2/moving_cocking_outplate_E40 | 151.5 | 276 -> 460 | 0.549 -> 0.329 |  |
| Tensioner/dry_fire_2300N_ep_c_leg2 | 452.4 | 503 -> 460 | 0.899 -> 0.984 |  |
| Tensioner/dry_fire_2300N_ep_c_leg2 (FE peak, not on a twin vertex) | 470.1 | 503 -> 460 | 0.935 -> 1.022 | over 1 |
| Tensioner/latched_rear_stop_E40_c | 221.5 | 503 -> 460 | 0.440 -> 0.482 |  |
| Tensioner/shot_peak_154gr_E40_c_leg2 | 348.1 | 503 -> 460 | 0.692 -> 0.757 |  |
| TriggerLeft/L2_latched_600N_mu030_7075 | 200.0 | 503 -> 460 | 0.398 -> 0.435 |  |
| TriggerReleaseBlock/L2_latched_600N_mu030_O1_D2 | 179.1 | 503 -> 460 | 0.356 -> 0.389 |  |
| TriggerRight/L2_latched_600N_mu030_7075 | 200.0 | 503 -> 460 | 0.398 -> 0.435 |  |
| CableKnob/px2_2026-12-14/dry_fire_brace_knob | 46.4 | 276 -> 460 | 0.168 -> 0.101 |  |
| CableKnob/px2_2026-12-14/latched_rear_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| CableKnob/px2_2026-12-14/shot_peak_brace_knob | 46.4 | 276 -> 460 | 0.168 -> 0.101 |  |
| CableKnob_2/px2_2026-12-14/dry_fire_brace_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| CableKnob_2/px2_2026-12-14/latched_rear_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| CableKnob_2/px2_2026-12-14/shot_peak_brace_knob | 46.1 | 276 -> 460 | 0.167 -> 0.100 |  |
| EccentricBush/px2_2026-12-14/trigger_overtravel_45N_bush | 6.1 | 503 -> 460 | 0.012 -> 0.013 |  |
| EccentricBush_2/px2_2026-12-14/trigger_overtravel_45N_bush | 6.1 | 503 -> 460 | 0.012 -> 0.013 |  |
| LeftCam/px2_2026-12-14/dry_fire_EA300_b_plastic | 573.3 | 503 -> 460 | 1.140 -> 1.246 |  |
| LeftCam/px2_2026-12-14/latched_E35_p2_sized | 131.2 | 503 -> 460 | 0.261 -> 0.285 |  |
| LeftCam/px2_2026-12-14/shot_154gr_E35_p2_sized | 334.3 | 503 -> 460 | 0.665 -> 0.727 |  |
| LimbClamp/px2_2026-12-14/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| LimbClamp_Lower/px2_2026-12-14/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| MirrorLeftCam/px2_2026-12-14/dry_fire_EA300_b_plastic | 573.3 | 503 -> 460 | 1.140 -> 1.246 |  |
| MirrorLeftCam/px2_2026-12-14/latched_E35_p2_sized | 131.2 | 503 -> 460 | 0.261 -> 0.285 |  |
| MirrorLeftCam/px2_2026-12-14/shot_154gr_E35_p2_sized | 334.3 | 503 -> 460 | 0.665 -> 0.727 |  |
| MirrorLimbClamp/px2_2026-12-14/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| MirrorLimbClamp1_Lower/px2_2026-12-14/shot_peak_154gr_E40_c_assembly | 184.6 | 503 -> 460 | 0.367 -> 0.401 |  |
| MirrorSliderBody_MidPlateV2/px2_2026-12-14/L1_cocking_MID_BR_pick_7075 | 121.3 | 455 -> 460 | 0.267 -> 0.264 |  |
| MirrorSliderBody_OutPlateV2/px2_2026-12-14/latched_rear_stop_E40_cock | 119.1 | 276 -> 460 | 0.431 -> 0.259 |  |
| MirrorSliderBody_OutPlateV2/px2_2026-12-14/moving_cocking_outplate_E40 | 131.5 | 276 -> 460 | 0.476 -> 0.286 |  |
| PlateArm/px2_2026-12-14/latched_rear_stop_E40_cock | 84.0 | 276 -> 460 | 0.304 -> 0.183 |  |
| PlateArm__M/px2_2026-12-14/latched_hand_peak_E40_cock | 120.5 | 276 -> 460 | 0.437 -> 0.262 |  |
| PlateMidarmV2/px2_2026-12-14/latched_rear_stop_E40_cock | 125.7 | 503 -> 460 | 0.250 -> 0.273 |  |
| PlateMidarmV2_M/px2_2026-12-14/latched_rear_stop_E40_cock | 126.5 | 503 -> 460 | 0.252 -> 0.275 |  |
| PlateSliderV3/px2_2026-12-14/latched_rear_stop_E40_cock | 239.9 | 503 -> 460 | 0.477 -> 0.521 |  |
| PlateSliderV3_M/px2_2026-12-14/latched_rear_stop_E40_cock | 281.8 | 503 -> 460 | 0.560 -> 0.613 |  |
| RiserLeft/px2_2026-12-14/dry_fire_EA300_E40 | 339.5 | 503 -> 460 | 0.675 -> 0.738 |  |
| RiserLeft/px2_2026-12-14/latched_E40 | 25.6 | 503 -> 460 | 0.051 -> 0.056 |  |
| RiserLeft/px2_2026-12-14/shot_154gr_E40 | 31.0 | 503 -> 460 | 0.062 -> 0.067 |  |
| RiserRight/px2_2026-12-14/dry_fire_EA300_E40 | 338.6 | 503 -> 460 | 0.673 -> 0.736 |  |
| RiserRight/px2_2026-12-14/latched_E40 | 25.9 | 503 -> 460 | 0.051 -> 0.056 |  |
| RiserRight/px2_2026-12-14/shot_154gr_E40 | 31.1 | 503 -> 460 | 0.062 -> 0.068 |  |
| SliderBody_MidPlate2/px2_2026-12-14/latched_517_mu030 | 112.8 | 276 -> 460 | 0.409 -> 0.245 |  |
| SliderBody_MidPlate2_2/px2_2026-12-14/latched_517_mu030 | 112.8 | 276 -> 460 | 0.409 -> 0.245 |  |
| SliderBody_MidPlateV2/px2_2026-12-14/L1_cocking_MID_BR_pick_7075 | 121.3 | 455 -> 460 | 0.267 -> 0.264 |  |
| SliderBody_OutPlateV2/px2_2026-12-14/latched_rear_stop_E40_cock | 119.1 | 276 -> 460 | 0.431 -> 0.259 |  |
| SliderBody_OutPlateV2/px2_2026-12-14/moving_cocking_outplate_E40 | 131.5 | 276 -> 460 | 0.476 -> 0.286 |  |
| Tensioner/px2_2026-12-14/dry_fire_2300N_ep_c_leg2 | 540.0 | 503 -> 460 | 1.074 -> 1.174 |  |
| Tensioner/px2_2026-12-14/latched_rear_stop_E40_c | 258.4 | 503 -> 460 | 0.514 -> 0.562 |  |
| Tensioner/px2_2026-12-14/shot_peak_154gr_E40_c_leg2 | 436.0 | 503 -> 460 | 0.867 -> 0.948 |  |
| TriggerLeft/px2_2026-12-14/L2_latched_600N_mu030_7075 | 200.0 | 503 -> 460 | 0.398 -> 0.435 |  |
| TriggerReleaseBlock/px2_2026-12-14/L2_latched_600N_mu030_O1_D2 | 179.1 | 503 -> 460 | 0.356 -> 0.389 |  |
| TriggerRight/px2_2026-12-14/L2_latched_600N_mu030_7075 | 200.0 | 503 -> 460 | 0.398 -> 0.435 |  |

## Effort rows at the twin's own loads (build p2_sized; live_rows.json) and at the latch's documented loads

| what | stress MPa | allowable MPa | u | crosses |
|---|---|---|---|---|
| cam_h1_boss_root, dry fire, string EA 270.2 kN | 394.0 | 503 -> 460 | 0.783 -> 0.857 | over 0.85 |
| cam_h1_lobe, dry fire, string EA 270.2 kN | 365.3 | 503 -> 460 | 0.726 -> 0.794 |  |
| cam_post_lug, dry fire, string EA 270.2 kN | 339.0 | 503 -> 460 | 0.674 -> 0.737 |  |
| cam_post_root, dry fire, string EA 270.2 kN | 379.1 | 503 -> 460 | 0.754 -> 0.824 |  |
| cam_h1_boss_root, dry fire, string EA 300.0 kN | 420.2 | 503 -> 460 | 0.835 -> 0.913 | over 0.85 |
| cam_h1_lobe, dry fire, string EA 300.0 kN | 389.5 | 503 -> 460 | 0.774 -> 0.847 |  |
| cam_post_lug, dry fire, string EA 300.0 kN | 361.8 | 503 -> 460 | 0.719 -> 0.787 |  |
| cam_post_root, dry fire, string EA 300.0 kN | 404.6 | 503 -> 460 | 0.804 -> 0.880 | over 0.85 |
| trigger_cheek_shear_out at N_st 385.4 N (600 N string, TRIG-MFG) | 256.6 | 290.4 -> 265.42 | 0.884 -> 0.967 |  |
| sear_stop_lug_408 at its 408 N reference | 292.4 | 369.8 -> 338 | 0.791 -> 0.865 | over 0.85 |
| release block line contact at 600 N (shakedown) | 906.0 | 1162 -> 1062 | 0.780 -> 0.853 | over 0.85 |

## Verdict tables (margins there; u = 1 / margin)

| what | stress MPa | allowable MPa | u | crosses |
|---|---|---|---|---|
| e37_switch S9: lever plates: in-plane bending at the hand peak | 84.92 | | 0.308 -> 0.185 |  |
| e37_switch S13: MidPlateV2 front bridge (7075): static SF on every case, target >= 1.5 at the design case | - | | 0.601 -> 0.594 |  |
| e37_switch S14: MidPlateV2 stow bridge (CAD-STOW): L1 cocking SF | 116.55 | | 0.256 -> 0.253 |  |
| e37_switch S16: PlateSliderV3_M window corner r0.75 (7075): max principal at the rear stop vs fatigue 25 000 cycles | 321.6 | | 0.896 -> 0.951 |  |
| e37_switch S18: SliderBody_OutPlateV2 front slot rear end, 7075-T6 (PLATE-FIX): cycle peak vs fatigue 25 000 cycles | 278.0 | | 0.775 -> 0.822 |  |
| e37_switch S19: PlateSliderV3 notch R1.5 (7075): von Mises at the string seat, E40 rear stop, vs Sy (STR-16) | 217.1 | | 0.432 -> 0.472 |  |
| e37_switch H1: Tensioner #1 (FE-BOW): S-root peak vs Sy | 441.66 | | 0.878 -> 0.960 |  |
| e37_switch H2: Tensioner (TENS-ROOT2), wing at (c): peak vs Sy | 450.78 | | 0.896 -> 0.980 |  |
| e37_switch H3: Tensioner (TENS-ROOT2), N4 root at (c): peak vs Sy | 419.38 | | 0.834 -> 0.912 | over 0.85 |
| e37_switch H4: CableKnob thin lip (7075 since CAD-TOUCH): peak at 8 kN M6 preload vs Sy | 359.22 | | 0.714 -> 0.781 |  |
| e37_switch H5: LimbClamp blind-bore corner R0.5: max tension vs Sy | 191.66 | | 0.381 -> 0.417 |  |
| e37_switch H6: cam H1 boss root, trial 13 (Gabriel's LeftCam): part max vs Sy (FE-1212, at Ts 1404 N = E35, old tip) | 399.68 | | 0.795 -> 0.869 | over 0.85 |
| e37_switch D1: Tensioner T6 wing +2.5 mm at knob C (DRY-FIX): peak at EA 270 vs Sy | 482.76 | | 0.960 -> 1.049 | over 1 |
| e37_switch D4: RiserLeft dry-fire slot end (7075, FE-RISER-MAT): peak at EA 300 vs Sy | 336.75 | | 0.669 -> 0.732 |  |
| e37_switch F1: cam H1 boss root, trial 13: 154 gr shot, 0 -> max (BUILD_READINESS item 8) | 399.68 | | 1.114 -> 1.182 |  |
| e37_switch F2: cam H1 boss root, trial 13: 250 gr shot, 0 -> max | 290.28 | | 0.809 -> 0.859 | over 0.85 |
| e37_switch F3: Tensioner (TENS-ROOT2), wing at (c), knob 2 mm down the leg: 154 gr shot, 0 -> max (BUILD_READINESS item 9) | 442.13 | | 1.232 -> 1.309 |  |
| e37_switch F4: Tensioner (TENS-ROOT2), N4 root at (c): 154 gr shot, 0 -> max (BUILD_READINESS item 9) | 408.88 | | 1.139 -> 1.209 |  |
| e37_switch F5: Tensioner (TENS-ROOT2), wing at (b): 154 gr shot, 0 -> max (BUILD_READINESS item 9) | 319.86 | | 0.891 -> 0.946 |  |
| e37_switch F6: LimbClamp blind-bore corner R0.5: 154 gr shot (BUILD_READINESS item 4) | 191.66 | | 0.534 -> 0.567 |  |
| e37_switch F7: MidPlateV2 front bridge (MID-BR): L1 cocking, max principal 157 MPa design value, SWT | 145.23 | | 0.393 -> 0.430 |  |
| e37_switch F8: MidPlateV2 stow bridge (CAD-STOW): L1 cocking, SWT | - | | 0.352 -> 0.385 |  |
| e37_switch F9: PlateSliderV3 notch R1.5 (STR-16): E40 rear stop max principal, machined, SWT | 221.08 | | 0.598 -> 0.654 |  |
| e37_switch F10: cam primary post root (AS-SIZE): 154 gr shot, 0 -> max | 195.03 | | 0.543 -> 0.577 |  |
| bolt_190 H1: Tensioner #1 (FE-BOW): S-root peak vs Sy | 389.9 | | 0.775 -> 0.847 |  |
| bolt_190 H2: Tensioner (TENS-ROOT2), wing at (c): peak vs Sy | 397.9 | | 0.791 -> 0.865 | over 0.85 |
| bolt_190 H3: Tensioner (TENS-ROOT2), N4 root at (c): peak vs Sy | 370.2 | | 0.736 -> 0.805 |  |
| bolt_190 H4: CableKnob thin lip (7075 since CAD-TOUCH): peak at 8 kN M6 preload vs Sy | 348.1 | | 0.692 -> 0.756 |  |
| bolt_190 H5: LimbClamp blind-bore corner R0.5: max tension vs Sy | 169.2 | | 0.336 -> 0.368 |  |
| bolt_190 H6: cam H1 boss root, trial 13: part max vs Sy | 352.8 | | 0.701 -> 0.767 |  |
| bolt_190 F1: cam H1 boss root, trial 13: fatigue 25 000 cycles, 0 -> max | 352.8 | | 0.983 -> 1.044 | over 1 |
| bolt_190 F3: Tensioner (TENS-ROOT2), wing at (c), knob 2 mm down the leg: fatigue 25 000 cycles | 390.3 | | 1.087 -> 1.155 |  |
| bolt_190 F4: Tensioner (TENS-ROOT2), N4 root at (c): fatigue 25 000 cycles | 361.0 | | 1.006 -> 1.068 |  |
| bolt_190 F5: Tensioner (TENS-ROOT2), wing at (b): fatigue 25 000 cycles | 282.4 | | 0.787 -> 0.835 |  |
| bolt_190 F10: cam primary post root (AS-SIZE): fatigue 25 000 cycles | 172.2 | | 0.480 -> 0.509 |  |
| bolt_190 F6: LimbClamp blind-bore corner R0.5: fatigue 25 000 cycles | 169.2 | | 0.471 -> 0.501 |  |
| bolt_190 SL-F07c: CableKnob 7075 lip at 5.83 kN (BOW-PAPER model) | - | | 0.724 -> 0.792 |  |
| platefix: SliderBody_OutPlateV2 (+ mirror), front slot round rear end, cycle peak, sample 94 latch/close, E37, bound share 0.5 | 278.0 | | 0.775 -> 0.820 |  |
| platefix: SliderBody_OutPlateV2 (+ mirror), front slot round rear end, same, derived stiffness share 0.567 of the side | 157.5 | | 0.439 -> 0.465 |  |
| platefix: SliderBody_OutPlateV2 (+ mirror), front slot round rear end, cycle peak, E40 (old design case) | 300.6 | | 0.840 -> 0.893 | over 0.85 |
| platefix: SliderBody_OutPlateV2 (+ mirror), rear slot flank, rear stop E40 (E37: x 37/40) | 137.9 | | 0.385 -> 0.408 |  |
| platefix: SliderBody_OutPlateV2 (+ mirror), lever pivot bore, rear stop E40, pin holes also held | 121.0 | | 0.337 -> 0.358 |  |
| platefix: PlateArm, arm by the crank boss, hand peak while cocking E40 (stowed pose) | 123.4 | | 0.344 -> 0.365 |  |
| platefix: PlateArm_ M, arm by the crank boss, hand peak while cocking E40 | 125.2 | | 0.348 -> 0.370 |  |
| platefix: PlateArm, inboard arm, rear stop E40 | 84.1 | | 0.234 -> 0.249 |  |
| platefix: SliderBody_MidPlate2 (x2), nut-pin bore, latched 517 N (nominal), mu 0.30, bound share 0.5 | 130.9 | | 0.365 -> 0.388 |  |
| platefix: SliderBody_MidPlate2 (x2), nut-pin bore, latched at the 600 N hard limit (x 600/517) | 151.9 | | 0.302 -> 0.330 |  |
| platefix: PlateArm (hand row), lever_arm_bending, hand peak E40 (twin effort row) | 91.8 | | 0.256 -> 0.272 |  |
| platefix: SliderBody_OutPlateV2 (hand row), body_plate_pivot_bore_bearing, rear stop E40 (twin effort row) | 66.7 | | 0.186 -> 0.197 |  |
| platefix: SliderBody_MidPlateV2 (+ mirror; 7075 since CAD-STOW 12-06, judged at 6061), Safe-bolt hole shear-out, 150 N yank in Safe (abuse, one-off; 110 with no -y prop, the worse) | 110.0 | | 0.379 -> 0.415 |  |
| cam_floor floor_end, cam before 12-20, 190 gr fatigue, today's Ts | | | 0.928 -> 0.985 |  |
| cam_floor floor_end, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | | 0.966 -> 1.026 | over 1 |
| cam_floor floor_end, cam before 12-20, dry fire, linear | | | 1.398 -> 1.529 |  |
| cam_floor floor_end, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | | 0.810 -> 0.860 | over 0.85 |
| cam_floor floor_end, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | | 0.843 -> 0.895 | over 0.85 |
| cam_floor floor_end, cam in the CAD (ramp), dry fire, linear | | | 1.226 -> 1.341 |  |
| cam_floor window_edge, cam before 12-20, 190 gr fatigue, today's Ts | | | 0.892 -> 0.947 |  |
| cam_floor window_edge, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | | 0.928 -> 0.986 |  |
| cam_floor window_edge, cam before 12-20, dry fire, linear | | | 1.351 -> 1.477 |  |
| cam_floor window_edge, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | | 0.897 -> 0.953 |  |
| cam_floor window_edge, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | | 0.934 -> 0.992 |  |
| cam_floor window_edge, cam in the CAD (ramp), dry fire, linear | | | 1.360 -> 1.487 |  |
| cam_floor r45_top_edge, cam before 12-20, 190 gr fatigue, today's Ts | | | 0.895 -> 0.950 |  |
| cam_floor r45_top_edge, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | | 0.932 -> 0.989 |  |
| cam_floor r45_top_edge, cam before 12-20, dry fire, linear | | | 1.356 -> 1.482 |  |
| cam_floor r45_top_edge, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | | 0.899 -> 0.955 |  |
| cam_floor r45_top_edge, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | | 0.936 -> 0.994 |  |
| cam_floor r45_top_edge, cam in the CAD (ramp), dry fire, linear | | | 1.363 -> 1.490 |  |
| cam_floor floor_lobe_R05, cam before 12-20, 190 gr fatigue, today's Ts | | | 0.878 -> 0.932 |  |
| cam_floor floor_lobe_R05, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | | 0.914 -> 0.971 |  |
| cam_floor floor_lobe_R05, cam before 12-20, dry fire, linear | | | 1.327 -> 1.451 |  |
| cam_floor floor_lobe_R05, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | | 0.882 -> 0.937 |  |
| cam_floor floor_lobe_R05, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | | 0.919 -> 0.976 |  |
| cam_floor floor_lobe_R05, cam in the CAD (ramp), dry fire, linear | | | 1.334 -> 1.458 |  |
| cam_floor under_fill, cam before 12-20, 190 gr fatigue, today's Ts | | | 0.882 -> 0.937 |  |
| cam_floor under_fill, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | | 0.919 -> 0.975 |  |
| cam_floor under_fill, cam before 12-20, dry fire, linear | | | 1.317 -> 1.441 |  |
| cam_floor under_fill, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | | 0.864 -> 0.918 |  |
| cam_floor under_fill, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | | 0.900 -> 0.956 |  |
| cam_floor under_fill, cam in the CAD (ramp), dry fire, linear | | | 1.299 -> 1.421 |  |
| cam_floor zone_any, cam before 12-20, 190 gr fatigue, today's Ts | | | 0.928 -> 0.985 |  |
| cam_floor zone_any, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | | 0.966 -> 1.026 | over 1 |
| cam_floor zone_any, cam before 12-20, dry fire, linear | | | 1.398 -> 1.529 |  |
| cam_floor zone_any, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | | 0.899 -> 0.955 |  |
| cam_floor zone_any, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | | 0.936 -> 0.994 |  |
| cam_floor zone_any, cam in the CAD (ramp), dry fire, linear | | | 1.363 -> 1.490 |  |
| cam_floor part_max, cam before 12-20, 190 gr fatigue, today's Ts | | | 0.928 -> 0.985 |  |
| cam_floor part_max, cam before 12-20, 190 gr fatigue, BOLT-190 Ts | | | 0.966 -> 1.026 | over 1 |
| cam_floor part_max, cam before 12-20, dry fire, linear | | | 1.398 -> 1.529 |  |
| cam_floor part_max, cam in the CAD (ramp), 190 gr fatigue, today's Ts | | | 0.899 -> 0.955 |  |
| cam_floor part_max, cam in the CAD (ramp), 190 gr fatigue, BOLT-190 Ts | | | 0.936 -> 0.994 |  |
| cam_floor part_max, cam in the CAD (ramp), dry fire, linear | | | 1.363 -> 1.490 |  |
| cam_h1_oval h1_root, round, factor_154 | | | 1.044 -> 1.109 |  |
| cam_h1_oval h1_root, round, factor_190 | | | 0.922 -> 0.978 |  |
| cam_h1_oval h1_root, round, dry_margin | | | 1.295 -> 1.416 |  |
| cam_h1_oval h1_root, oval, factor_154 | | | 1.048 -> 1.114 |  |
| cam_h1_oval h1_root, oval, factor_190 | | | 0.926 -> 0.983 |  |
| cam_h1_oval h1_root, oval, dry_margin | | | 1.299 -> 1.420 |  |
| cam_h1_oval h1_far_top, round, factor_154 | | | 0.188 -> 0.200 |  |
| cam_h1_oval h1_far_top, round, factor_190 | | | 0.166 -> 0.176 |  |
| cam_h1_oval h1_far_top, round, dry_margin | | | 0.261 -> 0.285 |  |
| cam_h1_oval h1_far_top, oval, factor_154 | | | 0.172 -> 0.182 |  |
| cam_h1_oval h1_far_top, oval, factor_190 | | | 0.152 -> 0.161 |  |
| cam_h1_oval h1_far_top, oval, dry_margin | | | 0.215 -> 0.236 |  |
| cam_h1_oval h1_seat, round, factor_154 | | | 0.464 -> 0.493 |  |
| cam_h1_oval h1_seat, round, factor_190 | | | 0.410 -> 0.435 |  |
| cam_h1_oval h1_seat, round, dry_margin | | | 0.574 -> 0.628 |  |
| cam_h1_oval h1_seat, oval, factor_154 | | | 0.475 -> 0.505 |  |
| cam_h1_oval h1_seat, oval, factor_190 | | | 0.419 -> 0.445 |  |
| cam_h1_oval h1_seat, oval, dry_margin | | | 0.585 -> 0.640 |  |
| cam_h1_oval h1_boss_any, round, factor_154 | | | 1.044 -> 1.109 |  |
| cam_h1_oval h1_boss_any, round, factor_190 | | | 0.922 -> 0.978 |  |
| cam_h1_oval h1_boss_any, round, dry_margin | | | 1.295 -> 1.416 |  |
| cam_h1_oval h1_boss_any, oval, factor_154 | | | 1.048 -> 1.114 |  |
| cam_h1_oval h1_boss_any, oval, factor_190 | | | 0.926 -> 0.983 |  |
| cam_h1_oval h1_boss_any, oval, dry_margin | | | 1.299 -> 1.420 |  |
| cam_h1_oval hub_step_R05, round, factor_154 | | | 0.875 -> 0.929 |  |
| cam_h1_oval hub_step_R05, round, factor_190 | | | 0.772 -> 0.820 |  |
| cam_h1_oval hub_step_R05, round, dry_margin | | | 1.099 -> 1.202 |  |
| cam_h1_oval hub_step_R05, oval, factor_154 | | | 0.877 -> 0.932 |  |
| cam_h1_oval hub_step_R05, oval, factor_190 | | | 0.775 -> 0.822 |  |
| cam_h1_oval hub_step_R05, oval, dry_margin | | | 1.098 -> 1.200 |  |
