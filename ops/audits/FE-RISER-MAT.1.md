# Audit FE-RISER-MAT #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T12:25:06+01:00, branch `run2/FE-RISER-MAT`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks.

- **Allowables:** all four RiserLeft/RiserRight manifest entries and all five riser-body records in `results.json` are at 503 MPa, quoted with Gabriel's words. This matches `run2/DESIGN_LOCK.md` line 49 and the 7075-T6 entry in `tools/fe/case.py` (E 71.7 GPa, Sy 503 MPa). Every other part stays at 276 MPa.
- **Slot end, by hand:** 344.7 / 503 = 0.685, margin 1.46. At the +4.06 % stiffness bound it is 358.7 MPa, margin 1.40. Both match the stated facts.
- **Stiffness argument:** it holds. When every part's E is scaled by the same factor, the stresses don't change. A part in parallel with a 6061 path picks up at most 4.06 % more load, and the slot end, which carries the load alone, moves by about 0. Even at the bound, no pass/fail or margin changes by more than 5 %.
- **Twin fields:** I read the 4 changed `.u.f16` files. Each equals vm / 503 to f16 precision, and each equals the old u × 276/503 within 0.0005. Only the 8 riser field files changed. `export-all` on HEAD gave "0 exported, 60 skipped" and left the worktree clean.
- **Test change:** removing the failing-spot exemption is what acceptance line 3 asks for, and the riser-body check that replaced it is stricter. The rear-corner skip was already there before this branch. No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The handoff says 'nothing on the riser fails any more', but results.json still has blind-spot warnings: an unmasked interior peak of 471.7 MPa (shot) and 515.9 MPa (global dry fire) at (-342.2, 56.75, ~28) mm. That is the rear-corner singularity already in not_converged (u 1.96, never quoted), so no quoted spot fails. A one-line pointer in the handoff would help a reader who finds 515.9 > 503.",
    "The stiffness effect is a reasoned bound (0 to +4.06 %), not a two-material solve. It is labelled as an assumed bound and does not change pass/fail even at its upper end (margin 1.40). A future two-material run on Winder could confirm it.",
    "The FE case dicts still say material 6061-T6 / allowable 276 (on purpose, to keep the cache keys), and the 503 MPa allowable is applied afterwards by requote_riser_bodies. Anyone reading a case dict alone will see 6061; the comment in run_fe_riser.py explains why.",
    "7075-T6 is more notch-sensitive in fatigue than 6061-T6. The slot end sees repeated dry-fire and shot peaks at the R1.5 window end, so a fatigue check of that spot is worth a later task (out of scope here)."
  ],
  "summary": "Checked the diff against the 4 acceptance lines and DESIGN_LOCK line 49, recomputed u and margins by hand (0.685 / 1.46, worst case 358.7 MPa / 1.40), confirmed the 4 riser u fields equal vm/503 and only the 8 riser field files changed, and ran export-all on HEAD (0 exported, tree clean). The stiffness bound holds and the removed exemption is authorised: PASS-WITH-NOTES."
}
```
