# Audit PERF-FE3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T12:28:40+01:00, branch `run2/PERF-FE3`.

**Verdict: PASS-WITH-NOTES.** Nothing would produce a wrong part, a wrong number or an unsafe mechanism.

**The numbers hold up.**
- **My own run:** I ran the builder's probe on HEAD in one browser. The FE-on/FE-off step ratio came out at 0.915 and 0.947. That sits inside the builder's band (0.921–0.977 on main) and is far under the 1.08 target.
- **Arithmetic:** I recomputed all ten ratios in the handoff from their ms values, and both medians: 0.955 (spread 0.056) on main and 0.960 (spread 0.048) with LIMB-ROOT-TWIN's patches. All are correct.
- **Why it's plausible:** skipping the hidden back faces roughly halves the triangle work for the FE parts. The builder's earlier render split showed the FE-on frame dropping from about 751 ms to about 615 ms, which explains FE-on now costing less than FE-off.
- **Labels:** every number is labelled simulated (software WebGL), with the PC load stated.

**No check was weakened.** No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed, and no test or self-check file changed. The only production change is in `px2_twin/web/3d/fe_stress.js`. Following the instructions, I didn't re-run the targeted tests; the orchestrator ran them on HEAD and they passed.

**The look change was authorised.** The culling does change about 0.26 % of pixels at part edges, which on its face conflicts with "unchanged by numbers". But the coordinator's unblock note of 12-12 08:36 records that Gabriel handed them the choice. They chose culling and set a guard, and the branch meets every point of it:
- each of the 44 meshes was checked for closure;
- `LeftCam#1` has a real slit, so it stays double-sided;
- no part had flipped winding;
- before/after crops and a per-part table of changed pixels are saved;
- 5 gate runs on each tree;
- culling switches off with one constant, `FE_CULL_BACK`.

I read the vendored three.js to confirm the per-draw switch the culling relies on. It holds for the draws that matter, and there is no conflicting `onAfterRender` elsewhere in the code.

I stopped the server I started, and its port is free.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff says 'Gabriel picked back-face culling (option b)'; the record (run2_state inbox unblock_PERF-FE3, 12-12 08:36) shows the coordinator chose (b) after Gabriel delegated the choice. Reword to 'coordinator, under Gabriel's delegation'.",
    "Decision 8 'the switch keeps exactly the old programs' holds only until a culled material recompiles. setFeDefine/toneMapped toggles at runtime (setEdgeAA, setLegendTrue, fe_stress.js:544/558-559) set needsUpdate, and the next compile runs inside feCullBefore with side=FrontSide, so that material gets a non-DOUBLE_SIDED program. Front faces shade the same, so the picture is unchanged, but the program count can grow after such a toggle. Compiling with side reset to DoubleSide (e.g. skip the switch when material.version differs from the compiled version) would make the claim hold.",
    "The gate ms/ratio table is backed only by the handoff and the builder session log, not by kept raw gate output. My one independent probe run (ratios 0.915 / 0.947, off 703-707 ms, on 644-669 ms per step) agrees with it.",
    "Wording: the closure comment in fe_stress.js and Decision 7 call T-junction cracks 'zero-width' at a 1e-4 x part-size tolerance (about 6 um on a 60 mm part). That is fine for display, but they are within-tolerance, not exactly zero."
  ],
  "summary": "Read the diff (cull logic in fe_stress.js, no test/check/run2/ops change), checked the guard against the coordinator's authorisation, read the vendored three.js render path the side switch depends on, recomputed all 10 ratios and both medians, and ran one independent probe (0.915/0.947). Gate targets met with margin; look change authorised and guarded; PASS-WITH-NOTES."
}
```
