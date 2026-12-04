# Audit TWIN-1 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T01:15:02+01:00, branch `run2/TWIN-1`.

**Verdict: PASS-WITH-NOTES.** TWIN-1 meets every acceptance line, and I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

**What the branch changes**
- Only one existing file is edited: `px2_twin/sims/shot_dynamics/sim.py`. The new `cam_polylines=None` argument is additive, the version moves 1.0.0 → 1.1.0, and the default path is unchanged.
- Everything else is new.
- `TwinEngine`, `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` and the existing tests are untouched.

**Engine unchanged.** I unpacked a `git archive` of `main` into scratch and ran `TwinEngine().run` on `frozen_2026_11_29` and `cad_baseline` there and on HEAD. All four hashes match each other and match `engine_reference.json` (`19e37d4a…09768`, `50f5b2d0…08a6`).

**Reproduction.** I loaded `run_build('p2_pick')` and compared it with the two files myself:
- **STR-03** (`build_pick_metrics.json`): stored energy and every force agree to ≤5.2e-7 relative. The handoff explains the residual (`delta_Lp` is rounded in the preset).
- **BAL-04** (`after_shot_pick.json`): E_shot 15.067706 J and the speed, Tp, Ts, axle and clamp values for 154, 250 and 400 gr and dry fire are bit-identical.
- **Checks:** the counts (44 PASS, 6 WARN, 3 FAIL) and the latch figures in the handoff are what the result holds. Those figures are: captured and released, latched x −182.863, minimum push 32.93°, N_ns 533.7 N, N_st 193.4 N.

**Inputs are the real ones.** The committed `p2_pick_latch_spec.json` equals `tn_latch.steel_spec()` except for its `note` field. The definition's values (−183.135, 3.5236, 1.25, cam D, EA 300 kN, pivot z 16.0) each name the handoff they come from, and nothing is tuned.

**My own check on the seams.** I re-ran the draw_force probes:
- latched x −182.863 gives 14.978 J (−0.60 %);
- nut kink 3.4236–3.4486 gives 15.045–15.051 J;
- the two together give 14.956–14.961 J.

All are below 1 %, so none changes a pass/fail or a margin.

**Hand estimate.** 154 gr (9.98 g) at 50.22 m/s is 12.58 J, which is 83.5 % of E_shot. That is plausible.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 2 says the two seams together give 'both 14.956 J (-0.74 %)'; the probes give 14.956 J (nut 6.60 mm, kink 3.4236) to 14.961 J (6.65 mm, kink 3.4486). Wording only: write it as 14.956-14.961 J.",
    "latch_convergence FAILs: at half step the min push angle moves 32.93 -> 35.83 deg. Both are about 4x the 8.53 deg limit, and break, N_ns and N_st are identical at both steps, so it does not matter for the pick. A finer-step latch run would close it.",
    "latch_contact min_pin_gap is -0.0035 mm (a PASS). That is far below what the CNC holds; noted only.",
    "The engine byte-identity test skips (does not fail) once a sim version moves (Decision 6). Reasonable, but a later sim bump silently drops this guard unless that task records a new reference.",
    "EA 75 / 1200 kN band runs are listed in the definition but not run by run_build. The handoff says so; this is not in TWIN-1's acceptance."
  ],
  "summary": "Independently rehashed TwinEngine output on main (git archive) and HEAD (identical, equal to the reference), compared run_build values to both STR-03 and BAL-04 files (<=5.2e-7 and exact), checked the latch spec against tn_latch.steel_spec(), and re-solved the seam probes (14.978 / 15.045-15.051 / 14.956-14.961 J). Only one existing file got an additive edit, no protected path touched; PASS-WITH-NOTES."
}
```
