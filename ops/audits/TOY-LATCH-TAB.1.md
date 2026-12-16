# Audit TOY-LATCH-TAB #1 — PASS-WITH-NOTES
Run 2, 2026-12-15T09:41:53+01:00, branch `run2/TOY-LATCH-TAB`.

I found no blockers on TOY-LATCH-TAB. Verdict: **PASS-WITH-NOTES**. I did not change the branch or re-run the targeted tests, and nothing I started is still running.

**What I checked against the cached `part=latch` pack:**
- **Acceptance line 1, poses and events:** all ten pose columns in the `close` and `pull_away` tables are inside their T-grid bounds; the worst error is 0.0005° against a 0.02° bound. The event values come from the sim itself: `latch_t_mm` 2.575 and the STR-HAND transitions. They agree with the spec's facts: nut passes 0° at 0.33 mm, sear reaches its stop at 0.23 mm, 399.9 N at the rear stop, 363.4 N on the nut when latched.
- **Hand-over work, my own hand estimate:** before the nut takes over, the carriage force goes from 399.9 to 377.9 N over 3.016 mm, about 390 N × 3.016 mm ≈ 1.18 J (pack: 1.172 J). The shared stretch adds 0.539 J. The force there falls faster than linear: the carriage force plus the nut force stays at 375–380 N while the share moves to the nut. Carriage and rear pin are a fixed offset apart, so integrating over rear-pin travel is valid. Total 1.714 J. The build's defective pose alone accounts for the 0.044 J gap down to 1.670 J (it reads 0 N where a fresh solve gives 378 N).
- **Turning back:** the family of 13 runs is consistent. Every turn-back at 0.325 mm or closer catches; 0.35 mm and beyond do not. The nut follows the stated rule to within 0.0077°, against a bound of 0.051°. The sear and trigger during the reopening sweep are declared `no model` with a 0.5° limit (2 × the sim's 0.25° step); measured worst is 0.19°.
- **Trigger held:** the 1/16° bisection runs are listed in the manifest (5.3125° catches, 5.375° does not) and labelled as a geometric rule. The only columns marked as forces are STR-HAND's hand-over columns, which is what acceptance line 2 asks for.
- **Diff and tests:** no file changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The only edit to existing code is one import line in `server.py`. The test file is new and its checks have real bounds; the reversal and trigger tests make fresh sim runs.
- **Recorded facts:** all four match the numbers in the pack.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The hand-over is checked against the build's poses after one pose is replaced: at -180.4964 the build stores F_carriage 0 / F_nut 363.4 N, while a fresh HandoverModel solve gives 378.0 / 0.02 N. Against the raw build table that one node misses T-grid by about 378 N. This is disclosed, with evidence, in manifest.handover.build_pose_defects. The STR-HAND sweep defect should be fixed upstream in a later task so the timeline stops showing a one-pose drop to 0 N on the carriage.",
    "Convergence: halving the sim's travel step moves the trigger by up to 0.25°, so the trigger-held limit (5.3125/5.375°) is only good to roughly one 0.25° step (about 5 %). The point of no return sits on the sim's 0.025 mm lattice. Both are far below what the shop can make or measure, so this does not block. The recorded facts could state that resolution.",
    "The cached pack was patched in place after the full bake instead of being re-baked (disclosed). The pack's cache key does not cover px2_twin/toy/, so a later edit there will serve a stale pack unless someone deletes the file or calls use_cache=False. The handoff warns about this, but the risk will catch future editors; consider adding the toy/ code hash to the pack key.",
    "Wording: the plain summary says 'turn back before 0.325 mm, nothing catches' while 0.325 itself catches. The event table is exact; the summary could say 'farther than 0.325 mm'.",
    "The closer bushing meets the nut at 5.60 mm (spec said about 5.3 mm); the sim's own gap reads 0.0005 mm at 5.5 mm, so the event value is the sim's and is fine."
  ],
  "summary": "Read the diff, the code, the tests and the cached p2_sized latch pack. Checked T-grid errors, events against the spec's facts, the 13-run reversal family, the trigger-held bisection, and hand-integrated the hand-over work (about 1.18 J + 0.54 J ≈ 1.71 J), with no protected files touched. All acceptance lines are met with the evidence present; the notes cover the disclosed build hand-over defect, the 0.25° sim-step resolution and the stale-cache risk."
}
```
