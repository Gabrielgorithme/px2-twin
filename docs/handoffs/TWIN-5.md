# TWIN-5: the shot in the cycle contract (1.2.0, additive)

Branch `run2/TWIN-5`. Code: `px2_twin/core/cycle_adapters.py` (`adapt_shot_dynamics`, `CycleModel(..., shot=)`,
the shot state, the four new force families, the seams, the shot point result), `px2_twin/core/cycle.py` (version
1.2.0), `px2_twin/api/server.py` (`"shot"` in `POST /api/cycle`), `px2_twin/sims/shot_dynamics/{schema,sim}.py`
(additive export, version 1.2.0). Spec: `docs/core/cycle_contract.md` (rule 0, sections 5.1, 6, 7, 9). Tests:
`tests/test_cycle_contract.py` (8 new, the 27 old unchanged), `px2_twin/twin/test_build.py` (3 new),
`tests/cycle_prelaunch_reference.json`.

## What the contract now carries

- `CycleModel.from_result(res, shot="timeline" | "dry_fire")`. Default `None`: launch and after_shot are not
  simulated, exactly as in 1.1.0.
- **launch / after_shot** are shot_dynamics' timeline samples (50 µs apart), keyed by `time_s`, never recomputed.
  Launch is `time_s` ≤ the row's `t_exit_ms`; after_shot runs from there to the end of the sim's run. The tests check
  each native sample for exact equality, both modes.
- **Bolt**: pose `bolt` (origin `bolt_x_B`, the nock's z), scalars `bolt_x_B`, `bolt_gr`, `v_bolt_mps`,
  `bolt_on_string`. After departure the sim carries the bolt in free flight, so the pose is given to t_end.
  In dry fire the bolt is absent and a `missing` entry says why.
- **Dry fire**: launch only, ending at the last 10 µs record before the brace crossing: 3 µs before it on the frozen
  preset, 8 µs on `p2_pick` (6.330 against 6.338 ms). after_shot stays unsimulated (BAL-04 peaks only).
- **Arrows**, in loading and in the shot, per side: `string_tension_*`, `cable_tension_*`, `pin_load_*`,
  `tip_on_limb_*`, each with source, provenance and basis. The `_right` side is mirrored.
- **Seams** release → launch: `string_x_B`, the cam and limb-tip poses, and `bow_energy_above_brace_J`.
- **Point result** `sim: "shot_dynamics"`: the row's exact run maxima, launch peaks and brace-crossing loads.

## Numbers (simulated; inputs assumed: limb E, EA 300 kN, masses)

| check | value |
|---|---|
| `p2_pick` 250 gr, BAL-04 Tp 447.08 N at 8.159 ms (after_shot: exit 8.054 ms, stop peak) | sample at 8.150 ms holds 446.91 N, −0.17 N (−0.04 %) |
| same: Ts 869.21 / axle 1128.56 / clamp 937.01 N | 869.02 / 1128.32 / 936.87 N at 8.150 ms (−0.02 / −0.02 / −0.01 %) |
| launch only (bolt on the string), Tp_peak_launch 427.38 N | 426.42 N at 8.050 ms (−0.22 %) |
| `p2_pick` dry fire, Tp 858.38 N at the brace crossing 6.338 ms | last sample (6.330 ms) 800.40 N (−6.8 %): the peak is at the crossing itself; exact value in the point result (`at_brace_Tp`) |
| seam release → launch on `p2_pick` | string x −168.547 → −183.135 mm (−14.588); bow energy above brace 10.774 → 15.068 J |
| everything before launch, frozen (1503 samples) and cad_baseline (1507) | identical to the pre-TWIN-5 code (hash, the new force ids removed), identical across all three modes |
| engine output, both presets | byte-identical to the TWIN-1 reference once the TWIN-5 export fields are removed |

The BAL-04 peaks of the 250 gr bolt are **after departure**, in after_shot (peak_phase `stop`), not in launch. The
test checks the shot timeline (launch + after_shot): the sample holding each maximum is within 50 µs of the sim's
peak time, below it, and within 0.2 %.

## Still missing

- Force of the string on the nock or bolt, and the energy partition per sample: shot_dynamics gives them per shot
  only. A `missing` entry in every shot sample says so.
- Ring-down after t_end (bolt runs), and the stop after the brace crossing in a dry fire: no accepted load model (BAL-04).
- Past brace (beta < 0) the sim keeps the brace limb shape, tangent points and limb stress. They are `held`; the
  limb-tip origin there is placed from the axle and the tip angle (`derived`).
- The string legs go to the static family's tangent point at that beta. The stretch is in Tp, not in the drawn shape.
- Only the timeline bolt (250 gr) and the dry fire have timelines. Other bolts, EA values and a live bolt-mass run
  are for TWIN-6/TWIN-8. Shot mode always uses the run's EA.
- The CLI `cycle` command has no `--shot` flag.
- Release → launch is a real 14.6 mm jump in string x. latch_contact moves the string quasi-statically through its
  fire frames while the shot restarts from the latched x. It is reported, not smoothed.

## Decisions

1. **Default `shot=None` keeps 1.1.0's unsimulated launch and after_shot.** Alternative: the timeline bolt by default.
   Three of the 27 frozen tests require launch and after_shot unsimulated, and the API must answer as before. The
   spec's "the default keeps today's bolt" reads as "no shot".
2. **The tension arrows in the shot use the sim's own load directions, `basis: "sim"`.** The alternative was the
   direction of the drawn leg (`derived`), as the spec suggested and as loading does. shot_dynamics applies Tp and Ts
   along the static family's `u_primary` / `u_secondary`, not along the drawn nock-to-tangent leg (they differ by the
   string stretch). Rule 3.2.1 (one source of physics) favours the sim. These directions were computed but not
   exported, so shot_dynamics now exports them additively, as the spec allows.
3. **Additive export from shot_dynamics, nothing recomputed.** It adds `u_primary_xy`, `u_secondary_xy`, tangent
   points and limb sigma/strain per timeline sample (the same interpolation as `limb_xy_B`), plus
   `dry_fire_timeline`. Version 1.2.0, so the TWIN-1 build cache and engine reference no longer match, and
   `test_engine_output_byte_identical` skips as designed. A new test keeps its check: with the added fields removed,
   the output hashes to the TWIN-1 reference on both presets.
4. **The dry-fire timeline ends at the last record before the crossing.** Alternative: append the crossing state.
   That would need an edit to `model.py`, which the spec does not allow, and the sim keeps only magnitudes there.
   The crossing loads go in the shot point result instead.
5. **A shot point result carries the exact run maxima.** Without it, a 50 µs sample understates the dry-fire peak by
   6.8 %, against rule 3.2.2: the viewer must read numbers from the payload, not from a sample maximum.
6. **The arrows are added to loading in every mode.** That makes the loading samples of 1.2.0 differ from 1.1.0 by
   these forces only. The "unchanged" test therefore strips exactly those ids and compares against a hash from the
   1.1.0 code (`tests/cycle_prelaunch_reference.json`, skipped if a cycle sim's version moves).
7. **`pin_load` acts on `limb_tip_<side>`** (the axle pin rides the tip assembly). **`tip_on_limb` acts on `limbs`**
   at the limb-tip origin, for both limbs of a side together: no sim splits it between upper and lower.
   `strings_on_axle_*` is not emitted in the shot, because the strings on the cam are not the pin load there.
9. **`tests/test_validation.py:639` (CORE-05) asserted `CONTRACT_VERSION == "1.1.0"`.** The frozen acceptance sets
   the contract to 1.2.0, so that one assertion failed. Coordinator decision 02:00 (option (a), Gabriel may veto in
   the morning) authorised exactly one edit: the assertion now reads
   `tuple(int(x) for x in CONTRACT_VERSION.split('.')) >= (1, 1, 0)`, with a comment citing the decision and TWIN-5.
   It keeps what CORE-05 checks (validation exists since 1.1.0). Alternative rejected: keeping the version string at
   1.1.0, which breaks the contract's own semver rule (section 9: a minor version adds fields). No other test changed.
8. **Listed exception to "no basis adapter in the shot":** the null `bolt` scalar of dry-fire samples. It is the same
   placeholder every bolt-less sample has had since 1.0.0.
