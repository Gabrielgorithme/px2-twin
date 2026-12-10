# Audit FE-RISER2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T05:23:11+01:00, branch `run2/FE-RISER2`.

**Verdict: PASS-WITH-NOTES.** None of the problems I found would change a pass/fail, move a margin by more than about 5 %, or change what gets built.

**What holds up**
- **Dry-fire riser solve:** Winder's own result for `508ec309ab445a78` confirms everything quoted.
  - Three passes peak at 344.7, 345.3 and 346.7 MPa, so +0.4 % between the last two densities.
  - The refinement around the peak checks out. Equilibrium is 3790 N in and 3790 N out (error about 1e-5 %).
  - The seat reactions I worked out from the per-support forces are 2400 N and 2406 N, as the handoff says.
  - The margin is 503 / 346.7 = 1.45.
- **Independent check:** the earlier submodel, built on a different mesh and driven by the old unconverged solve, gave 344.7 MPa at the same corner. The two agree within 0.6 %.
- **RiserRight own solves vs the mirror:** `right_vs_mirror.json` matches the recorded facts (−0.38 % latched, +0.32 % shot).
  - I compared main's mirrored fields with the branch's own-solve fields vertex by vertex.
  - The vertices off by more than 5 % cluster at support-model spots: the flange ring, the singular rear corner, the bonded body-seat corner and the clamp-face edge.
- **Tests and files:**
  - The relaxed RiserRight test is covered by acceptance line 2 and still requires a converged solve or a passing comparison.
  - The new tests check convergence, Sy 503 and the twin check on every field the branch adds.
  - No manifest entry was lost when entries moved to the new file, and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Notes**
1. **RiserRight's dry fire is still a mirror of RiserLeft, tagged approximate (decision 14).** Strictly, the frozen vertex rule failed for latched and shot, and the spec only allowed mirroring if the rule held. It is tagged honestly, though. Around the mirrored slot end, the own-solve fields come out +1.0 % (latched) and +2.2 % (shot) above the mirror. A similar shift in the dry fire would give roughly 350–355 MPa, margin about 1.42. That is under 5 %, so it is not material. Its own solve (key `b79bbefd629a3999`) should still run first next time.
2. **The shot field reads 89 MPa at the slot end, three times the quoted 31.1 MPa "peak".** This is inherited from FE-RISER: RiserLeft's shot field on main reads 87 MPa there, because only the dry-fire case looks for its peak at the slot ends. It is 18 % of Sy 503, so not a safety issue. But the handoff line "under 7 % of Sy 503 at the governing spot" makes the shot sound lower than its field is.
3. **Rear corner:** the 524 MPa reading at the singular rear corner is above Sy 503. It is not quoted as a stress, and it is masked in the twin field. That rests on FE-RISER §4b, where it grew 369 → 984 MPa when the mesh was refined.
4. **Pending dry-fire own solve:** "vertex rule fails only at support-model spots" is right for latched and shot. The dry fire has not had its own solve yet, so it isn't covered by that statement.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "RiserRight dry fire is still the mirrored RiserLeft field tagged approximate (decision 14), although the frozen vertex rule failed for latched/shot. Own-solve vs mirror at the mirrored slot end differs by +1.0 % (latched) and +2.2 % (shot), so a RiserRight dry-fire slot end of about 350-355 MPa (margin ~1.42) is likely: under 5 %, not material. Run b79bbefd629a3999 first next time.",
    "The shot field (RiserLeft on main and now RiserRight) reads 89 MPa unmasked at the slot end (-285.3,-25.3,26.1), above the quoted 31.1 MPa 'peak' (shot peak_in leaves out the slot ends; inherited from FE-RISER). u 0.18 at Sy 503, no safety issue, but the handoff's 'under 7 % of Sy 503 at the governing spot' understates the shot field. Quote the slot-end shot value or add the slot ends to the shot peak_in.",
    "The singular rear corner reads 524 MPa (above Sy 503) in the dry fire; it is masked and not quoted, which rests on FE-RISER §4b's divergence under refinement (369 -> 984 MPa).",
    "'Vertex rule fails only at support-model spots' checked against main's mirrored fields: the >5 % vertices cluster at the flange ring, rear corner, bonded body-seat corner and clamp-face edge. It applies to latched and shot only; the dry fire has no own solve yet."
  ],
  "summary": "Checked Winder's result.json for 508ec309ab445a78 (passes 344.7/345.3/346.7, +0.4 %, equilibrium 1e-5 %, seat reactions 2400/2406 N), margin 503/346.7 = 1.45, the submodel agreeing within 0.6 %, right_vs_mirror numbers, my own vertex-by-vertex comparison of main's mirrored fields vs the branch's own solves (slot end +1-2 %), manifest completeness, test changes and protected paths. Every recorded fact is backed; the RiserRight dry-fire mirror and the shot slot-end reading are notes, not blockers."
}
```
