# FE-COCK handoff: cocking & lever plates in CalculiX on Winder

Status: **in progress (continue)**. Part order: OutPlateV2 + SliderSpacer, PlateSliderV3, PlateArm + PlateMidarmV2, export.

## Plain summary (for Gabriel)

We are checking the metal plates of the cocking train (the outer body plate the lever pivots in, the carriage
plates and their spacer, the lever plates and the midarm plates) with the 3D solver on Winder, at the worst
cocking load (E 40 limbs, string held at the rear stop, 443 N on the hooks, 644 N in the midarm). Each result is
compared with the hand rows the twin already shows, and the stress field is painted onto the twin.

OUTPLATE_SUMMARY

## Loads (simulated, `p2_pick` carriage_statics, E 35 × 40/35)

Driver: `docs/fe/cocking/fe_cock.py` (`get_governing_loads`), stored in `docs/fe/cocking/fe_cock_results.json → loads`.
Rear stop E 40: hook F 442.8 N (STR-03: 443.5 N), midarm C 644.2 N, slot N1 478.3 N, N2 −191.1 N, hand 61.4 N,
lever pivot reaction 627.8 N (ρ = R/C 0.9745). Hand peak E 40 (C 435.2 N) is lower everywhere on these plates, so the
rear stop governs.

## Results

RESULTS_TABLE

## Decisions

1. **Mesh set.** Fields are mapped onto the set `tools.fe` uses by default, the `p2_pick` set `px2_2026-12-04`
   (TWIN-EXP2 Decision 8: p2_pick stays on 12-04 until FE-EXPORT flips it). OutPlateV2 is the same part in 12-04 and
   12-07_final (box identical, volume 7901 vs 7858 mm³), so its field stays valid after the flip once re-exported.
   Alternative: export onto `px2_2026-12-07_final` now: rejected, the viewer would not show it while p2_pick points at 12-04.
2. **OutPlateV2 slot-pin share.** The slot pins bear on four slotted plates (two MidPlateV2, two OutPlateV2). The
   first draft gave each OutPlateV2 N/6; I took the bound share 0.5 per side (all of a side's pin normal on the
   OutPlateV2), as MID-BR did for MidPlateV2 (bound share 1.0). Alternative: the rows' even split over four plates
   (0.25): less conservative, and MID-BR showed the share is not known. The lever-pivot reaction (half of 627.8 N per
   side) is the dominant load on this plate either way.
3. **Supports of OutPlateV2.** Held at its six screw holes (four M2 rear, two M3 front, rigid). Sensitivity case: also
   holding the three pin holes (trigger, sear, nut pivots) that tie it to MidPlateV2.
4. **Carriage geometry.** The `px2_2026-12-04` twin still carries the pre-CAR-W carriage
   (SliderSpacer |y| ≤ 8.10, 346 mm³; PlateSliderV3 |y| 8.10–10.0). The CAD since CAD-CARW is the bent-plate design
   (SliderSpacer |y| ≤ 3.90, 177 mm³; plates |y| 3.90–10.0) and is in `px2_2026-12-07_final` (open meshes) and in the
   extracted STEPs `docs/fe/inputs/PlateSliderV3_CARW.step`, `PlateSliderV3_M_CARW.step`, `SliderSpacer_CARW.step`.
   Solving the 12-04 carriage would check parts that no longer exist, so the carriage is solved on the CAR-W STEPs
   (`solve_plateslider_carw`, `solve_spacer_carw`) and mapped onto the 12-04 vertices with `allow_cad_mismatch` and a
   note (FE-BOW Tensioner precedent); the display mesh (dmesh) shows the real FE surface. FE-EXPORT re-exports on
   12-07_final. The older 12-04-GLB functions (`solve_plateslider`, `solve_spacer`, `solve_carw`) are kept, not run.
5. **Carriage loads.** Today's twin (p2_pick, sliders kink 10.0) gives per side Fx 221.4 N, Fy inward 197.5 N
   (Fy = Tp (1 − uy), CAR-W's formula, uy 0.114). CAR-W's audited numbers were Fx 204.3, Fy 142.9 N (kink 5.05,
   uy 0.343). I use today's values (spec: loads from carriage_statics, never re-derived); Fy is 38 % above CAR-W's.
6. **SliderSpacer load.** Since CAR-W the spacer is a block clamped by the M2.5 12.9 screw, not an edge bearing under
   the plate pivot: governing load is the max preload 1490 N (μ 0.10) plus the joint moment of the tooth load, taken
   from CAR-W's no-gap analysis (M = 1094 N × I/(A c) = 1018 N·mm at CAR-W loads) scaled by the larger of today's
   Fx, Fy ratios (×1.38, bound). Field scaling `none` (preload-dominated). The rows.json `slider_spacer_bearing` row
   describes the pre-CAR-W spacer: its gap is explained, not compared like-for-like.
7. **Mesh on STEP fillets.** gmsh's high-order optimiser aborted the whole process (C++ `ScaledJac`) on PlateArm and
   PlateMidarmV2 STEPs. Added an opt-in case key `second_order_linear` to `tools/fe` (straight mid-side nodes, as twin
   parts already use); omitted by default, so no existing cache key changes. Alternative: coarser h or another 3D
   algorithm: does not remove the optimiser abort.

## Next steps

Solves are batched with `fe.checkpoint_solve` into `docs/fe/cocking/ckpt.json`; rerunning a part returns from the
cache in seconds once Winder has finished it (never relaunch by hand with `--no-cache`).

1. Run each part (one process per part is fine: `_save_results` merges into `fe_cock_results.json`):
   `python docs/fe/cocking/fe_cock.py outplate|spacer_carw|plateslider_carw|platearm|midarm`
   (cache keys seen in the queue at hand-over: outplate 33468b247a7614d1, spacer d23b609e34360d2c,
   PlateSlider L 4beeebf5725af8e5, PlateArm hand-peak cdf17f8e71e36ed7, midarm 03618310bd9d947f).
2. `python docs/fe/cocking/export_cock.py` → spot table into `fe_cock_results.json → comparison`, writes
   `data/fe_fields/manifest.d/FE-COCK.json`, runs export-all. Add `gap_explanations` (`"study|spot": "why"`) to
   `fe_cock_results.json` for every row with `over_15pct`, then fill RESULTS_TABLE / OUTPLATE_SUMMARY above.
3. `python -m pytest tests/test_fe_cock.py` (needs every study in STUDIES), run export-all twice (idempotent).
