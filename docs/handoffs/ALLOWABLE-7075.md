# ALLOWABLE-7075: one 7075-T6 value (460 / 338 MPa) everywhere; two rows on superseded shapes go over the limit

## Result (session 2, 2026-12-22)
Status: ready. The coordinator said yes to one 7075 value everywhere, with the over-limit rows kept and marked.

- Every 7075-T6 part is judged at yield 460 MPa and fatigue 338 MPa (R 0, 25 000 cycles), read from
  `px2_twin/core/allowables.py`. No stress changed: no `.vm.f16` file differs from the base commit.
- **Over the limit, both on old shapes, kept in `table.md` and marked:** Tensioner in a dry fire (u 0.960 -> 1.049; twin
  field 0.935 -> 1.022), replaced by TENSIONER-FILLET-REJUDGE (worst dry-fire row u 0.903-0.911) and DRYFIRE-REJUDGE
  (load); cam before 12-20 at the 190 gr shot (u 0.983 -> 1.044), replaced by `docs/cam_floor` ramp.
- **The cam in his CAD passes fatigue, over the 0.85 target:** u 0.899 -> 0.955 at Ts 1348.7 N, 0.936 -> 0.994 at
  BOLT-190's 1404.3 N, a 0.6 % margin. DRYFIRE-REJUDGE settles which load is right.
- **Auditor, judge this: one test changed subject** (coordinator's decision), see "The cam check" below.
- **Cam margin 1.3 (ledger row 26)** is lost in three dry-fire rows that had it: post root 1.33 -> 1.21, lobe
  1.38 -> 1.26 (EA 270), post lug 1.39 -> 1.27 (EA 300). The H1 root was already under it (1.28 -> 1.17).
- The CAD cam's linear dry-fire peak was over yield before and still is: u 1.363 -> 1.490 (685.6 MPa, Ts 2749 N).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Tensioner wing, dry fire EA 270, old shape | 482.8 MPa | 460 (was 503) | u 0.960 -> 1.049 | simulated, scaled | `docs/e37_switch/verdicts.md` D1 |
| Tensioner twin field, dry fire 2300 N, old shape | 470.1 MPa FE (452.4 on the twin) | 460 (was 503) | u 0.935 -> 1.022 (0.899 -> 0.984) | simulated, plastic curve from 503 | `data/fe_fields/Tensioner/` |
| Cam H1 root, 190 gr fatigue, cam before 12-20 | 352.8 MPa | 338 (was 358.9) | u 0.983 -> 1.044 | simulated, scaled | `docs/bolt/bolt_190/rows.md` F1 |
| Cam in the CAD, part max, 190 gr fatigue | 322.7 / 335.9 MPa | 338 (was 358.9) | u 0.899 -> 0.955 / 0.936 -> 0.994 | simulated | `docs/cam_floor/factors.md` |
| Sear stop lug at 408 N | 292.4 MPa | 338 (was 369.8) | u 0.791 -> 0.865 | simulated | `px2_twin/effort/rows.json` |
| Trigger cheek shear-out, N_st 385.4 N | 256.6 MPa | 265.4 (was 290.4) | u 0.884 -> 0.967 | hand, bound | same |
| Release block contact, 600 N | 906 MPa | 1062 (was 1162) | u 0.780 -> 0.853 | hand | `docs/allowable_7075/table.md` |
| OutPlateV2 slot, moving field | unchanged | 460 (was 276, wrong material) | u 0.549 -> 0.329 | simulated | `data/fe_fields/` |

All allowables are assumed. Every place, old -> new: `docs/allowable_7075/places.md`. Every row, field and verdict:
`docs/allowable_7075/table.md` (written by `table.py` beside it). 18 recorded values cross 0.85 or 1.0, all upward;
six of them cross 1.0, all on the two old shapes above.
STR-12's hand model of the hook plate (one-sided strip, E 40 rear stop) also goes 0.95-1.02 -> 1.04-1.12; STR-16's FE
replaced it (234.7 MPa, u 0.510).

## Decisions
- 2026-12-21 Decided: one module, `px2_twin/core/allowables.py`, read by sims, rows, FE and verdict scripts; alternative a value in each file; why: that is how 503, 455, 369.8, 358.9 and 303.4 came to coexist.
- 2026-12-21 Decided: rows keep the handoff's own value in `source_allowable`, and the tests reproduce the old handoffs with it; alternative re-pin AS-SIZE's table; why: AS-SIZE is history and is parsed by tests.
- 2026-12-21 Decided: 7075 rows and fields still judged as 6061 (clamp bore, knob, body plates, lever, MidPlate2) go to 460; why: the CAD record says 7075 and Gabriel said so on 12-14.
- 2026-12-21 Decided: shear 265.42, line contact 768 and shakedown 1062 follow 460 by the ratios their sources used; the 250 MPa pin bearing stays (ledger row 9, guideline).
- 2026-12-21 Decided: moving-load textures and the 12-14 variants are re-judged by `tools/fe/rejudge.py` from their own stress files; alternative re-export, about 60 MB of new textures with the same stresses.
- 2026-12-21 Decided: 503 / 455 stay inside the case dicts and plastic curves of cached solves; why: they are part of the cache key, and a change would re-solve. `tools/fe/api.py` quotes those results at 460.
- 2026-12-22 Decided (coordinator): the cam's >= 1.0 check moves to the cam in the CAD; the old cam's factor stays pinned as a fail.
- 2026-12-22 Decided: the CAD tie reads the recorded hashes (`data/cad_sync/derived.json`), not the live OneDrive file; why: `px2_twin/cad_stale.py` already compares those records with the live file.

### The cam check: a change of subject, old -> new (`px2_twin/twin/test_build.py`)
| | Old | New |
|---|---|---|
| `test_bolt190_cam_h1_root_factor_recorded` (cam before 12-20) | factor >= 1.0 at 190 gr (was 1.017); 154 gr pin 0.898 | pinned at 0.958 = fails, old shape; 154 gr pin 0.846 |
| `test_bolt190_cad_cam_fatigue_factor` (cam in the CAD) | did not exist | factor >= 1.0 at 1404.3 N: 1.006 (u 0.994) |

The 1.0 is not lowered. My own reading, from the raw FE: 335.97 MPa (part max, R4.5 window corner top edge; two ball
densities agree within 0.01 %) x 1404.31 / 1404.00 / 338 = 0.994. The FE shape is his CAD: GAB-CAM-EDIT compared the
saved part with the STEP solved ("same"), and LeftCam's SHA-256 ff360b5a... is the same in that read-back, in
`derived.json` and in the live file on 12-22. The test goes red if a current row carries another hash (tried: red).

### Pins changed in tests (old -> new)
- `px2_twin/effort/test_effort.py`: cam margins post root 1.48 / 2.25 / 3.72 / 1.17 -> 1.35 / 2.05 / 3.40 / 1.07, H1 root 1.61 / 2.43 / 3.86 -> 1.47 / 2.22 / 3.53; notch SF 2.11 -> 1.93; cheek reserve 12 % -> 3 %; governing u 0.855 -> 0.935. The same cam margins in `tests/test_twin_consistency.py`.
- `px2_twin/web/3d/test_effort.py`: u 0.75 -> 0.82. Allowables 503 / 455 / 276 -> 460 in `test_fe_{bow,cam,dmesh,handle,riser,trig,tex}.py` and `test_rows_hand.py`.
- New guard: `px2_twin/effort/test_allowable_7075.py` (material from the CAD record; rows, studies, exported fields).

## Next steps
1. DRYFIRE-REJUDGE: the cam's one 190 gr load, and the Tensioner and cam dry-fire verdicts at today's loads.
2. When the cam changes again, the new test stays red until that shape's own FE is in; do not re-pin the hash alone.

## Open for Gabriel
Nothing. (`docs/cards/ALLOWABLE-7075_over_limit.png` was session 1's question, answered.)
