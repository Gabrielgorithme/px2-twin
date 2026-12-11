# Audit VIEW-MESH #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T08:42:40+01:00, branch `run2/VIEW-MESH`.

**Verdict: PASS-WITH-NOTES.** The only new work since the last audited state is a merge of main (GPU-2) plus 18 lines added to the handoff. Nothing in it changes a part, a number or a mechanism.

**What I checked:**
- **Protected paths:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`. The one `ops/audits/GPU-2.1.md` in the delta arrived with the main merge, not from this branch.
- **The merge:** every file GPU-2 changed is byte-identical to main on this branch (`fe_fields.py`, `fe_stress.js`, `fe_check.js`, `tools/fe/twin.py`, `CALCULIX.md`, `test_fe_live.py`). Main is fully contained in HEAD, and no conflict was hand-resolved.
- **Mesh data still valid:** no file under `data/` changed in the delta, and `fe_mesh.js` has no link to GPU-2's weighted multi-load fields. The mesh index and the content hashes checked last round therefore still hold.
- **Claimed results have files behind them:** `scratch/perf_c15.log` contains `"fe_on_vs_off": 1.092`, as the handoff says (limit 1.15). `scratch/fetex_c15.log` and `scratch/viewmesh_c15.log` both exist.
- **Decision 22 (no code change after the timing failure):** reasonable. The failing check is the FE-on/FE-off frame-time ratio, which has varied between runs on this branch and on clean main. With the toggle off, VIEW-MESH adds one skipped check per frame and fetches nothing.

**Notes, none of them blocking:**
- The handoff still says 32 of 40 parts pass position with 8 failures (lines 86 and 308). The per-part table and `fe_mesh.json` show 33 of 40 with 7 failures. This is display-only text; the table itself is right.
- The frame time with the mesh on (×1.30–1.32) was measured with software rendering, not a real graphics card.
- Tensioner case 2 has 26,337 edges against about 40,900 for the other two cases, and the handoff doesn't say why.
- When the case changes, the old case's mesh can show briefly until the new one loads. It's harmless.
- The FE-on/off timing ratio is close to its limit (1.09 to 1.20 on this branch, limit 1.15), so the merge-time perf test can fail on timing alone.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff lines 86 and 308 still say 32 of 40 parts pass position with 8 failures; the per-part table and fe_mesh.json show 7 failures (33 of 40). Display-only, the table is right.",
    "Continuation 15 merge of main (GPU-2) is clean: every GPU-2 file is byte-identical to main, no data/ files changed, so the mesh index and hashes checked last round still hold.",
    "The x1.30-1.32 frame time with the mesh on was measured with SwiftShader (software rendering), not a real graphics card.",
    "Tensioner case 2 has 26,337 edges against ~40,900 for the other two cases, unexplained in the handoff.",
    "fe_mesh.js sync() can briefly show the previous case's mesh until the new case's loads; harmless.",
    "fe_on_vs_off timing ratio is noisy close to its limit (1.09-1.20 on this branch vs limit 1.15); the merge suite may trip on timing alone."
  ],
  "summary": "Checked the delta since b62d0c0f: only a clean main (GPU-2) merge (all GPU-2 files identical to main, no data/ or protected-path changes) plus handoff text; perf log confirms fe_on_vs_off 1.092 and the c15 logs exist. Prior notes stand (handoff 8-vs-7 failure count): PASS-WITH-NOTES."
}
```
