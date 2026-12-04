# Audit TWIN-6 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T05:25:50+01:00, branch `run2/TWIN-6`.

I've finished the review. Verdict: **PASS-WITH-NOTES**.

**Scope.** The branch changes only `px2_twin/api/server.py`, `px2_twin/sims/shot_dynamics/sim.py`, the new `px2_twin/twin/service.py` and its tests, and `docs/handoffs/TWIN-6.md`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed, and `tests/test_api.py` is untouched.

**Acceptance lines**
- **Reference shots:** `tests/test_twin_api.py` compares the API answer with `run_build` + `CycleModel` computed directly:
  - For 250 gr and dry fire, every field of the payload is compared.
  - For 154 and 400 gr, the shot row is compared exactly and the payload against a direct `simulate` call.
  - For 300 gr, the row and every launch and after-shot sample are compared against a direct `simulate` call.
  - A test checks that changing the bolt mass leaves every sample before launch unchanged.
- **No physics in the service:** `service.py` imports no numeric library, and a test checks it reaches the sims only through `family_setup` and `rerun_shot`.
- **Limits, lock and cache:** bolt mass 100–600 whole grains and EA in 75 / 300 / 1200 kN are enforced, with 400 on a bad request. One lock serialises every solve. Answers are cached in memory and on disk under `scratch/twin_cache/`. The server answers 202 with progress while warming.
- **Refactor:** `family_setup` and `simulate_kwargs` are pulled out of `ShotDynamicsSim.run` and compute the same thing as before, and `run` now calls them.
- **Calibration:** `build.py` calls `shot_dynamics.run` with no calibration, so the warm-up passing `None` gives the same family as the run.

**My own sanity check on the 300 gr result.** I fitted v²(m + m_eff) = constant to the run's 250 gr (41.177 m/s) and 400 gr (33.262 m/s) rows. That gives an effective extra moving mass of about 2.06 g. It predicts 37.95 m/s at 300 gr, against the reported 37.993 m/s, a gap of about 0.1 %.

**Physics checks**
- **E_shot held fixed when EA changes:** correct. In `run` the shot energy comes from a draw_force probe with a rigid string, before EA enters at all.
- **EA 1200 kN gives a faster bolt (42.145 vs 41.177 m/s):** a stiffer string loses less energy to stretch, so this is the right direction.
- **Recorded facts:** every number appears in `docs/handoffs/TWIN-6.md`. Speeds are labelled simulated and times measured, both correctly.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Disk answer cache key includes service/contract/shot_dynamics version and run_build's cache key, but not a hash of shot_dynamics code: a change to simulate/_row/timeline without a version bump would serve stale answers from scratch/twin_cache/answers/. Same convention as TWIN-1; worth a line in the handoff.",
    "n=None returns ~1660 samples; with include_shapes=True this is a very large payload and is not refused or capped. Acceptable for now (listed under Still missing).",
    "_answers and _builds are read outside the state lock; fine under CPython's GIL, but warm_in_background writes _errors without the state lock too. Harmless at one solve at a time.",
    "Independent check: fitting v^2(m+m_eff)=const to the run's 250 gr (41.177) and 400 gr (33.262) rows gives m_eff ~2.06 g and predicts 37.95 m/s at 300 gr vs the reported 37.993 (0.1 %); EA 1200 > EA 300 speed is the expected direction."
  ],
  "summary": "Checked the diff (refactor of run into family_setup/simulate_kwargs computes the same as before, rerun_shot uses the same simulate/_row/timeline), the test coverage of every acceptance line, calibration parity with build.py, E_shot independent of EA, protected paths untouched, and the recorded facts against the handoff; a hand fit of the 250/400 gr rows reproduces the 300 gr speed within 0.1 %. PASS-WITH-NOTES."
}
```
