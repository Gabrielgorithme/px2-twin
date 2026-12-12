# Audit FIX-PERF2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T18:27:56+01:00, branch `run2/FIX-PERF2`.

Checks are done. Writing the verdict.

## FIX-PERF2 audit, round 1: PASS-WITH-NOTES

**Diff and protected files.** The branch changes only two files: `px2_twin/web/3d/fe_limb_root.js` and `docs/handoffs/FIX-PERF2.md`. Nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/`, and neither did `test_perf.py` or `docs/handoffs/perf_baseline.json`. The two budgets are as before: `fe_uploads_per_step_vs_off` max 0 and `draw_calls_playback_max` max 517 (baseline 493 + 5 %). No check was weakened.

**Hand check of the cause.** The test scenario has 30 sample steps (`assert sc["steps"] == 30`). On main, the patch mesh's position and normal buffers were re-uploaded at every pose, which is 2 per step. LIMB-ROOT-TWIN also repainted `feU` at each of 3 state changes, so 3 / 30 = 0.1 per step. Together that is 2.1, which matches the failing value exactly. The fix shares the limb's own buffers, which the limb already uploads at every step, and switches state by interleaved-attribute offset, so 0 extra uploads is what the code should give. Splitting one patch draw into four adds 3, so 514 → 517, exactly at the budget. The handoff states this plainly and flags it under "Watch".

**Mechanism.**
- `deformLimb`, `restoreLimb`, `computeVertexNormals`, bounds and the FE vertex-count check (`fe_stress.js:1087`) all use `count` or `lb.st.length`. Both stay at the limb's own vertex count, so the limb ignores the extra patch vertices at the end of its buffers.
- Limbs keep their twin geometry in the FE view (they are not swapped to a display mesh, `fe_stress.js:515-519`), so the shared buffer is the one actually drawn.
- `_normals` copies `computeVertexNormals`' area-weighted sum and touches only the patch vertices.

**Recorded facts.** All four are labelled correctly (simulated / assumed from the code) and agree with the handoff.

**Decisions.** All three are the least disruptive option that works. None lowers a margin; the look and the limb root and tip colours are kept.

**Tests.** I did not re-run them. The orchestrator's pass stands, and I found no sign of a weakened test.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "animate.js:420-435: if the limb rig is rebuilt after _extend (second payload), nV = pos.array.length/3 counts the patch vertices at the end of the buffer as limb vertices (st/off get NaN entries from P0 past its end). The limb still draws right (count is unchanged) and _extend then drops to separate patch buffers, so this costs performance, not the picture. Using g.attributes.position.count there, or skipping the extra vertices, would make it robust.",
    "The FE-on draw count is now exactly at draw_calls_playback_max 517. Any extra FE-on draw will turn test_perf red; merging the four limbs' patch draws back into one would win back 3.",
    "Geometries in _merge are never disposed because they share the limb buffers. The index and feFlag/interleaved feU buffers of the old patch meshes leak a little GPU memory each time _merge runs; negligible unless _merge runs often."
  ],
  "summary": "Checked the diff (2 files, no test/budget/protected file touched), budgets in perf_baseline.json unchanged, hand-derived 2.1 = 2 uploads/step + 3 repaints/30 steps and 514+3 = 517 draws, and that the limb's draw, normals, bounds and FE vertex check all use the unchanged count, not the longer shared buffers. Cause and fix are consistent and correctly labelled: PASS-WITH-NOTES."
}
```
