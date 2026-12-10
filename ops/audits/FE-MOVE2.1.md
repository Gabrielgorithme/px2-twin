# Audit FE-MOVE2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T07:10:19+01:00, branch `run2/FE-MOVE2`.

I've reproduced the branch's numbers and found nothing that blocks, so my verdict is **PASS-WITH-NOTES**. The slow-slide check fails as reported: frame 107's governing peak is **+7.49 %** against the 5 % limit, while frames 38 and 83 pass. That fail is stated plainly, and the field keeps its `approximate` tag.

**What I checked myself**
- **Slow-slide check re-run:** I ran `move2.check()` against the cached truth solves and the committed export, writing to scratch, and the branch stayed clean. I got the same numbers:

  | Frame | Far field max du (limit 0.03) | Governing peak (limit 5 %) | Far-field peak (limit 5 %) |
  |---|---|---|---|
  | 38 | 0.00336 | +3.55 % | +3.55 % |
  | 83 | 0.02112 | +2.40 % | −0.44 % |
  | 107 | 0.01127 | **+7.49 % fail** | +3.59 % |

- **The check was not narrowed or retuned:** the far-field mask and the 0.03 / 5 % limits in `docs/fe/fe_move/move2.py` are the same as in FE-MOVE's original `docs/fe/fe_move/study.py` `run_slow_slide`. The builder considered excluding the front holes from frame 83's far field and did not do it.
- **Hand check on the supports:** the vertical reaction matches 0.5·(N1+N2) exactly in frames 83 and 107 (73.50 and 122.50 N). The friction reaction is 14.68 N against 14.70 expected in frame 83, and 43.07 against 46.72 in frame 107 (8 % low, consistent with partial stick).
- **Recorded facts:** frame 83's 0.0211 / +2.40 % is in `move2.json` `slow_slide`. The front-hole du ≤ 0.0025 (0.00254 lower hole, 0.00194 upper) is in `convergence_front_holes_first`. The out-of-memory failure at 308,028 nodes is in the handoff, as claimed.
- **Export acceptance still holds:** `export-all` reported 0 exported, 90 skipped and left git clean. The coarse file is 48.0 MB, under the 50 MB limit. The mirrored plate shares the moving files, the lite prefix is covered by tests, and the test edits only update the pinned study identity.
- **Convergence:** two-density pairs exist at both refined spots (h 0.5 vs h 0.25) and at the front holes for sample 83. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Notes (none block)**
1. The acceptance asks for a stop with `needs_human` on a fail. What happened instead is the coordinator chose option (a) on Gabriel's behalf (Decision 13). The orchestrator should confirm that counts as the escalation.
2. `tools/fe/twin.py` changes exporter check 2 so it compares mapped values before the deliberate peak lift (Decision 10). This is a check change the acceptance lines don't authorise. I judge it a fix rather than a weakening, because the old version compared the lift with its own node's value by construction. The 5 % limit is unchanged and the lifted vertex is still tested by check 1.
3. At h 0.5 the front slot's rear end reads 3.7–7.5 % low compared with h 0.25, so the twin is not conservative there. This doesn't change a pass/fail: u stays at or below 0.43 against an allowable of 1. It is recorded in the accuracy note.
4. In frame 107 the rear-hole peak reads 0.394 live vs 0.350 contact, +12.6 %. That spot is excluded from the far field as in FE-MOVE, and the twin over-reads there, which is the conservative side.
5. Sample 107's front-hole convergence pair is still pending. The out-of-memory claim for h 0.125 rests on one failed solve; it was not retried because the builder judged it deterministic.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The acceptance requires needs_human on a fail. The coordinator chose option (a) for Gabriel (Decision 13); the orchestrator should confirm that counts as the escalation.",
    "tools/fe/twin.py check 2 now compares mapped values before the peak lift (Decision 10). The acceptance does not authorise this check change, but it is a fix, not a weakening: the old version compared the lift with its own node's value by construction. The 5 % limit is unchanged and check 1 still covers the lifted vertex.",
    "At h 0.5 the front slot's rear end reads 3.7-7.5 % low against h 0.25 (not conservative), at u <= 0.43. It is recorded in the accuracy note and changes no pass/fail.",
    "Frame 107 rear-hole spot peak: live 0.394 vs contact 0.350 (+12.6 %). The spot is excluded from the far field as in FE-MOVE, and the twin over-reads there (conservative side).",
    "Sample 107's front-hole convergence pair is still pending. The out-of-memory claim for h 0.125 rests on a single failed solve that was not retried."
  ],
  "summary": "Re-ran move2.check() on the cached truth solves and the committed export, writing to scratch: 38/83/107 = far 0.00336/0.02112/0.01127, governing +3.55/+2.40/+7.49 %, identical to the branch. Masks and limits match FE-MOVE's run_slow_slide, export-all wrote nothing, reactions match the hand estimate and the recorded facts are in the files they name. Frame 107's fail is stated plainly and the approximate tag is kept with updated numbers. PASS-WITH-NOTES."
}
```
