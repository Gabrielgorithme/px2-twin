# TWIN-LABELS: the live builds name the sear 7075-T6, Play's gauge marks 120 N, the dowel rows carry the seated load

## Result (session 1, 2026-12-22)
Status: ready.
- **Sear label:** `p2_sized`, `p2_pick` and `p2_pick_strbal` say 7075-T6 (was 4140 steel), in the field and in the `source` text. No sim reads the
  name (`git grep sear_material_name`: schema, build copy, drift only). `p2_sized` re-run cold with the old and
  the new name: of 264 545 result values only the name and its source text differ (simulated).
- **Gauge:** the limit row reads 120 N and the bar is full at 120 N (was 150). The hand model's cap is still 150 N; the "virtual hand" note now calls
  it the model's cap. `test_play_lever` passes on the real Play page (120 N at 20 lever angles). Read from `gauge.js` on a test page: limit row "limit 120 N", bar title
  "0 to 120 N", bar half full at 60 N and full from 120 N, note "harder than 150 N (the model's cap, not the 120 N design limit)".
- **`KNOWN_RED` keeps its sear entry**, with the reason beside it: that test compares the 11-30 / 12-01 presets, kept as merged, with the
  12-01 CAD snapshot, where the sear was 6061-T6. It does not read the live builds, and a 7075 label there would be red too.
- **Dowel rows:** three new active rows put 34 N on the dowel (8 % of N_st 420.4 N at the 600 N string). The governing one is u 0.073. The old rows
  stay as inactive references, unchanged except for a "superseded" note.

Auditor first: the `dowel_check_seated` source in `px2_twin/effort/test_effort.py` (dowel load = 2 x the half model's `fixed_end_N[1]`).

## Numbers
At N_st 420.4 N (600 N string). Dowel load simulated (contact FE, one density, roller friction 0.05 assumed); stress by hand formula and allowables assumed.

| Row in `px2_twin/effort/rows.json` | Old: whole N_st | Old u | New: 34.3 N | New u | Limit (unchanged) |
|---|---|---|---|---|---|
| `trigger_cheek_bearing` -> `..._seated` | 210 MPa | 0.84 | 17.2 MPa | **0.069** | 250 MPa |
| `release_dowel_shear` -> `..._seated` | 268 MPa | 0.45 | 21.9 MPa | **0.036** | 600 MPa |
| `release_dowel_bending` -> `..._seated` | 1340 MPa | 0.89 | 109 MPa | **0.073** | 1500 MPa |

- The contact FE itself peaks at 144 MPa von Mises in the dowel, contact spot included: 0.10 of the 1500 MPa bending limit (simulated, one density).
- Seized roller (friction 0.30): 139 N on the dowel, four times as much; bending would read u 0.30 (`s_420.4_100_30`).
- The trigger's governing row is now `trigger_cheek_seated_fe`, u 0.41 (TRIG-CHEEK-REJUDGE).
- Hand limit 120 N: `0_rules_and_sources.md` row 22, "Hand force ≤ 120 N at the ArmSpacer grip", real limit.

## Decisions
- 2026-12-22 Decided: relabel all three builds; alternative only `p2_sized`; why: the spec names all three and the name feeds no sim.
- 2026-12-22 Decided: leave the presets and the schema default at 4140; why: they are dated records and `test_drift.py` checks them as merged.
- 2026-12-22 Decided: the bar's full width is the limit, now 120 N; alternative a new tick at 120 on a 150 N bar; why: the look is locked and the bar
  already ended at the limit. Above 120 N the bar stays full and the number keeps rising.
- 2026-12-22 Decided: `HAND_LIMIT_N` is a constant in `gauge.js`, like the trigger gauge's floor and cap; the browser test checks it against the build's
  `hand_force_target`.
- 2026-12-22 Decided: new row ids ending in `_seated`, old rows inactive; why: TRIG-MFG's test still checks the old numbers.
- 2026-12-22 Test edits: `test_toy_lever.py` expected "150 N" in the gauge, now 120 N as the limit and 150 N only in the note; `test_effort.py` gains
  one source kind and one test; `test_drift.py` gains a comment only. No threshold changed.

## Next steps
None. For the merge: the new label re-keys the build cache (names are part of the key), so the first browser run on the merged tree rebuilds
`p2_sized`, `p2_pick` and Play's packs. On the busy PC a build took 3 to 32 min; my first two
runs of `test_play_lever` ended in that warm-up (one server timeout, one stopped at my time limit), the third passed in 13 min with everything cached.
