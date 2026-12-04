# Audit TENS-ROOT #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T06:07:59+01:00, branch `run2/TENS-ROOT`.

I'm passing this branch with notes; nothing I found blocks it. The headline is that today's Tensioner fails (633 MPa at a 154 gr shot), and I agree.

**What I checked**
- **Protected files:** nothing under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/` changed, and no test was touched.
- **Loads:** the cable tensions (1498 / 1708 / 1830 N for a shot, 640 / 753 / 805 N for the rear stop, about 1700 N for a dry fire) match TENS-OPT's handoff.
- **Recorded facts:** every margin in the handoff and every fact the builder wants recorded matches `report.json` (each stress is the per-kN value × the load). The 123 MPa it withdraws matches AS-SIZE's table.
- **Memory:** every FE run stayed at or under 2.71 GB.
- **Convergence:** today's part settles at 3.3 % (shot) and 4.8 % (rear stop) on the last mesh halving. N4, the solid root it recommends, settles at −1.0 % / +2.9 %. The wing peak at the slot end settles at −3 %.
- **My own hand check:** I recomputed the bending in today's 1.78 mm root wall by hand and got 152 MPa per kN of cable, the same as `hand_check.py`. At (b) and (c), twisting of that thin wall dominates, so the S fails there in both materials.
- **Missing redesign:** the function list, machining check and CAD change list are not in this handoff. A coordinator message dated 04:50 (in the orchestrator's inbox) explicitly moved them to a follow-up task, TENS-ROOT2, so the omission is authorised.

**Notes (none changes a verdict)**
1. **Hand check vs FE for today's part in 7075:** the hand check gives 290 MPa per kN, which would just pass in 7075 (margin 1.16). Only the converged FE (422 per kN, margin 0.80) fails it, so "both say fail by a wide margin" holds for 6061 only. The verdict still stands because the FE is converged and governs.
2. **N4's unresolved front corner:** it reads 332 per kN at the finest mesh, about 607 MPa at a shot, and is still climbing. The handoff flags it, but "N4 passes in 7075" (margin 1.35) depends on TENS-ROOT2 giving that corner a real radius and re-checking it.
3. **Wing number not quite consistent:** the verdict text says "about 550 MPa, margin 0.50 / 0.92", while the table and `report.json` give 534 MPa, margin 0.52 / 0.94.
4. **Singular-points table understated:** it says "up to 881 / 732" per kN, but `report.json` has the rear-stop value for the new wing at (c) at 1563 per kN. These values are excluded from every margin, so nothing downstream changes.
5. **The superseded TENS-OPT 82 MPa fact:** 82 MPa was a root-line value at (b), and the fact pairs it with the slot-end value at (c). The like-for-like wing value at (b) is 332 MPa; the fact should say so.
6. **Gaps the handoff states openly:** the root with the S kept was only run on the coarse mesh at (b) and (c), and N4 was not run at (b). Both are acceptable because the margins are so large and the hand check backs them. The only support case run was the clamp, which sits 6.7 mm from N4's rear-stop peak; the alternative "bolts" support was not tested.
7. **Queue dependency:** CAD-A3's spec still says TENS-ROOT supplies the root and wing outline. The coordinator should point CAD-A3 at TENS-ROOT2.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Hand check vs FE for today's part in 7075: the curved-strip hand check gives 290 MPa/kN, about 434 MPa at a shot, which passes 7075 at 1.16; only the converged FE (422/kN, 0.80) fails it. 'Both say fail by a wide margin' holds for 6061 only. The verdict stands on the converged FE.",
    "N4's front corner B(-201.0, 12.4, 17.9) reads 332 MPa/kN at L2 (about 607 MPa at a shot) and is still climbing. 'N4 root passes in 7075 (1.35)' depends on TENS-ROOT2 giving it a radius of R1.1 or more and re-checking it. The caveat is recorded; the summary lines should keep it attached.",
    "Section 1's verdict text says the wing is 'about 550 MPa, margin 0.50 / 0.92'. The table and report.json give 534 MPa, 0.52 / 0.94.",
    "Section 4's singular table says 'up to 881 / 732' per kN. report.json has the new wing at (c), rear stop, at 1562.7/kN at the plan-corner artefact. These values are excluded from every margin, so nothing changes.",
    "The superseded fact pairs TENS-OPT's 82 MPa (root line, at (b)) with 534 MPa (slot end, at (c)). The like-for-like wing value at (b) is 332 MPa (new@b); the fact should say so.",
    "The root with the S kept was only run at L0 at (b) and (c), and N4 was not run at (b). Acceptable: the margins fail by 1.4 to 4.5 times and the hand check agrees, and the coordinator narrowed the task on 12-04 at 04:50 (inbox unblock_TENS-ROOT). Only the 'clamp' support was run; the 'bolts' sensitivity variant was not.",
    "Coordinator: QUEUE's CAD-A3 spec still says TENS-ROOT supplies the root and wing outline. That now comes from TENS-ROOT2 (redesign, function list, lying-flat machining, CAD change list), so make CAD-A3 depend on TENS-ROOT2."
  ],
  "summary": "Checked the loads against TENS-OPT, every handoff number and recorded fact against report.json/fe_runs.jsonl, convergence (today L3 3.3/4.8 %, N4 L2 -1.0/+2.9 %, wing -3 %), memory (2.71 GB or less), protected paths, and recomputed today's root plate bending by hand (152 MPa/kN, matches). The redesign and CAD list were deferred by a coordinator inbox decision; today's part fails and the direction (7075, N4, wing fix) is supported, so PASS-WITH-NOTES."
}
```
