The twin's latch and its Play toy now run the sear stop Gabriel approved on 12-19: the stock 1.4 mm spring, the 7075 sear's real mass, and the sear stopping on the printed 98A block instead of the round sleeve.

# TWIN-SEAR-1219: the twin's latch sim and Play toy on the approved sear stop (2026-12-20)

Spec `run2/specs/TWIN-SEAR-1219.md`; decision Gabriel 12-19 ~20:55 "Yes, apply all (Recommended)"
(`run2/lock/7_order_and_later.md`). No CAD opened, no limit or tolerance changed, nothing deleted.

## Every changed input, with its source and label
One file holds them, written by one script: `python docs/twin/TWIN-SEAR-1219/sear_inputs.py` ->
`data/twin/builds/p2_sized_sear_stop.json` (each entry carries its source, its label and the old value).

| input | old | new | source | label |
|---|---|---|---|---|
| sear spring closing torque at the latch (latch_contact `sear_spring_torque_Nmm`, constant) | 15.0 N·mm (preset `trigger_v3_candidate`, a Run 1 placeholder) | **41.8 N·mm** (middle of the bench band 40.5-43.1) | bench sheet Part D item 8, SEAR-CAD `spring_s18.json` | assumed |
| spring | 1.2 mm, OD 6 (TRIG-HW curve, 28.1 N·mm at latch in the release model) | stock d 1.4 / OD 7 / 3 turns / 180° legs, Amazon.fr B0CZYLVJ4M (P02 variant B0CZY5CYMH) | SEAR-CAD s18, HW-LIST5 | assumed (stock part) |
| spring rate | 8.09 N·mm/deg (1.2 mm stock spring; TRIG-HW curve in the release model 9.25) | **12.846 N·mm/deg** | coil formula, E 206 GPa (`sear_session4.rate_sig`) | assumed |
| legs S1 / S2 | 5.5 / 7.0 mm (CAD; S1 cut to 7.0 on the bench) | **9.4 / 7.0 mm** | SearSpring as saved (SEAR-CAD s20) | from CAD |
| installed included angle | 198.6° | **192.0°** (the wire model gives 192.4, the HW-LIST5 jig 192.4) | A. Slider (SEAR-CAD s20, SEAR-ASM) | from CAD |
| pin D (coil) | B(-208.0, 12.0) | **B(-210.50, 12.25)** | six slider plates (SEAR-CAD s21 edit 2; CAD-RESYNC `fe_steps.json`) | from CAD |
| spring closing curve over the sear's opening (release replay) | TRIG-HW curve | SEAR-CAD's wire model at the new coil axis, tuned to 41.8 at the latch; tracked to 29.5° open, held at 103.8 N·mm past it | `sear_session4.track/tune` | simulated 2D on assumed spring data |
| sear mass | 5.56 g (4140) | **2.663 g** (7075-T6, 947.529 mm³ × 2.81) | Sear.SLDPRT 12-19 (SEAR-CAD s21), STEP read-back (CAD-RESYNC-1219) | from CAD (density assumed) |
| sear inertia about its pivot | 2.626e-7 kg·m² (4140 body only) | **3.258e-7 kg·m²**: 7075 body 0.861e-7 + roller bush, axle, 9 needles, nose dowel (roller and needles at their centre only: they spin free) | 12-20 export meshes (mesh set px2_2026-12-20), volume integrals | from CAD (densities assumed) |
| sear stop | Ø2 pin + round sleeve, hard, 34.69° open, K 1.5e7 N/m at 5.33 mm | **flat lug on the StopBlock98A**, first contact **33.4° open**, law M = E_c·W·I2·sin(Δθ), W 8.1, I2 58.009 mm² (drawn block profile), E_c 66.9 MPa in Play (band 42.3-200) | SEAR-CAD s17/s18 (`flatface_s18.json` real_b2.5), SEAR-ASM (−33.4° read in CAD) | law estimate, E_c assumed |

Where each enters: the latch sim (`px2_twin/sims/latch_contact/sim.py`) is quasi-static and reads only the spring's
torque at the latch (`LatchSpec.sear_spring_torque_Nmm`): `data/twin/builds/p2_sized.json` latch `sear_spring` sets it
(applied in `px2_twin/twin/build.py build_design`, after the base preset's copy). The sim has no slot for pin D, the
sear's inertia or the stop (its −45° sear swing limit is a geometric bound, not the stop; the block is compliant): those
enter the Play toy's release replay (`px2_twin/toy/toy_trigger.py sear_stop_setup`, read by `release_replay` and the
reflected-inertia bound), which runs `docs/trig_stops/release_model.run` with them (bit-for-bit check kept).
`toy_trigger_loads.py` and `trigger_model.py` read the spring through the build's design (no other spring or stop
there). The build's cache key now also hashes the inputs file, so every pack re-bakes when it changes.

## Latch rows, old -> new (p2_sized, latch_contact, simulated)
`scratch/twin_sear/rows.py` on `run_build("p2_sized")` (old = the cached build before this task, new = this branch);
F_string 368.8 N, μ 0.15 / μ_st 0.005 (the build's own case). Labels: simulated (2D latch twin); spring torque assumed.

| row | old (sear spring 15.0 N·mm) | new (41.8 N·mm) | change | limit / rule |
|---|---|---|---|---|
| pull, peak finger force (`peak_trigger_pull_N`, governing model statics) | 12.40 N | **12.29 N** | −0.11 N | 15-45 N window (the twin's p2_sized pull was already under 15 before: unchanged by this task, see ideas) |
| break (= creep, `sear_break_deg`) | 3.529° | **3.553°** | +0.024° | R7 2-4°: margin 0.45° |
| hold (`trigger_neutral_angle_deg`, R6) | −4.5° | **−4.5°** | 0 | ≤ −2°: margin 2.5° |
| min self-hold friction | 0.0 | 0.0 | 0 | — |
| latched N_ns / N_st | 589.5 / 213.8 N | 589.5 / **211.2 N** | 0 / −2.6 N | — |
| nut-sear Hertz | 1486.6 MPa | 1486.6 MPa | 0 | 3000 |
| min push angle (cocking) | 35.83° | 35.83° | 0 | — |
| captured / released | yes / yes | yes / yes | — | — |

Sensitivity over the bench band 40.5-43.1 (2.6 N·mm): by the 26.8 N·mm step above, about ±0.01 N on the pull and
±0.002° on the break (linear estimate; the two band-end builds were started and stopped for time, 25 min each on the busy
PC). SEAR-CAD / CAD-RESYNC-1219 found the same smallness on the latch twin (pull ≤ 0.03 N for 3.9 N·mm). The sear
spring barely enters the latch rows: far from every limit, so no further sensitivity pass (rule 2).

## Release replay (Play's nut and sear after the break), old -> new (simulated; release model, no friction)
`scratch/twin_sear/release_cmp.py` (one-off comparison, both through `release_model.run`):

| case | sear energy at the stop (J) | sear deepest opening (deg) | sear stop load | nut energy at its stop (J) |
|---|---|---|---|---|
| 368.8 N (the build's latched force), 154 gr | 0.119 -> 0.130 | 36.03 -> **38.42** (room end 48.5) | 1869 N on the pin -> 2752 N·mm on the block, strain 0.19 | 0.072 -> 0.050 |
| 408 N, dry | 0.163 -> 0.163 | 36.26 -> 39.05 | strain 0.22 (cap 0.40) | 0.048 -> 0.040 |
| 600 N, dry | 0.313 -> 0.342 | 36.87 -> 41.68 | strain 0.32 (cap 0.60) | 0.127 -> 0.115 |

At Play's nominal 66.9 MPa. SEAR-CAD's design rows (soft end 42.3 MPa, its own design energies 247 / 428 mJ) stay the
ones judged: strain 0.349 / 0.460, deepest −42.5 / −45.4°; this replay is a display, its energies a little lower because
its rigid-body model hands the sear less than SEAR-CAD's design energy.

## Toy packs
Re-baked by their own builders (`get_pack`, the build key changed): p2_sized cocking, latch, trigger and trigger_loads (key a6cb2cad41aa), p2_pick cocking (its key moved with the code fingerprint); cache under `scratch/twin_cache/`, nothing committed. T-grid / T-port / T-step / T-state and every
tolerance unchanged (no edit in `toy_pack.py`, `toy_shot_pack.py`, `toy_latch.py`, `trigger_model.py`).
`TRIGGER_PART_VERSION` 1.0.0 -> 1.1.0; the pack's manifest `release_replay.sear_stop` records the inputs and the
block result (deepest angle, peak moment, strain).

## Effort rows (`px2_twin/effort/rows.json`, part `sear_stop`, mode `cases`)
| row | cases (source value) | allowable | worst u | source, label |
|---|---|---|---|---|
| `sear_stop_lug_408` | stiff Gent 218.1, stiff secant 292.4 MPa | 369.8 (7075, 25k) | 0.79 | `flatface_fe_s19.json` (CalculiX on the CAD read-back), simulated |
| `sear_stop_lug_600` | 287.0, **375.6** (converged s20f) MPa | 460 (yield) | **0.82** | same |
| `sear_stop_backer_408` / `_600` | 5 moduli, up to 293.8 / **387.0** MPa | 369.8 / 460 | 0.79 / **0.84** | `flatface_s18.json` pick, hand (until FE-PLATES-1219) |
| `sear_stop_block_strain_408` / `_600` | soft Gent **0.349 / 0.460** ... stiff secant 0.161 / 0.212 | 0.40 / 0.60 | **0.87** / 0.77 | `flatface_s18.json` blocks real_b2.5, law estimate |

Each row's cases are re-read from its source by `test_effort.py` (new derive kind `cases_json`). They answer only at a
named sear-stop case (`effort_timeline.PHASE_MAP` entry "the sear stop's named shot cases only"): no timeline sample is
one, so they colour nothing on the timeline. **Sleeve rows:** the effort tables never had a row for the SearStopSleeve
or the stop dowel (checked: `rows.json`, `rows_hand.json`, their `no_model` lists), so there was nothing to mark
superseded; nothing deleted.

## Look (tag twin-look-2026-12-09)
- `looks.js` REAL_RULES: `StopBlock98A` -> the existing `tpu` look, `BackerBar7075` -> the existing `al7075` look (in
  mesh set px2_2026-12-20 they were material class "unassigned", which shows magenta). No new colour, no new UI element.
- The default view is unchanged: `p2_sized` still opens on mesh set px2_2026-12-17 (`meshes/index.json`, CAD-RESYNC-1219
  kept the builds there because the FE fields are baked on it), which has the old sleeve; the new parts show when the
  12-20 set is selected. Switching the build's mesh set is not this task's (FE fields).
- No option added. test_perf.py not run this session (see Next steps); nothing it counts was touched (no mesh, no material, no UI element on p2_pick's default view).

## Tests
Run with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest`, one at a time:
- `px2_twin/effort` (test_effort.py + test_rows_hand.py): all passed; `px2_twin/twin/test_effort_timeline.py`: 3 passed.
- `px2_twin/sims/latch_contact/test_chk1.py tests/test_line_endings.py`: 6 passed.
- `px2_twin/twin/test_toy_latch_pack.py px2_twin/twin/test_toy_pack.py`: 17 passed (packs re-baked by their builders).
- `px2_twin/web/3d/ws_v/a/test_va_look.py::test_every_cad_part_has_a_cad_appearance`: passed.
- `px2_twin/web/3d/test_toy_trigger.py` alone: 3 passed (continuation session, packs from the cache).
- `px2_twin/web/3d/test_perf.py` alone: 6 passed (counters unchanged).
- Final run of `tests/test_line_endings.py px2_twin/sims/latch_contact/test_chk1.py px2_twin/twin/test_toy_pack.py
  px2_twin/twin/test_toy_latch_pack.py px2_twin/effort/test_effort.py`: 230 passed, 0 failed.
- Merge fix (12-20): `tests/test_twin_api.py::test_builds_lists_the_definitions_with_notes` and
  `::test_cache_memory_disk_and_timings` 2 passed (alone); `test_toy_pack.py test_toy_latch_pack.py test_effort.py`
  224 passed (cold packs, loaded PC: 26 min fixture setup); `test_line_endings.py test_chk1.py` 6 passed.

## Decisions
- **Sear spring at the latch = 41.8 N·mm, the middle of the bench band 40.5-43.1.** Alternatives: SEAR-CAD's nominal
  design row 39.16 (below the band the bench accepts), either end of the band. The twin should model the spring as it is
  accepted on the bench; the band's ends are run as sensitivity (latch rows above). Was 15.0, a placeholder the old
  spring never had either (its band was 39.16-43.1).
- **The latch sim's code is not changed.** It is quasi-static with a constant sear torque; pin D, the rate, the legs and
  the installed angle enter through that torque (they set it), the inertia and the stop through the release replay.
  Giving the sim an angle-dependent spring or a compliant stop would be a new model (and a new sim version for every
  build) for rows that move by hundredths of a newton. Its −45° sear swing bound stays (a rigid stop at 33.4° would
  falsely jam a compliant block).
- **Sear inertia includes the steel parts that turn with it** (bush, axle, needles, nose dowel; 2.4e-7 of the 3.26e-7),
  as SEAR-CAD's stop energies did (its I_total 3.296e-7). The old twin value counted the 4140 body only.
- **Play's block modulus = nominal Gent 66.9 MPa**, the band recorded in the pack; the judged rows stay SEAR-CAD's at
  the band's ends (effort rows). Elastic, as the replay's other contacts.
- **Spring curve past 29.5° open held constant (103.8 N·mm).** Today's run of SEAR-CAD's wire model tracks the leg only
  to 29.5° (spring_s18.json recorded −51°; see ideas). The spring's work from 29.5 to 41.7° is about 22 mJ against
  130-340 mJ at the stop: negligible for the replay, checked by size.
- **Test edit, `px2_twin/effort/test_effort.py`:** the allowables whitelist gains SEAR-CAD's 369.8, 460, 0.40, 0.60 and
  `derive_cases` gains the `cases_json` kind that re-reads the new rows' values from their sources. Both are what the
  acceptance's new effort rows need; no existing row, tolerance or check changed.
- **Sear colour left as 4140 steel** in `looks.js`: the sear is 7075 now, but `test_va_look.py` pins "Sear": "steel4140"
  and no rule here authorises that pin change (idea below). New parts only.
- **Merge fix (12-20):** the inputs file `data/twin/builds/p2_sized_sear_stop.json` sits next to the build definitions,
  so `list_builds()` took it for a build and `/api/twin/builds` failed on its missing `ea_kN`
  (`tests/test_twin_api.py::test_builds_lists_the_definitions_with_notes`). `_sear_stop` is added to
  `build.DATA_SUFFIXES`, the same way `_latch_spec` and `_lever_profile` are kept out. Moving the file instead would
  change the cache-key path and the sources already cited; the suffix disturbs less. The builds listed are again
  p2_pick, p2_pick_strbal, p2_sized. `test_cache_memory_disk_and_timings` failed once on a cold cache (25.7 s new
  mass) while the full API file ran, then passed alone.

## Ideas (not acted on)
- The Sear's look and drift label still say 4140 (`looks.js` "steel4140", pinned by `test_va_look.py`; `latch.sear_material_name`,
  `tests/test_drift.py`): the sear is 7075-T6 since 12-17. A correction task with Gabriel's word on the pin.
- `docs/sear_cad/spring_s18.json` does not reproduce in today's code: `sear_session4.track` at the new coil axis stops at
  29.5° open (the JSON records −51°), so its cocking-balance rows over 29.5-48.5° are not re-runnable now (SEAR-MARGIN's input).
- The twin's p2_sized latch (TRIG-FIX geometry) shows a 12.3 N peak pull, under the 15 N floor, while SEAR-CAD's latch twin
  (OD 7 bush, lobe trim) gives 18-25 N: the build's latch spec is not SEAR-CAD's design point yet.
- Switch p2_sized to mesh set px2_2026-12-20 once the FE fields are re-baked on it, so the new block and bar show by default.
