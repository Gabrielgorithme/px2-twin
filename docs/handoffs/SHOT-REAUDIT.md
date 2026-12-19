# SHOT-REAUDIT: LIMB-TWIN's new shot frame is right (no fix, no design number moves); shot_energy is recorded as audited by SHOT-REAUDIT in data/validation.json, and no command is left after the merge (coordinator 12-19 applied option (a): the pre-audit targeted runs deselect `test_real_registry_names_passed_audits`, the merge full suite checks it)

## What was audited

`git show cc2c28a7` (LIMB-TWIN session 3, Tier 1): `ShotEnergySim.run()` builds the mass model and the virtual
mass on `limb_frame_cad(design, cad)` instead of the snapshot `cad`. `limb_frame_cad` returns the snapshot unchanged
unless `limbs_strings.root_model == "crown_tpu"`. With crown_tpu it returns the snapshot with TipGrip's limb:
free 212 mm and axle (10, 7.76), instead of free 182 and axle (40, 7.76).

**The physics is right.**
- `virtual_mass` takes the tip frame from draw_force's own points: the axle offset is recovered from `limb_xy[-1]`, the
  free-length end draw_force solved. On crown_tpu, draw_force always runs on `TipGrip()` (`_solve_raw`,
  `root is None and tip is None` and crown_tpu, every entry point). Its limb is 212 mm long: the arc length of
  `limb_xy` at full draw is **211.99 mm** over 36 stations on p2_sized, and 182.00 mm over 31 stations on the rigid
  builds (simulated).
- The mass model measures `tip_rest_com_local`, `limb_tip_rigid_length` and `limb_free_mass_per_side` from
  `axle - axle_offset_local`. Those have to start at the same end as draw_force. With the snapshot frame they started
  30 mm inboard. So the tip rest (CoM (40.0, 2.58) from that end) and the 50 mm rigid tip were placed 30 mm outboard of
  their real positions on draw_force's limb. Also, the free-limb trapezoid weights spread 182 mm of mass over a 212 mm
  arc.
- New frame, p2_sized: tip-rest CoM (10.0, 2.58), the same point relative to the axle. Rigid tip 20 mm / 10.99 g, free
  limb 212 mm / 116.52 g. **Limb mass per side 127.51 g before and after.** The axle and the parts are unchanged; only
  the end they are measured from is now draw_force's.
- This is the same transformation BAL-01/BAL-02 already audited as the "grip case" (`masses.cad_grip_variant`:
  free length + shift, axle offset − shift, shift = the 30 mm the CAD clamp leaves ungripped). LIMB-TWIN made it the
  nominal case because draw_force now really runs on that grip.
- **`cad.hook_pin_y_B` read from the original `cad`: right.** It is the hook pin's height in the riser frame B, not a
  limb quantity. `limb_frame_cad` changes only `cad.limb`, so `cad_m.hook_pin_y_B == cad.hook_pin_y_B` (5.352 on every
  build, checked). Reading it from either object gives the same number.
- Rigid builds (frozen_2026_11_29, p2_pick, p2_pick_strbal) are bit-identical. The function returns the same object,
  and the old/new outputs compare equal field by field.

## Numbers, old frame → new frame (same code, same draw_force output; simulated, masses assumed)

Script: `scratch/shot_reaudit/compare.py <frozen|p2_pick|p2_sized>` (wraps `ShotEnergySim.run` inside the engine or the
twin build and runs it twice, once with `limb_frame_cad` as identity). EA 300 kN, ζ 0.05.

**frozen_2026_11_29 (BAL-02's build) and p2_pick: old = new, bit-identical.** Against BAL-02's recorded values
(`docs/ballistics/shot_energy.md`, audit BAL-02.4):

| frozen_2026_11_29 | BAL-02 recorded | today (old = new) | why different |
|---|---|---|---|
| E_shot J | 19.497 (CORE-04 x −183.126) / 19.50 (plugin) | 19.501 (latch_contact x −183.135) | latched x of the plugin, as BAL-02's doc says |
| 154 gr v m/s / KE J / eff | 57.5 / 16.48 / 0.846 | 57.49 / 16.49 / 0.8455 | same; KE +0.01 J from the latched x above |
| 250 gr | 47.27 / – / 0.928 | 47.27 / 18.10 / 0.9283 | none |
| 400 gr | 38.1 / 18.81 / 0.965 | 38.10 / 18.81 / 0.9647 | none |
| m0 g / bow mass at full draw g | 0.485 / 160.6 | 0.4854 / 160.57 | none |
| dry fire m/s / Tp peak 154 gr N | 147.4 / 1147 | 147.37 / 1148 | latched x (as above) |

p2_pick (rigid, E_shot 14.852 J): 154 / 250 / 400 gr = 49.42 m/s 12.18 J / 40.98 m/s 13.60 J / 33.20 m/s 14.28 J,
old = new.

**p2_sized (crown_tpu, the only build the change touches):**

| p2_sized | old frame (snapshot) | new frame (draw_force's) | change |
|---|---|---|---|
| E_shot J (latched x −182.863) | 15.346 | 15.346 | 0: energy is draw_force's, untouched |
| bow mass referred to the nock at full draw g | 109.13 | 80.60 | −26 %: tip rest 45.67 → 31.18 g, rigid tip 23.93 → 7.78 g, free limb 12.80 → 14.91 g, cam 24.41 unchanged |
| bow mass at 60 mm draw g | 20.31 | 15.34 | same cause |
| m0 g (string share at brace) | 0.527 | 0.522 | limb terms vanish at brace |
| dry fire nock m/s | 113.6 | 120.9 | lighter referred mass |
| 154 gr v m/s / KE J / eff | 48.92 / 11.94 / 0.778 (reference) | 50.74 / 12.85 / 0.837 (reference) | +0.91 J: less kept in the tips |
| 200 gr | 44.55 / 12.86 / 0.838 (reference) | 45.24 / 13.26 / 0.864 (closure) | the closure's domain now holds at 200 gr |
| 250 gr | 40.24 / 13.12 / 0.855 | 41.42 / 13.89 / 0.905 | +0.78 J |
| 400 gr | 33.26 / 14.34 / 0.934 | 33.62 / 14.65 / 0.955 | +0.31 J |
| Tp peak per half 154 / 250 / 400 gr N | 734 / 619 / 389 | 608 / 458 / 294 | smaller tip mass to stop |

Every move follows from the 30 mm shift of the tip bodies. The energy is unchanged, the referred mass is lower, and
so less energy is kept in the bow and strings at release. Nothing moves that the frame does not explain. The "old"
column was main's state only between LIMB-TWIN sessions 2 and 3, never at a merge: **main has computed the new column
since LIMB-TWIN merged (50652c0a). No twin number, check, verdict or DESIGN_LOCK value changes with this task**
(DESIGN_LOCK cites no shot_energy number). The 11 J floor check of shot_energy uses E_shot × 0.65 (9.97 J, WARN as
before), not this model's efficiency, so it does not move either.

**bolt and shot_dynamics (same commit):** both show `changed`, but they already did before cc2c28a7. bolt: bolts_v1.json,
guide_g.py, rail.py and others, changed by BOLT-G (12-05) and BOLT-NOCK (12-11). shot_dynamics: sections.py
(LIMB-CLEAN 12-10), past_brace.py (DRY-PAST 12-05), model.py and others. LIMB-TWIN only adds one reason each
(`bolt/sim.py`, `shot_dynamics/build.py`). Their lines are the same substitution and they are right for the same
reasons: bolt's launch block is identical to shot_energy's, and `solve_family` places `rigid_bodies` and
`referred_bow_mass_beta` on `cad_m` and solves draw_force through `_solve_raw` (TipGrip on crown_tpu). Re-auditing them
means auditing a dozen files from other tasks. That is outside this task, so they are not recorded here.

## How the audit is recorded

- `px2_twin/sims/shot_energy/sim.py` gets a comment that records the audited frame choice and the hook-pin answer,
  commit `bb0c31ec`. That is a real note, and it is also what Run 2's crediting rule needs: a Run 2 audit vouches for
  the files its own branch changed (`_run2_tasks`, `own_code_changes`). A later `seed` therefore credits sim.py to
  SHOT-REAUDIT by itself. No change to `validation.py` was needed.
- `data/validation.json`, shot_energy only (`scratch/shot_reaudit/register.py`, the entry `seed` gives after the merge).
  - sim.py has its new hash, task SHOT-REAUDIT. Every other file keeps BAL-02 (the script asserts their bytes are
    still BAL-02's).
  - New audits[0] is `{"task": "SHOT-REAUDIT", "audit_report": "ops/audits/SHOT-REAUDIT.1.md", "commit": "bb0c31ec…",
    "merged_as": null, "credited_by": "run2: its audited branch changed these files"}`.
  - The CAD record is taken at bb0c31ec (same snapshot hash, same CAD inputs).
  - `ops/audits/SHOT-REAUDIT.1.md` is the file `run2.py write_audit_file` writes at merge (first audit file for the
    id, so n = 1). `merged_as: null` is what `test_real_registry_audits_newest_merge_first` allows for audits[0].
- `python -m px2_twin.core.validation status`: **shot_energy audited (own True), SHOT-REAUDIT+BAL-02**. The chain is
  still blocked upstream by draw_force, latch_contact and stow_kinematics, which were changed before this task.
- **Tests on this branch.**
  - `test_real_shot_energy_mesh_edit_drops_the_flag`, `test_real_registry_hashes_are_the_audited_bytes` and
    `test_real_registry_audits_newest_merge_first` pass.
  - `test_real_registry_names_passed_audits` fails for one reason only: `ops/audits/SHOT-REAUDIT.1.md` does not exist
    yet. With that one report path left out, its two assertions hold for every other audit (checked inline).

### Why one test cannot pass before the merge (the card)
`run2.py` runs the targeted tests twice before the audit file exists: after the builder (line ~3683) and in the merge
before `write_audit_file` (line ~3089). The full suite comes after the file is committed. No honest registry state
satisfies `tests/test_validation.py` at those two points:
- **No SHOT-REAUDIT entry:** shot_energy is `changed`, so `test_real_shot_energy_mesh_edit_drops_the_flag` fails. That
  is today's main red.
- **SHOT-REAUDIT entry:** `test_real_registry_names_passed_audits` fails until the report file exists.

Both tests are right. The only gap is the order of the orchestrator's steps. I cannot write `ops/` or `run2/`, and the
test must not change.

## Decisions

1. **The new frame is accepted as written. No code fix.** Alternatives: revert to the snapshot frame (wrong on
   crown_tpu, as shown above), or read the frame from the draw_force output. The second is cleaner in principle, but it
   changes three sims and the output schema to reach the same numbers. Chose: keep LIMB-TWIN's code.
2. **Credit through a real comment in sim.py, not a new vouch mechanism in validation.py.** The spec allows both. The
   comment records the audited choice, and with it the existing rule (`seed`, `_run2_tasks`) credits SHOT-REAUDIT on
   its own, with no new code path to test.
3. **The registry entry is written on the branch, naming the report the orchestrator writes at merge.** The other
   option was to leave the registry alone and have `record` run after the merge. That leaves main red on the
   shot_energy test until someone runs it, and it fails the same targeted gate. The claim can only reach main together
   with a passed audit, because `run2.py` writes the report in the same merge train, before the full suite. The
   registry names `bb0c31ec`, the commit that changed sim.py, not the final tip, because a file cannot name the commit
   that contains it. The blob is the same, and a later `seed` would name the tip.
4. **bolt and shot_dynamics are not re-audited here.** This change did not make them `changed`; they already were,
   from other tasks' files.
5. **Stopped once with `needs_human`, for the coordinator.** This was not one of Gabriel's design questions. Ending
   `ready` would have sent the branch into automatic rework on a test no builder can make pass before the audit report
   exists. Coordinator 12-19 chose option (a) (queue commit f1968c25: the task's targeted tests deselect the test).
   Handed in `ready` with no further code change.

## Question for the coordinator (answered 12-19: option (a) applied)

![merge order](../cards/SHOT-REAUDIT_gate.png)

Let SHOT-REAUDIT's two targeted runs, the one before the audit and the one in the merge, skip
`tests/test_validation.py::test_real_registry_names_passed_audits`. For example, append
`--deselect tests/test_validation.py::test_real_registry_names_passed_audits` to the task's `tests` in QUEUE.json, then
`unblock`. The full merge suite runs after `ops/audits/SHOT-REAUDIT.1.md` is committed and checks that test in full.
Then nothing is left to run after the merge.
