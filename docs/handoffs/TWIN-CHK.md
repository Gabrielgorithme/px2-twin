# TWIN-CHK: stale twin checks and payload gaps (the TWIN-UI survey's eight items)

Branch `run2/TWIN-CHK`, 2026-12-04. Spec: `run2/specs/TWIN-CHK.md`. Build: `p2_pick` (cam D, 30 x 5 limbs, E 35).
No sim's physics changed. Every number below is `simulated` unless marked `assumed`; nothing is measured or validated.

## The eight items, before and after

| # | Item | Before | After | Where |
|---|---|---|---|---|
| 1 | Bolt-energy floor | `shot_energy_bolt_floor` WARN 9.74 J = 0.65 (assumed) x 14.98 J | new row `bolt_energy_floor_target` **PASS 12.58 J** at 154 gr (shot_dynamics, 83.5 % of 15.07 J; floor needs 73.0 %). The old row stays as it was (WARN 9.74, `assumed`): it is BAL-02's audited check | `px2_twin/core/targets.py` |
| 2 | Strain limit | `draw_strain` 0.763 % vs 1.5 % PASS; rear stop 0.812 % vs 1.5 % PASS | `draw_strain` 0.763 % vs **0.77 %** PASS (margin 0.007 %); `draw_strain_rear_stop` 0.812 % vs 0.77 % **WARN** (never FAIL: the lock judges at full draw) | pick and fallback presets, `build_pick.py`, `carriage_statics/sim.py` |
| 3 | Ø3 dowel allowables | crank pin (3x27) governs the lever at u 0.937 (581.1 / 620.4 MPa, library steel); lever pivot pin (3x33) 0.526 | library-steel rows kept as inactive reference rows; hardened ISO 8734 rows govern: crank pin **u 0.447** (581.1 / 1300), pivot pin **0.251** (326.1 / 1300), rear stop E40 | `docs/twin/hand_rows.py` → `hand_rows.json`, `px2_twin/effort/rows_hand.json` |
| 4 | Audit register | 1 of 8 sims "audited" (shot_energy, chain broken), slider_beam "unaudited"; no Run 2 audit counted | Run 2 audits counted for the files each task's own branch changed. On main's code (HEAD ef88e851): draw_force, stow_kinematics, latch_contact, shot_energy **audited and chain-current**; carriage_statics audited (TWIN-1B, TRIG-22, STR-16, STR-15); slider_beam, bolt, shot_dynamics **open, with the reason per file** (below). On this branch, carriage_statics and shot_dynamics read "changed" because TWIN-CHK edits them: true until this task's audit is seeded | `px2_twin/core/validation.py`, `data/validation.json` |
| 5 | Dry-fire nock speed | `v_nock_mps` 0.0 at every dry-fire sample (it was the timeline's `v_bolt_mps`, no bolt) | shot_dynamics exports its own `v_nock_mps` per timeline sample (1.2.1); the payload carries it in every shot sample (bolt and dry fire): dry-fire peak **124.26 m/s** (it was 0.0), brace crossing 123.60 m/s (point result) | `shot_dynamics/schema.py`, `sim.py`, `core/cycle_adapters.py` |
| 6 | Release seam | string_x jumps −14.587 mm at release → launch, unexplained | jump unchanged, explained and marked: `Seam.kind = "replayed_travel"`; −14.310 mm is the same travel shown twice, −0.277 mm the two latched x (shot −183.135 vs latch sim −182.858) | `core/cycle.py`, `core/cycle_adapters.py` |
| 7 | Sear engagement depth | not in the payload | `sear_trigger_engagement_mm` per trigger-pull sample (sim): 0.879 → 0.237 mm over the pull (R4 rule ≥ 0.3 mm up to 50 % of break: 0.554 mm there); `nut_sear_engagement_mm` 1.379 mm (sim value at latch, shown `held`) | `core/cycle_adapters.py` |
| 8 | Forked sear rings | not in the cycle data; the nut contact sits off the sear outline | `parts[sear].geometry_ref.sear_vs_nut_rings_rel_B` (2 rings, 176 and 96 points, same pivot and pose). At latch the nut-sear contact is **0.0001 mm** from the rings (and still 2.409 mm from `poly_rel_B`, which is unchanged: the rings are the latch sim's contact geometry, now exported beside it) | `core/cycle_adapters.py` |

Contract: every change is an optional field or a new scalar; `CONTRACT_VERSION` stays **1.2.0** (Decision 5).

### Item 1 in detail
- shot_dynamics (BAL-03: elastic string, rail friction, limb loss) at 154 / 250 / 400 gr: 12.58 / 13.73 / 14.34 J (83.5 / 91.1 / 95.2 % of E_shot 15.07 J). shot_energy (BAL-02, elastic, an upper estimate) at 154 gr: 12.25 J (81.8 %). The spec's "about 91 %" is the 250 gr shot. The 154 gr bolt governs.
- Margin to the floor: +1.58 J at 154 gr. The floor holds while the real efficiency stays ≥ 73.0 % of the energy for the shot. No chronograph yet.
- The new row is WARN, never FAIL, like the other design-target rows (the floor is a target, DESIGN_LOCK §2).

### Item 4: what is still open, and why
- **shot_dynamics `model.py`** (also read by bolt): the BAL-05 merge commit (d86ca705) wrote the file as a clean three-way merge of BAL-05's and BAL-11's audited versions (checked with `git merge-file`). No auditor read the merged file as one, so it stays open, with that reason in `files.<path>.open`.
- **slider_beam**: TRIG-22 and TWIN-1B audited the files they changed. Its `__init__.py` and the shared loader (`core/cad_import.py`, `frames.py`, package `__init__` files) were never covered by an audit *of slider_beam*: open, "last changed by the bootstrap import".
- Every reason is in `data/validation.json` (`files.<path>.open`) and in the report's new `open_notes` list. `reasons` is unchanged.
- "Validated" is used nowhere. The register says "audited" (an auditor passed the code), as before.

## Decisions

1. **Item 1: a new core row instead of rewriting `shot_energy_bolt_floor`.** Any edit to the shot_energy package makes `tests/test_validation.py::test_real_shot_energy_mesh_edit_drops_the_flag` fail. That test needs shot_energy "audited" on the real tree, and only an audit plus a re-seed restores that. Alternatives: rewrite the check and change that test's precondition (rule 6: a test edited to pass), or leave item 1 explained only. Chosen: `core/targets.py` gets `bolt_energy_floor_target`, which reads shot_dynamics' simulated bolt energy at the least-energy bolt of 154 / 250 / 400 gr. That is the more complete model, downstream of shot_energy. BAL-02's row stays as it was, and its WARN now sits next to a simulated PASS that says why. A display can drop or grey the old row (ideas).
2. **Item 2: the limit lives in the Run 2 build presets, not in the schema defaults.** `str03_pick_camD_30x5` and `str03_fallback_camD_25x5` now carry `limb_strain_warn_pct = limb_strain_fail_pct = 0.77`, read from `limb_strain_target` by `build_pick.apply_lock_strain_limit`, the same function `preset_dict` uses. Run 1 presets keep 1.2 / 1.5 (tests `test_targets`, `test_gabriel_limits` pin that, and those presets are the Run 1 record). Tightening a limit adds margin, so it is section 0's to decide.
3. **Item 2: past full draw the strain row is WARN, never FAIL, above 0.77 %.** DESIGN_LOCK §2 sets 0.77 % *at full draw*. STR-03 and STR-08 (audited) report the rear stop at 0.78–0.82 % and judge the lock at full draw only. With the shared preset limit, `draw_strain_rear_stop` would have turned into a FAIL the lock never set. Rule: only where a preset's fail limit equals its full-draw target. Every other preset is untouched. Before: PASS 0.812 vs 1.5. Now: WARN 0.812 vs 0.77, which is more information, not less margin.
4. **Item 3: only the Ø3 lever/midarm/carriage dowels.** The lock's decision covers "every Ø3 dowel". The 6x25 cam axle pin (Ø6) keeps both rows active as AS-SIZE left them. `carriage_pin_bending` (3x27 in the carriage) passes through the sims' own 500 MPa `pin_bending_limit_MPa`. That limit is shared with the Ø5 rear pin, and it is more conservative than 1300, so it is kept (u 0.12 on the pick either way).
5. **Contract version kept at 1.2.0.** All additions are optional fields or new scalars. A consumer can tell by whether the field is there. `tests/test_cycle_contract.py` pins `"1.2.0"`, and moving to 1.2.1 would have meant editing it. The acceptance's "1.2.x" holds.
6. **Item 6: explain and mark, do not move the string.** Two audited tests pin the release phase: release samples reproduce the latch sim's frames exactly, and shot mode changes nothing before launch. Holding the string at the latched x during release would break both and hide the latch sim's own result. The seam is now marked `replayed_travel`, and its note splits the jump in two. The latch sim's fire frames are quasi-static (no time, no inertia): the string rides the opening nut from −182.858 to −168.548 mm. shot_dynamics then simulates that same travel in time, from −183.135 mm, with the nut taken as gone at t = 0.
7. **Item 4: no re-hash without an audit.** `test_real_registry_hashes_are_the_audited_bytes` requires each credited hash to be the blob at the audited commit. A file that is "unchanged in substance" (the BAL-05/BAL-11 merge) therefore stays open, and the register states the substance check instead of crediting it. Run 2 audits credit only the files their branch changed, not the whole package. Run 2 has no lanes, and an auditor of a twin task did not re-audit the rest of the sim.
8. **Item 7: the engagement depth that moves is sear-on-trigger.** Over the pull the nut-sear contact moves < 0.02 mm. The sear-trigger true-feature distance (TRIG-20) is the engagement the trigger pull consumes, so it is the per-sample value. Nut-on-sear is exported as the sim's single latch value, marked `held`.
9. **Item 5 changes shot_dynamics (1.2.0 → 1.2.1).** The value existed only in the model's history. Exporting it at the source was the fix the spec asked for. The TWIN-1 byte-identity tests skip on the version move as designed; `px2_twin/twin/test_twinchk.py` keeps that check alive, with only the named additions removed.

## Tests changed (each where the old line encoded the stale value)
- `px2_twin/effort/test_rows_hand.py`: the lever's governing row is now `crank_pin_bending_dowel` (DESIGN_LOCK §4 12-04 06:45).
- `tests/test_twin_consistency.py`: dry-fire `v_nock_mps` is now checked against the sim's `v_nock_mps` (it was checked against `v_bolt_mps`, the 0.0 of item 5). The new `sear_trigger_engagement_mm` scalar is mapped to the frame's `corner_true_st_mm`.
- New: `px2_twin/twin/test_twinchk.py` (items 1–3, 5–8, engine identity), `tests/test_validation_run2.py` (item 4 crediting).

## For the coordinator
- `data/validation.json` was seeded at main's HEAD before this branch's commits. After TWIN-CHK's audit and merge, run `python -m px2_twin.core.validation seed` once so that its changed files (carriage_statics, shot_dynamics, string_opt `build_pick.py`) are credited.

## Second session (continuation)
- `test_engine_output_identical_but_for_twinchk_additions` failed: the new PASS row is also counted in `summary.pass_count` (38 → 39 on `frozen_2026_11_29`, checked by diffing the engine dump against main's). The test now removes that count with the row; no other byte differs.
- The TBD numbers above were filled from the service's own cycle models (p2_pick, default EA, timeline bolt).
