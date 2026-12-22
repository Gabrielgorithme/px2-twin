# Effort model: utilisation per part (TWIN-4)

Code: `px2_twin/effort` (`model.py`, `rows.json`, `test_effort.py`). Frame B, N, MPa. A row turns one named sim load into a stress, `stress = k · |load|^n`, and divides by the handoff's own allowable (a 7075-T6 part by the build's one value, `px2_twin/core/allowables.py`: 460 MPa yield, 338 MPa fatigue at 25 000 cycles): `u = stress / allowable`, `margin = allowable / stress`. A part's colour is the largest `u` of its active rows at that sample. Every `k` is re-derived by the test from the source file the row names; every allowable is the source's. Nothing here is measured or validated: loads are `simulated`, models and allowables mostly `assumed` (tag column).

## How to read it

- **Missing load, no value.** A row whose load is absent at a sample returns no stress and no `u` (grey), never zero. A load of 0 N is a real value (stress 0).
- **`cases` rows** (crown pressure, R9a at 1.3 mrad) were solved on one shape at named states and do not scale. They answer only when the caller sets `design_case` to one of those states.
- **Reference rows** (`active` false) are superseded handoff rows kept so the test still checks AS-SIZE table 2: the R0.25 cam rows (the CAD has R0.2, CAD-A) and the Tensioner hand rows (TENS-OPT: the root governs, TENS-ROOT owns it). They are returned as `reference_rows` and never colour.
- **Direction.** FE rows were solved for one load direction (the handoff's case); during the shot the row uses the load's magnitude in that direction (assumed). Dry-fire values depend on the string EA (assumed 75 to 1200 kN, AS-SIZE).
- **Where the table is conservative:** the clamp slot wall uses the brace exit ratio 0.3062 (0.3037 at full draw, +0.8 %); the PlateSliderV3 notch scales by the hook force (+1.0 % at full draw against STR-16's resultant scaling); the nut fatigue limit 763.5 MPa is applied at every load; the axle pin row in the CAD's library steel (620 MPa) stays active next to the hardened dowel (1300).

## Loads (the module's contract; TWIN-5 and TWIN-8 fill them)

| load | unit | meaning | supplier |
|---|---|---|---|
| `Tp_N` | N | primary string tension per half (at the cam post) | draw_force / shot_dynamics (TWIN-5) |
| `Ts_N` | N | cable tension per cable | draw_force / shot_dynamics (TWIN-5) |
| `axle_N` | N | resultant of the strings on one cam axle | shot_dynamics / cycle adapter strings_on_axle (TWIN-5) |
| `clamp_N` | N | tip load on one limb at the LimbClamp (AS-SIZE 'clamp') | shot_dynamics (TWIN-5) |
| `limb_strain_pct` | % | peak limb surface strain | draw_force; in the shot the static family's strain at beta (TWIN-5) |
| `hook_N` | N | string force on the carriage hooks | carriage_statics (contract force string_on_hooks) |
| `nut_string_N` | N | string force on the nut | contract force string_on_nut; no row uses it yet (the nut rows take N_ns_N) |
| `N_ns_N` | N | nut-sear contact normal force | latch_contact |
| `N_st_N` | N | sear-trigger contact normal force | latch_contact |
| `midarm_N` | N | midarm axial force | carriage_statics; no row yet (TWIN-12) |
| `hand_N` | N | hand force at the grip | carriage_statics; no row yet (TWIN-12) |
| `carriage_flank_MPa` | MPa | slider_beam peak Winkler flank pressure, passed through | slider_beam |
| `carriage_pin_bending_MPa` | MPa | slider_beam peak dowel bending, passed through | slider_beam |
| `rear_pin_MPa` | MPa | rear carriage pin resultant bending, passed through | slider_beam rear_pin |
| `design_case` |  | name of a source's solved state (cases rows only): latch_517N, latch_600N, full_draw_E35, rear_stop_E35, full_draw_E40, rear_stop_E40, full_draw_E40_cushion100, rear_stop_E40_cushion100 | the caller, only when the sample IS that state |

## The rows

`u` at 154 gr / dry fire EA 300 uses AS-SIZE's loads (hand_checks.json `loads`: Tp 679.0 / 858.4, Ts 1310.9 / 1657.2, axle 1702.0 / 2146.0, clamp 1407.1 / 1774.8 N); `–` where another load drives the row.

| id | part | check | load | k | n | allowable | basis | tag | active | u 154 gr / EA 300 | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `cam_post_root` | cams | primary post R4.0: post root (von Mises), R0.5 root as drawn on Gabriel's 12-13 cam (FE-1212 trial 13; TWIN-REVIEW-FIX, was 0.60311 on the R0.2 pre-edit cam) | `Tp_N` | 0.500766 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D C3D10 CalculiX FE on the 12-13 cam STEP, assumed model) | yes | 0.739 / 0.935 | `docs/twin_review/cam_effort_trial13.json` |
| `cam_post_root_r025` | cams | primary post R4.0: post root (von Mises, root fillet), root R0.25 (AS-SIZE) | `Tp_N` | 0.557342 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | reference | 0.822 / 1.040 | `docs/as_size/cam_post_fe.json` |
| `cam_post_groove` | cams | primary post R4.0: string groove (Kt included), root R0.2 as drawn | `Tp_N` | 0.275564 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | yes | 0.407 / 0.514 | `docs/as_size/cam_post_fe_r02.json` |
| `cam_post_groove_r025` | cams | primary post R4.0: string groove (Kt included), root R0.25 (AS-SIZE) | `Tp_N` | 0.275655 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | reference | 0.407 / 0.514 | `docs/as_size/cam_post_fe.json` |
| `cam_post_lug` | cams | primary post R4.0: lug and pillar (R1.5 lug fillet, neck), root R0.2 as drawn | `Tp_N` | 0.447751 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | yes | 0.660 / 0.835 | `docs/as_size/cam_post_fe_r02.json` |
| `cam_post_lug_r025` | cams | primary post R4.0: lug and pillar (R1.5 lug fillet, neck), root R0.25 (AS-SIZE) | `Tp_N` | 0.430106 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | reference | 0.635 / 0.803 | `docs/as_size/cam_post_fe.json` |
| `cam_h1_boss_root` | cams | H1 cable boss R8: boss root (von Mises), R0.5 root as drawn on Gabriel's 12-13 cam (FE-1212 trial 13; TWIN-REVIEW-FIX, was 0.295959 on the R0.2 pre-edit cam) | `Ts_N` | 0.238134 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D C3D10 CalculiX FE on the 12-13 cam STEP, assumed model) | yes | 0.679 / 0.858 | `docs/twin_review/cam_effort_trial13.json` |
| `cam_h1_boss_root_r025` | cams | H1 cable boss R8: boss root (von Mises, root fillet), root R0.25 (AS-SIZE) | `Ts_N` | 0.268381 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | reference | 0.764 / 0.967 | `docs/as_size/cam_h1_fe.json` |
| `cam_h1_groove` | cams | H1 cable boss R8: cable groove, root R0.2 as drawn | `Ts_N` | 0.0953489 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | yes | 0.271 / 0.343 | `docs/as_size/cam_h1_fe_r02.json` |
| `cam_h1_groove_r025` | cams | H1 cable boss R8: cable groove, root R0.25 (AS-SIZE) | `Ts_N` | 0.0967242 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | reference | 0.276 / 0.349 | `docs/as_size/cam_h1_fe.json` |
| `cam_h1_hole_wall` | cams | H1 cable boss R8: Ø6.97 hole wall, root R0.2 as drawn | `Ts_N` | 0.0854844 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | yes | 0.244 / 0.308 | `docs/as_size/cam_h1_fe_r02.json` |
| `cam_h1_hole_wall_r025` | cams | H1 cable boss R8: Ø6.97 hole wall, root R0.25 (AS-SIZE) | `Ts_N` | 0.0855081 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | reference | 0.244 / 0.308 | `docs/as_size/cam_h1_fe.json` |
| `cam_h1_lobe` | cams | H1 cable boss R8: primary lobe at the boss root, root R0.2 as drawn | `Ts_N` | 0.220766 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | yes | 0.629 / 0.795 | `docs/as_size/cam_h1_fe_r02.json` |
| `cam_h1_lobe_r025` | cams | H1 cable boss R8: primary lobe at the boss root, root R0.25 (AS-SIZE) | `Ts_N` | 0.196104 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D TET10 FE, assumed model) | reference | 0.559 / 0.706 | `docs/as_size/cam_h1_fe.json` |
| `cam_bore_sleeve_bearing` | cams | cam bore Ø10: sleeve bearing 10 x 8.4, cos peak | `axle_N` | 0.0151562 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.056 / 0.071 | `docs/as_size/hand_checks.json` |
| `cam_bore_shear_out` | cams | cam bore Ø10: shear-out, wall 4.5 x 8.4 | `axle_N` | 0.0132271 | 1 | 265.42 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.085 / 0.107 | `docs/as_size/hand_checks.json` |
| `cam_bore_hub_groove_wall` | cams | cam bore Ø10: 1.0 wall behind the R7.5 hub groove (upper bound) | `axle_N` | 0.0473772 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand (upper bound) | yes | 0.175 / 0.221 | `docs/as_size/hand_checks.json` |
| `cam_sleeve_bearing` | cam_sleeve | bore sleeve 6/10 x 8.4: pin bearing, cos peak | `axle_N` | 0.0252665 | 1 | 200 MPa | CuSn8 bronze (Rp0.2 ~200, assumed) (assumed) | hand | yes | 0.215 / 0.271 | `docs/as_size/hand_checks.json` |
| `axle_pin_alloy_steel` | axle_pin | 6 x 25 axle pin: bending, span 17.2 (CAD alloy steel) | `axle_N` | 0.153271 | 1 | 620.4 MPa | alloy steel (CAD library) yield (assumed) | hand | yes | 0.420 / 0.530 | `docs/as_size/hand_checks.json` |
| `axle_pin_dowel` | axle_pin | 6 x 25 axle pin: bending, span 17.2 (hardened dowel ISO 8734) | `axle_N` | 0.153271 | 1 | 1300 MPa | dowel ISO 8734 (hardened) yield (assumed) | hand | yes | 0.201 / 0.253 | `docs/as_size/hand_checks.json` |
| `limbclamp_half_bore` | limb_tips | LimbClamp / ExtLimbClamp axle half-bore: bearing F/2 on 6.05 x 8, x2 edge | `axle_N` | 0.0413166 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.153 / 0.193 | `docs/as_size/hand_checks.json` |
| `cableknob_groove` | cable_anchor | CableKnob: cable bearing on the groove, p = 2T/(D d) | `Ts_N` | 0.0444444 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.127 / 0.160 | `docs/as_size/hand_checks.json` |
| `cableknob_countersink` | cable_anchor | CableKnob: countersink bearing on the M6 head | `Ts_N` | 0.0511382 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.146 / 0.184 | `docs/as_size/hand_checks.json` |
| `m6_screw_shear` | cable_anchor | M6 x 16 countersunk 10.9: shear on the minor diameter, 4/3 peak (joint clamped) | `Ts_N` | 0.0745258 | 1 | 542.38 MPa | 10.9 shear yield 0.577 x 940 (assumed) | hand | yes | 0.180 / 0.228 | `docs/as_size/hand_checks.json` |
| `m6_screw_no_preload` | cable_anchor | M6 x 16: upper bound with no preload, cantilever 2.5, von Mises | `Ts_N` | 0.267398 | 1 | 940 MPa | 10.9 yield 940 (assumed) | hand (upper bound) | yes | 0.373 / 0.471 | `docs/as_size/hand_checks.json` |
| `tensioner_slot_bearing` | tensioner | Tensioner: slot-end bearing of the M6 shank | `Ts_N` | 0.0490244 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | reference | 0.140 / 0.176 | `docs/as_size/hand_checks.json` |
| `tensioner_ligament` | tensioner | Tensioner: ligament shear-out 2 x 4.1 x 4.40 | `Ts_N` | 0.0277132 | 1 | 265.42 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | reference | 0.137 / 0.173 | `docs/as_size/hand_checks.json` |
| `tensioner_ear_root` | tensioner | Tensioner: ear root 15.2 x 5.1, von Mises (hand) | `Ts_N` | 0.0936856 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | reference | 0.267 / 0.338 | `docs/as_size/hand_checks.json` |
| `limbclamp_slot_wall` | limb_tips | LimbClamp 7075-T6 wall 3.0: tension-side slot wall, clamped-edge bending 6m/t^2 (mesh-converged) | `clamp_N` | 0.0706196 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (plate FE, assumed model) | yes | 0.217 / 0.272 | `docs/as_size/hand_checks.json` |
| `limbclamp_exit_edge` | limb_tips | LimbClamp 7075-T6: R1.5 exit edge, line contact (STR-08 method) | `clamp_N` | 5.41165 | 0.5 | 768 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.265 / 0.296 | `docs/as_size/hand_checks.json` |
| `limbclamp_end_wall` | limb_tips | LimbClamp: blind-slot end wall T3 bending (STR-08 coefficient) | `clamp_N` | 0.00389686 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.012 / 0.015 | `docs/as_size/hand_checks.json` |
| `limb_end_face_bearing` | limb_tips | limb end face on the T3 end wall: bearing on 100 mm2 | `clamp_N` | 0.00343815 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | hand | yes | 0.011 / 0.013 | `docs/as_size/hand_checks.json` |
| `primary_string_eye` | string | primary string half: tension vs 6000 N at the served eye | `Tp_N` | 1 | 1 | 6000 N | cord break at the eye 6000 N, assumed | assumed | yes | 0.113 / 0.143 | `docs/as_size/hand_checks.json` |
| `cable_eye` | string | cable: tension vs 7200 N at the eyes | `Ts_N` | 1 | 1 | 7200 N | cord break at the eye 7200 N, assumed | assumed | yes | 0.182 / 0.230 | `docs/as_size/hand_checks.json` |
| `slider_notch_r15` | carriage | PlateSliderV3 notch with the R1.5 edge round: peak von Mises (worst seat, no sliding) | `hook_N` | 0.335917 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (TET10 FE) | yes | – | `docs/strings/plate_slider_notch_round_metrics.json` |
| `slider_spacer_bearing` | carriage | SliderSpacer: mean edge bearing under the plate's pivot (channel-bottom seat) | `hook_N` | 0.477022 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (TET10 FE contact) | yes | – | `docs/strings/plate_slider_notch_round_metrics.json` |
| `limb_root_crown_pressure` | limb_root | limb root on the R40 retainer crown: peak contact pressure (2D line-contact solver) | `design_case` | cases: full_draw_E35 42.7, rear_stop_E35 43.5, full_draw_E40 45.6, rear_stop_E40 46.5, full_draw_E40_cushion100 65.2, rear_stop_E40_cushion100 65.8 | 1 | none | none in the source: STR-08 section 6 / clamp_edge.md, no fatigue allowable exists for glass/epoxy under this line contact | simulated | yes | – | `docs/strings/clamp_edge_pick_results.json` |
| `limb_strain` | limbs | limb surface strain (bending + membrane) vs the 0.77 % life limit | `limb_strain_pct` | 1 | 1 | 0.77 % | strain limit 0.77 % at full draw (10^5 cycles, factor 10 on life), DESIGN_LOCK section 2; preset limits.limb_strain_target | assumed (limit); strain simulated | yes | – | `data/presets/str03_pick_camD_30x5.json` |
| `carriage_flank` | carriage | slider flank: peak Winkler pressure (slider_beam beam_flank_peak, passed through) | `carriage_flank_MPa` | 1 | 1 | 60 MPa | iglidur W300 static limit (preset limits.w300_static_limit_MPa), assumed | simulated (sim stress) | yes | – | `data/presets/str03_pick_camD_30x5.json` |
| `carriage_pin_bending` | carriage | carriage dowels: peak bending (slider_beam beam_dowel_bending, passed through) | `carriage_pin_bending_MPa` | 1 | 1 | 500 MPa | pin bending limit (preset limits.pin_bending_limit_MPa), assumed | simulated (sim stress) | yes | – | `data/presets/str03_pick_camD_30x5.json` |
| `rear_pin` | carriage | rear carriage pin Ø5: resultant bending (slider_beam rear_pin, passed through) | `rear_pin_MPa` | 1 | 1 | 500 MPa | pin limit 500 MPa (preset limits.pin_bending_limit_MPa; TRIG-22, CAD-C), assumed | simulated (sim stress) | yes | – | `data/presets/str03_pick_camD_30x5.json` |
| `nut_riser_static` | nut | steel nut: riser fillet R1.0, max principal (static, 600 N overload limit) | `N_ns_N` | 0.746922 | 1 | 1000 MPa | 1000 MPa max principal static at 600 N (Sut/2, TRIG-03), assumed | simulated (FE, assumed model) | yes | – | `docs/trigger_nut/tn_final.json` |
| `nut_riser_fatigue` | nut | steel nut: riser fillet R1.0, max principal (fatigue limit, governs) | `N_ns_N` | 0.746922 | 1 | 763.5 MPa | 763.5 MPa max principal at 517 N, infinite-life Goodman (TRIG-03, Sut 2000 assumed) | simulated (FE, assumed model) | yes | – | `docs/trigger_nut/tn_final.json` |
| `nut_blend` | nut | steel nut: R1.0 blend (old fill-top kink), max principal | `N_ns_N` | 0.32878 | 1 | 763.5 MPa | 763.5 MPa max principal at 517 N, infinite-life Goodman (TRIG-03, Sut 2000 assumed) | simulated (FE, assumed model) | yes | – | `docs/trigger_nut/tn_final.json` |
| `nut_catch_face` | nut | steel nut: catch face outside the Hertz patch, max principal | `N_ns_N` | 0.636495 | 1 | 763.5 MPa | 763.5 MPa max principal at 517 N, infinite-life Goodman (TRIG-03, Sut 2000 assumed) | simulated (FE, assumed model) | yes | – | `docs/trigger_nut/tn_final.json` |
| `nut_tip` | nut | steel nut: tip end and R0.15 tip fillet, max principal (L2 envelope) | `N_ns_N` | 0.326375 | 1 | 763.5 MPa | 763.5 MPa max principal at 517 N, infinite-life Goodman (TRIG-03, Sut 2000 assumed) | simulated (FE, assumed model) | yes | – | `docs/trigger_nut/tn_final.json` |
| `r9a_nut_sear_0mrad` | nut | R9a nut-sear Hertz line contact, Ø3 nose on the catch face, aligned (0 mrad) | `N_ns_N` | 61.853 | 0.5 | 3000 MPa | 3000 MPa contact allowable (R9a, steel >= 58 HRC, docs/trigger_v2/00_constraints.md D6), assumed | assumed (Hertz model) on simulated N_ns | yes | – | `docs/trigger_chk1/chk1_tables.json` |
| `r9a_nut_sear_1p3mrad` | nut | R9a nut-sear contact at 1.3 mrad tilt (TRIG-FIX chain worst case), max over mu 0.05-0.30 | `design_case` | cases: latch_517N 2765.6, latch_600N 2883.0 | 1 | 3000 MPa | 3000 MPa contact allowable (R9a, steel >= 58 HRC, docs/trigger_v2/00_constraints.md D6), assumed | assumed (tilt model) on simulated N_ns | yes | – | `docs/trigger_nut/tn_latch.json` |
| `trigger_cheek_seated_fe` | trigger | trigger halves: 7075 cheek around the release dowel, block seated in its pocket (von Mises, 0.1 mm off the hole wall) | `N_st_N` | 0.447193 | 1 | 460 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | simulated (3D C3D10 CalculiX contact FE on the saved CAD, assumed friction) | yes | – | `docs/fe/trig_cheek/cheek_effort.json` |
| `trigger_cheek_shear_out` | trigger | trigger halves: 7075 cheek shear-out toward the face, ligament 0.375 | `N_st_N` | 0.665802 | 1 | 265.42 MPa | 7075-T6, the build's one value (ALLOWABLE-7075) | assumed (hand bound) on simulated N_st | reference | – | `docs/trigger_mfg/block_geom.py` |
| `trigger_cheek_bearing` | trigger | trigger halves: 7075 cheek bearing on the Ø1 dowel, engagement 1.00 | `N_st_N` | 0.5 | 1 | 250 MPa | 7075 bearing allowable 250 MPa (TRIG-FIX), assumed | assumed (hand bound) on simulated N_st | yes | – | `docs/trigger_mfg/block_geom.py` |
| `release_dowel_shear` | trigger | release-block dowel Ø1: double shear | `N_st_N` | 0.636741 | 1 | 600 MPa | hardened dowel shear 600 MPa, assumed | assumed (hand bound) on simulated N_st | yes | – | `docs/trigger_mfg/block_geom.py` |
| `release_dowel_bending` | trigger | release-block dowel Ø1: bending, arm 0.625 (upper bound) | `N_st_N` | 3.18319 | 1 | 1500 MPa | 0.75 x UTS 2000 at 58-62 HRC, assumed | assumed (hand bound) on simulated N_st | yes | – | `docs/trigger_mfg/block_geom.py` |

At the latch: the nut's governing row is `nut_riser_fatigue`, u 0.876 at N_ns 895.8 N (517 N case); R9a at 1.3 mrad is u 0.961 at 600 N (`design_case` latch_600N); the trigger halves' governing row is the cheek bearing bound, u 0.77 at N_st 385.4 N (the cheek shear-out bound, u 0.967, became a reference row on 12-22: TRIG-CHEEK-REJUDGE's contact FE reads u 0.37 there, 0.41 at 420.4 N).

## Parts with no model (grey)

`parts_without_model(cad_products)` returns this list; given the CAD's product names it also attaches the products each group covers and adds, as its own entry, any product that no active row and no group covers.

| part | CAD products | reason | follow-up |
|---|---|---|---|
| Midarm (PlateMidarmV2 pair, Tilt1, Tilt2) | `^PlateMidarmV2(_M)?$`, `^Tilt[12]$`, `^3x10$`, `^3X11\.9$` | no stress model: the midarm force is in carriage_statics (midarm_N) but no handoff gives a stress per N (axial, pin bearing, eye lug) | TWIN-12 (two-force member, AS-SIZE style) |
| Lever: crank and grip (PlateArm pair, ArmSpacer, lever pivot pin) | `^PlateArm(_ ?M)?$`, `^ArmSpacer$`, `^3x33 Dowel$` | no stress model: hand_N is in carriage_statics, the crank in bending is not sized by any handoff | TWIN-12 |
| Slotted body plates (slot flanks) | `^(Mirror)?SliderBody_(MidPlate2\|MidPlateV2\|OutPlateV2)$`, `^FrontSpacer$`, `^FrontLock$` | no model of the aluminium slot-flank bearing: the slot normal forces exist (carriage_statics); carriage_flank covers the iglidur sliders only | TWIN-12 |
| Riser and limb pocket, limb retainers and their screws | `^Riser(Left\|Right\|Clamp)$`, `^(Top\|Bottom)CylLimbRetainer$`, `^(Front\|Rear)LimbHolder$` | root reactions exist (STR-08) and the crown pressure is shown (limb_root row, 43.5 MPa at the rear stop, E 35) but no handoff gives a retainer, pocket or screw stress with an allowable | TWIN-12 |
| Tensioner | `^Tensioner$` | AS-SIZE's hand rows (kept as reference rows) miss the S-shaped root that governs: TENS-OPT section 10 3D FE is about 4x the hand value and not converged | TENS-ROOT |
| Trigger plates and pivot pins | `^TriggerSpringSupport$`, `^M3x35-23$` | pivot reactions exist (latch_contact); pin shear and bearing not sized until TRIG-HW / CAD-D4 geometry is final | TWIN-12 |
| Sear roller, axle and needles (sear-trigger contact) | `^SearRoller$`, `^SearRollerAxle$`, `^SearNeedle$` | TRIG-CHK1 prints only run maxima of the roller-on-block Hertz stress (<= 1261 MPa vs 3000 at 600 N, 0 mrad), not the frame force: no scalable row | – |
| Release block (TriggerReleaseBlock) | `^TriggerReleaseBlock$` | its floor bearing (161.4 MPa vs 250) is a contact FE on one seat, not scalable; hole bearing has no numeric allowable (O1 60 HRC); the dowel rows load the trigger halves | – |
| BoltGuide | `^BoltGuide$` | no load path worth a model now (TWIN-PLAN section 5) | – |
| Grip and handles | `^Handle(Left\|Middle\|Right\|Swivel)$`, `^TopHandle$` | no load path worth a model now | – |
| TPU pads and cushions | `^LimbCushion$` | preload element (0.50 mm squeeze, STR-08); no stress check in any handoff | – |
| LimbClampSpacer | `^(Mirror)?LimbClampSpacer$` | metal-on-metal spacer of the clamp walls (STR-08 T2); no stress check in any handoff | – |
| General fasteners (M3 / M4 / M5 screws, nuts, washers) | `^(Mirror)?(?!M6x16 Countersunk$)(M\d+x[\d.\-]+( Countersunk)?\|M\d+ (Nut\|Washer))$`, `^M6 (Nut\|Washer)$`, `^M6x16$` | no handoff sizes them (except the CableKnob M6 x 16 countersunk, which has rows) | – |
| Bolt | none (not a CAD body) | not simulated as a body (contract part 'bolt' is not_simulated; BAL-03 / BAL-05) | – |

