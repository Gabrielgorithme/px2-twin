# Audit TOY-OUTLINE #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T02:53:30+01:00, branch `run2/TOY-OUTLINE`.

**PASS-WITH-NOTES.** Nothing I checked produces a wrong picture, a wrong number or an unsafe mechanism. I re-checked the draw-count arithmetic, the real-GPU numbers, the picture test's tolerance and the protected files; I didn't re-run the test suite.

- **Draw counts add up.** The part breakdown sums to 232 (118 static, 104 on moving bodies, 4 limbs, 3 string tubes, 2 hidden bolt parts, 1 swivel). The static draw saves 117. The 10 moving bodies hold 101 parts and save 91. Total 208 fewer, drawn as 11 merged draws plus 8 parts that keep their own outline, 227 outlines in all. The counts file matches the handoff table: 513→305, 517→309, 522→314, phone 521→313.
- **Real-GPU numbers match the four JSON files.** The `draw.render` drops per scenario are −1.24, −0.92, −0.76 and −1.01 ms, and every one of the 8 paired comparisons goes down. 1 ms over 208 draws is about 4.8 µs per draw, so PERF-5's 5–6 ms estimate is correctly corrected to about 1 ms. The whole-frame time is reported as too noisy to call either way.
- **The fe_on_vs_off fact checks out.** From the Decision 8 table: per-part mean 1.080, merged mean 1.056, and one per-part run at 1.186.
- **The moving-body outlines are safe.** Every part of a rigid body gets the same matrix (`applyRigid`, `animate.js:1171`). The body's merged draw copies its first part's matrix every frame. Each frame, a part that is not where its group draws it falls back to its own outline.
- **The picture test is genuine.** It uses the spec's fixed limits (more than 3/255 in any channel, at most 0.05 %). It renders 6 views plus the behaviour cases, both paths in one session, and checks merged parts sit on the layer the camera skips. The upload test asserts 0 uploads and 0 compiles.
- **Protected files untouched.** No change under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes`, `docs/established/`, `perf_baseline.json` or `test_perf.py`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Decision 1 departs from acceptance 1's letter ('moving parts keep their own outline'): moving rigid bodies of 2+ parts are merged into one draw per body. Accepted under section 0: static-only saves 117 < 150 floor, applyRigid gives every body part the identical matrix, syncOutlines falls back to the part's own outline whenever a part leaves its group's matrix, the picture test passes, and ?outlines=static gives the literal variant. The coordinator should know the default path merges moving bodies too.",
    "Acceptance 4 asks for a quiet PC; the perf_real runs were on a busy one (CPU 36-100 %). This is disclosed, the draw.render drop (-0.76 to -1.24 ms, same direction in all 8 pairs) is solid, and the whole-step saving is correctly reported as not measurable. Re-running perf_real on a quiet PC would confirm the ~1 ms step saving.",
    "The handoff cites scratch/perf_counts.json (not in git) for the draw counts; the committed copy is docs/handoffs/perf_real/toy_outline_draw_counts_2026-12-15.json. Point to the committed file.",
    "The recorded fact 'do not move the fe_on_vs_off ratio' rests on 4+4 SwiftShader runs on a busy PC; the numbers are correctly labelled, but 'no measurable effect within noise' would be the more exact wording."
  ],
  "summary": "Verified the diff (outline_merge.js, looks.js, viewer.js), applyRigid's shared matrix, the 208-draw arithmetic (117 static + 91 from 10 bodies), the perf_real JSONs against the handoff tables, the fe_on_vs_off means, the 3/255 / 0.05 % pixel test, and that no protected file changed. The merged-body deviation is recorded and safe and every number checks; PASS-WITH-NOTES."
}
```
