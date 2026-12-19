# SHOT-REAUDIT: re-audit shot_energy after LIMB-TWIN's limb-frame change (coordinator 12-19)

## Why
`tests/test_validation.py::test_real_shot_energy_mesh_edit_drops_the_flag` fails on main. The validation registry
reports shot_energy `changed`, with the reason "code: px2_twin/sims/shot_energy/sim.py changed since audit BAL-02".
LIMB-TWIN (merge 50652c0a, session-3 commit cc2c28a7, Tier 1, so not audited) changed `ShotEnergySim.run()` to build
the mass model and virtual mass in draw_force's limb frame (`draw_force.sim.limb_frame_cad`, TipGrip on crown_tpu).
The quick merge run skipped this slow test. The coordinator's decision: **the validation system is right. Do not
change the test.** Re-audit the new code and record the audit over BAL-02.

## Job
1. **Audit the change.** Read `git show cc2c28a7`, LIMB-TWIN's handoff (`docs/handoffs/LIMB-TWIN.md`, decision 13 on
   the shot frame error) and BAL-02's audits (`ops/audits/BAL-02.1-4.md`, `docs/ballistics/masses.md`,
   `shot_energy/study.py`). Check the physics: is the limb frame the right one for the masses and the virtual mass?
   Note that `cad.hook_pin_y_B` is still read from the original `cad`. Is that right?
2. **Numbers.** Compare the energy and speed numbers (E_shot, KE_bolt, v at 154 / 250 / 400 gr, virtual mass) against
   BAL-02's recorded values, on the build BAL-02 used (frozen_2026_11_29) and on p2_sized / p2_pick. Make an old -> new
   table and explain every change. A move that the frame change does not explain is a finding.
3. **Record the audit** so that the registry (`data/validation.json`, `px2_twin/core/validation.py`) shows shot_energy
   `audited` again, credited to SHOT-REAUDIT, in an honest way. Facts to know first:
   - Run 2 audits credit only the `px2_twin` files their own branch changed (`_run2_tasks`, `seed`, TWIN-CHK item 4 /
     decision 7). A re-audit branch that does not touch `sim.py` is not credited by `seed`.
   - `record()` refuses a task with no PASS report `ops/audits/<ID>.<n>.md`. The auditor writes that report at audit
     pass. `ops/` is protected, so you never write it.
   - `test_real_registry_hashes_are_the_audited_bytes` requires each credited hash to be the blob at the audited
     commit. Nothing updates the registry automatically at merge (run2/README).
   Find the cleanest honest route. Do not make an empty or cosmetic edit to `sim.py` just to get credit. A real fix, or
   a comment that records the audited frame choice, is fine. A small addition to `validation.py` that lets a Run 2
   task vouch for files it re-audited without changing them is fine too, if it stays strict (a PASS report, the bytes
   at its audited commit) and has its own test. The goal: main's registry is right after this task merges, with no
   step left for the coordinator. If one post-merge step (`seed` / `record`) cannot be avoided, say so in the
   handoff's first line, with the exact command.
4. The same commit also changed `px2_twin/sims/bolt/sim.py` and `px2_twin/sims/shot_dynamics/build.py`. Run
   `python -m px2_twin.core.validation status` and say what it shows for bolt and shot_dynamics. If this same change
   makes either one `changed`, audit it here too, the same way.
5. **If the new code is wrong:** fix it in the twin and show old -> new numbers. If a fix moves a design number
   (DESIGN_LOCK, a verdict or margin class), stop with `needs_human`: one plain card with the numbers and one cheap
   picture.

## Rules
- `tests/test_validation.py` passes **unchanged**. No test edits, no threshold or tolerance changes.
- Never mark anything "validated" (that means bench-tested). The register says "audited".
- Twin look unchanged (locked since 12-09).

## Handoff
`docs/handoffs/SHOT-REAUDIT.md`: one plain line first (is the new frame right, and is shot_energy audited again), the
old -> new numbers table, how the audit is recorded, and ## Decisions.
