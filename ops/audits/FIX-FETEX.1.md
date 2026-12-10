# Audit FIX-FETEX #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T11:00:28+01:00, branch `run2/FIX-FETEX`.

I recommend **PASS-WITH-NOTES**. Both fixes hold up and the one threshold change was authorised by Gabriel himself.

**Scope.** The branch changes four files: `cycle_adapters.py`, `cycle_smooth.py`, `fe_check.js` and the handoff. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.

**First cause (speed).** The new cushion-pose code from TWIN-COCK cost about 21 s per 300 gr timeline, which pushed the self-test past its 600 s wait. The fix builds the closer-rod path once per model and vectorises the nearest-segment search.
- I checked that the answers are unchanged. On the real path from the stow sim (`asbuilt_2026_12_01_gabriel_limits`, 361 points), the old loop and the new search agree on 5000 random poses with a difference of exactly 0.
- On random coarse paths with sharp bends they can disagree when two segments are exactly the same distance away. This doesn't happen on the real dense path.

**Second cause (hot-spot check).** The tolerance went from 0.95 mm to 2.5 mm. The frozen acceptance line says no threshold may change, but `DESIGN_LOCK` section 5 records Gabriel's own 12-10 answer "Fix-fetex : A" allowing exactly this edit in this task. The commit quotes that paragraph, and the sign check and every other key and wait are unchanged. So this is not an unauthorised weakening.

**My own check of the main result.** From the pin and hot-spot travels in `scratch/fetex_run3.log`, the diff at sample 107 is |−32.501 − (−33.681)| = 1.18 mm, under the 2.5 mm tolerance. The log also shows `sample_step_ratio` 1.145 and exit 0, which matches the handoff.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The 0.95 -> 2.5 mm hot_spot_ok tolerance contradicts the frozen acceptance line 'no threshold changed', but DESIGN_LOCK section 5 (Gabriel 12-10, 'Fix-fetex : A') authorises exactly this edit in this task. The commit quotes the paragraph and nothing else in the check changed, so it is not a weakening.",
    "cushion_poses: an exact distance tie at a shared vertex can break differently now (np.hypot vs math.hypot rounding). On random coarse paths with sharp bends this flipped the angle; on the real 361-point stow path, 5000 random poses gave a difference of exactly 0. Harmless here; worth knowing if the path is ever made coarse.",
    "The acceptance asked for main vs 53aba6ef9d; no browser run on 53aba6ef9d was done. The cause rests on a cProfile that attributes 21 s per 300 gr timeline to TWIN-COCK code by name. That is convincing, and the handoff says the comparison was not run.",
    "sample_step_ratio was 1.145 against the 1.15 limit under load (1.111 and 1.116 in earlier runs). This is the known load-sensitive key and was not changed, but a loaded merge run may flicker on it. The 600 s wait on a cold build under load is also unproven, as the handoff says."
  ],
  "summary": "Verified the diff (no protected files touched), the section 5 authorisation for the 2.5 mm tolerance, bit-identical cushion angles on the real 361-point stow path over 5000 random poses, and the hot-spot diffs 0.545/1.18 mm with sample_step_ratio 1.145 and exit 0 in fetex_run3.log. Both causes are explained by numbers and fixed in code. PASS-WITH-NOTES."
}
```
