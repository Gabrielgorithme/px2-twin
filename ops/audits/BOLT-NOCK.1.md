# Audit BOLT-NOCK #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T01:55:19+01:00, branch `run2/BOLT-NOCK`.

**Verdict: PASS-WITH-NOTES.** Nothing I checked would produce a wrong part, a wrong number or an unsafe mechanism.

- **Groove volume:** I integrated it myself. The cut is an R1.5 circle segment, 0.35 deep at the apex, run across the R1.25 round end of the 2.5 mm tab. It only bites where |y| ≤ 0.867, which matches the comment in the json. The result is 0.4929 mm³, against 0.493 in the twin and 0.494 in SolidWorks.
- **Complete masses:** From the rod masses in the handoff plus the fletch, I get 154.06, 250.01 and 400.08 gr. All three are within the ±0.5 % the acceptance allows.
- **Protected paths:** No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Latest change:** It adds only one paragraph to the handoff, explaining why the first merge failed. The browser tests timed out waiting for `p2_sized` to warm up (600 s limit). The paragraph changes no code, test or timeout.
- **Recorded fact (cold build 1098 s on the branch, 1099 s on main, "measured"):** The logs back it. `scratch/bn_cold/branch.log` shows 1098.1 s and `main.log` shows 1099.3 s, both made by the same `cold.py`, which runs `TwinService.warm` then `run_info` on a fresh cache. Both runs finished without an error. On the branch, `run_info` returns `display_pose`; on main it is null.
- **SolidWorks:** I did not re-open SolidWorks. For rebuild errors, configurations and the snapshot I relied on the handoff and the earlier live reading. My own check of the groove volume agrees with the SolidWorks figure.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The measured cold-build fact (1098.1 s branch vs 1099.3 s main) rests on scratch/bn_cold/branch.log, main.log and cold.py. scratch/ is git-ignored, so the evidence will not survive in the repo. The handoff describes the method well enough to repeat it. The fact's wording ('run_build + shot family + ring table + validation') names what TwinService.warm does inside; the script itself only calls warm and then run_info.",
    "The merge timeout is a harness problem: a cold p2_sized build takes about 1100 s on the loaded PC, above the 600 s warm limit in headless_dump.wait_build. Main measured the same time, so this branch does not cause it. The coordinator should pre-warm the cache or raise that limit at merge. That is not a builder fix.",
    "Carried over from the earlier reading: on the CAD rest line the drawn bolt sits 0.053 mm off BAL-08's fitted line. That is inside the ±0.1 groove-height check. Also, the display pose ignores any flight drop or pitch in the payload. Neither changes a pass/fail."
  ],
  "summary": "Read the diff and the protected paths, hand-integrated the groove volume over the R1.25 end (0.4929 vs SW 0.494) and the complete masses (154.06/250.01/400.08 gr, within ±0.5 %), and checked the logs behind the cold-build timing fact (1098.1/1099.3 s); the latest change adds only that note. PASS-WITH-NOTES."
}
```
