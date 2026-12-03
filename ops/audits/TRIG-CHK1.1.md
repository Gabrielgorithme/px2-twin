# Audit TRIG-CHK1 #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T07:24:23+01:00, branch `run2/TRIG-CHK1`.

**Verdict: PASS-WITH-NOTES.** The finger groove and its trigger-pull (R8) result hold up. I found no defect that would give a wrong part or number or an unsafe mechanism.

**What I checked**
- **Scope of the branch.** It changes only documentation: the handoff, the archived earlier handoff, `chk1_fix.py` and its tables file. Nothing under `run2/`, `ops/`, `CLAUDE.md` or the tests changed. The one `run2/DESIGN_LOCK.md` change in the latest delta comes from `main` (commit 01df430d is on `main`).
- **R8 on the new groove.** I reran `chk1_fix.py groove 3.0 0.25` on the stored raw runs. It covers 436 runs (20 + 6×60 + 2×28) with 0 fails. The lowest pull is 15.04 N (D12, 517 N) and the highest is 29.93 N (D12, 600 N). Every row matches section 6.3.
- **Hand check of the pull.** The nominal trigger torques are 721.4 and 534.8 N·mm. Dividing by the new arms of 26.08 and 32.16 mm gives 27.66 and 16.63 N, which matches the table (27.68 / 16.63).
- **Groove tolerance (section 6.2).** I moved the upper lip tangent 0.024 mm outward and got 29.96 N; moving the lower lip the same way gave 15.03 N. A 0.06 mm move reaches 30.005 N, which matches the "about 0.06 mm" in the handoff.
- **Groove geometry.** Both lip-rounding centres sit exactly 26.5 mm from the edge centre and 4.5 mm from the scallop centre. The tangent points lie on R26 to within 1e-6, and the depth is 27.016 − 26 = 1.016 mm.
- **How the finger load acts.** Without friction, any force on the scallop walls passes through the scallop centre, about 29.19 mm from the pivot. So the [26.08, 32.16] mm band used for R8 is conservative.
- **Previous groove.** TRIG-FIX's groove (R5 × 0.8 at s −0.35, ±4.5 mm, arms 25.08–34.24 mm) matches `trigfix.py` and its handoff, so the "superseded" fact is correct.
- **Decisions 1 and 2.**
  - Decision 1 judges sear-edge contact stress (R9a) at 1.3 mrad of tilt instead of the acceptance's 2–5.6 mrad. That follows TRIG-FIX's audited tilt chain (its Decision 5), and the 3000 MPa limit is unchanged.
  - Decision 2 closes the hold-angle (R6) and engagement (R3) misses by tightening tolerances. That only adds margin.
  - The lock (§3) says a failure in this check is decided under section 0, so neither needed Gabriel.
- **Convergence.** TRIG-FIX shows the pull is identical at half step. R14 flags only the closing push, which no verdict here depends on.

**Recorded facts:** all four are backed by the handoff sections they name, and they are labelled correctly (simulated or assumed; nothing is called measured).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "R9a passes only at 1.3 mrad, and that rests on pins bonded in place with retaining compound (without the bond: 3.06 mrad, nose fails). Lock section 3 (12-03 06:00) now says 'no rule may rely on glue; glue stays as optional filler only'. Here the compound is a clearance filler under compression, which is physically sound (well under 1 um of film deflection at about 50 MPa bearing). The handoff should say this explicitly, or CAD-D/TRIG-CHK2 should confirm it is acceptable, so a later reader does not see a conflict with the lock.",
    "Section 3 still reports 'R9c bond alone ... PASS', but the lock retired R9c on 12-03 in favour of metal-only retention checks. Label the row retired and point to TRIG-CHK2 for the replacement checks.",
    "R8 margins stack up: D12 margin 0.07 N, outline +/-0.02 gives 29.96 N, and the possible offset of the generator outline from the snapshot R26 edge (normal arm < 0.02 mm) takes the worst case to about 29.98 N. It still passes but has almost no margin, so the section 6.4 bench pull check effectively decides R8. That is already stated; worth repeating on CAD-D's card.",
    "chk1_fix_tables.json and the section 1-2 R8 rows are still read on TRIG-FIX's +/-4.5 mm groove. The decided-groove re-read (section 6.3) is reproducible with 'chk1_fix.py groove 3.0 0.25' but is not stored in a committed table.",
    "pull_model_r8 uses the trigger pivot at x -215.8867 (snapshot) while TRIG-FIX lists -215.8900. Effect on the arms is below 0.001 mm; noted for consistency only."
  ],
  "summary": "Reran the R8 groove re-read on all 436 stored true runs (15.04-29.93 N, 0 fails), and hand-checked the groove geometry (tangencies, 1.016 depth), the torque/arm pulls and the 6.2 tolerance claims (29.96/15.03 N). Diff touches docs only; decisions follow TRIG-FIX's audited tilt chain and the lock's 12-03 groove decision. PASS-WITH-NOTES."
}
```
