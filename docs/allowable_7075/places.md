# ALLOWABLE-7075: where a 7075-T6 allowable was written, old -> new (MPa)

Material of each part: SolidWorks record `data/cad_sync/reference.json`. All allowables `assumed`. The one source is now
`px2_twin/core/allowables.py`: yield 460, fatigue 338 (R 0, 25 000 cycles), and what follows from them: shear 265.42
(0.577 Sy), line contact 768 (1.67 Sy), shakedown 1062 (2.309 Sy).

| Place | Parts | Old | New | How |
|---|---|---|---|---|
| `tools/fe/case.py` MATERIALS | every new FE case | 503 | 460 | imports the source; cached solves keep their key, `tools/fe/api.py` quotes them at 460 |
| `px2_twin/effort/rows.json` | cams, LimbClamp, slider plates, spacer, trigger halves, sear stop, Tensioner, CableKnob | 503 / 290.231 / 290.4 / 276 / 159.252 / 840 / 369.8 | 460 / 265.42 / 768 / 338 | edited; the handoff's own value kept in `source_allowable` |
| `px2_twin/effort/rows_hand.json`, `docs/twin/hand_rows.py` | body plates, lever, midarm, slots, sear bore | 503 / 290.231 / 276 / 655 | 460 / 265.42 | `hand_rows.py --recorded` |
| `data/fe_fields/manifest.json`, `manifest.d/*.json` | every 7075 study | 503 / 455 / 276 | 460 | edited in place |
| `data/fe_fields/**` main fields | 7075 | 503 / 455 / 276 | 460 | `twin.export_all`; moving fields and 12-14 variants by `tools/fe/rejudge.py` (textures kept) |
| `px2_twin/sims/carriage_statics/plate_notch_fe.py`, `plate_notch_round.py` | PlateSliderV3 | 503 / 455 beside; fatigue 303.4 at 1e5 | 460 / 338 | import; metrics rewritten with `--summarise-only` |
| `px2_twin/sims/carriage_statics/rear_stop_study.py` | hook plate | 503 / 455 | 460 | import; metrics with `--plate-only` |
| `px2_twin/sims/bolt/bolts_v1.json` | 7075 bolt candidate | 503 | 460 | edited |
| `docs/e37_switch/verdicts.py` | Tensioner, cam, clamp, knob, plates | 503 / 358.9 / 369.8 / 387.2 / 455 / 276 | 460 / 338 | "new" column only; the old column keeps the source's limit |
| `docs/bolt/bolt_190/rows.py`, `docs/cam_floor/factors.py`, `docs/cam_h1_oval/factors.py`, `docs/fe/platefix/verdicts.py` | same at 190 gr; cam; plates | 503 / 358.9 / 290 | 460 / 338 / 265.42 | import, re-run |
| `docs/fe/riser/`, `docs/fe/handle/`, `docs/fe/sear_edge/latched.json`, `docs/fe/cam/results.json` (rows comparison) | risers, MidPlate2, sear, cam | 503 / 276 / 369.8 / 290.23 | 460 / 338 / 265.42 | re-quoted from the recorded stresses |
| Generators: `docs/fe/{cam,cocking,knob,riser,handle,trig,fe_move,sear_1219,plates1219}` | as above | 503 / 455 / 276 / 303.4 / 369.8 | the source | so a re-run cannot bring the old value back |
| `px2_twin/web/3d/ws_v/a/fe_check.js`, `perf_check.js` | synthetic self-check on MidPlateV2 | 455 | 460 | edited |

## Left as they are, on purpose

- `trigger_cheek_bearing` and the other 7075 pin-bearing rows: 250 MPa, a guideline (ledger row 9), lower than 460.
- 6061-T6 parts (276), NutV2 (steel, frozen), the 12-14 mesh set's Sear field (that sear was 4140 steel, 655).
- `core/schema.py` `nut_yield_MPa` 503: a default of the nut, which is steel now; it is inside every preset's hash.
- `503` / `455` inside case dicts of cached solves and the plastic curves of the cam and Tensioner dry-fire solves (first
  yield 503): changing them would re-solve. With a 460 curve those peaks would read a little lower and the yielded zone
  larger, so "over yield" stands.
- Dated study records that no row, field, sim or test reads as a verdict: `docs/twin/DRY-PAST`, `docs/twin/TWIN-RING`,
  `docs/sear_7075*`, `docs/trigger_noblock`, `docs/trigger_mfg/block_geom.py`, `docs/fe/crosscheck`, `docs/fe/fe1212`,
  `docs/cam_h1_oval/run_fe.py`, `docs/cam_floor/run_fe.py`, `docs/as_size`, and the per-solve records of
  `docs/fe/cam/results.json`. Synthetic 455 / 503 in `tools/fe/test_fe.py`, `test_fe_tex.py`.
