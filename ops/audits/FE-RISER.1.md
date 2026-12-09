# Audit FE-RISER #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T10:36:24+01:00, branch `run2/FE-RISER`.

I'm passing FE-RISER with notes. I found nothing that would give a wrong part, a wrong number or an unsafe mechanism, and nothing on the branch was changed.

**What I checked:**
- **Protected paths:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` differs between `main` and this branch.
- **The latest merge (b71c343c):** it keeps both changes to `tools/fe/twin.py` without conflict. The right-side mirror offset is carried through every mirrored path and the up-to-date check. Main's `fe_node` peak option sits alongside it, and no FE-RISER entry uses it.
- **Gabriel's 12-09 decisions** are all in `run2/DESIGN_LOCK.md` section 2 and the section 5 test authorisation: the test exemption for the riser slot end, the mirrored RiserRight fields, holding back the global dry-fire solve, and the switch of the riser bodies to 7075-T6.
- **The test exemption covers only one record.** It has to be the RiserLeft slot-end submodel with u = 1.249 ± 0.005. Every other solve still has to show u < 1, equilibrium and convergence.
- **Loads trace back to their sources.** The dry-fire push per limb is DRY-PAST case (b)'s "tip on limb" 3789 N ÷ 2 = 1894.5 N, halved because two limbs share each cam. The rear holder therefore takes 3802 N in total, which matches 2 × 1894.5.
- **`docs/fe/riser/results.json`:** all 23 cases balance within 1 %. The quoted peaks are converged. The riser rear-corner case is the singular corner: it is listed as not converged and never quoted.
- **Export is idempotent:** `python -m tools.fe export-all` on the FE-RISER manifest gave 0 exported, 31 skipped, and left the working tree clean.

**Notes (none block):**
- **Slot-end fix not in the handoff:** the acceptance asks for the smallest change for the failing slot end, with numbers before and after. The handoff says "no change proposed". Gabriel has since made that choice himself (riser bodies in 7075-T6, slot-end margin about 1.46). The handoff's plain summary should point to that decision and to FE-RISER-MAT.
- **Dry-fire string stiffness:** the dry-fire results depend heavily on the string's assumed stiffness (EA). At EA 600 instead of 300, the peak string tension rises about 47 %, which would push the RearLimbHolder dry fire above yield. That deserves a line in the plain summary.
- **Dry-fire limb stiffness:** the dry-fire push is not scaled from E 35 to E 40. At E 40 the RearLimbHolder would read about 4–14 % higher, roughly 250–270 MPa. That is still under the 276 MPa yield, but that case passes only if the E-scaling and screw-slip assumptions hold.
- **Screw slip:** the RearLimbHolder dry-fire model assumes its three M4 screws don't slip. The handoff's own friction estimate says they would, so that load path is optimistic.
- **Submodel driver:** the 344.7 MPa slot-end submodel is driven by the unconverged global dry-fire solve. It should be re-checked when the Winder global solve replaces that solve.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance asks for the smallest change on a failing spot with numbers before/after; the handoff says 'no change proposed' (Gabriel 12-08 no resize). Gabriel's 12-09 7075-T6 riser decision (DESIGN_LOCK s2, FE-RISER-MAT, margin ~1.46) now supplies that change; the handoff's plain summary should point to it.",
    "Dry-fire results depend on the assumed string EA: at DRY-PAST's EA 600, Ts is +47 %, which would take the RearLimbHolder dry fire past yield. Worth one line in the plain summary.",
    "The dry-fire axial push (DRY-PAST at E35) is not E-scaled to E40: about 4-14 % higher, RearLimbHolder ~250-270 MPa, still under 276. That pass depends on the E-scaling and M4 no-slip assumptions.",
    "The RearLimbHolder dry-fire model assumes no M4 joint slip, although the handoff's own friction estimate says the joint slips: an optimistic load path, stated.",
    "The slot-end submodel (344.7 MPa) is driven by the held-back, unconverged global dry-fire record; re-check it when the Winder global solve replaces it."
  ],
  "summary": "Checked protected paths, the merge resolution of tools/fe/twin.py (mirror_y0 + fe_node), the 12-09 authorisations in DESIGN_LOCK, the scope of the test exemption, load provenance (DRY-PAST 3789 N / 2 limbs per cam, reaction sum 3802 N), convergence/equilibrium for all 23 cases in results.json, and export-all idempotency (0 exported, 31 skipped, tree clean). No C1 defect: PASS-WITH-NOTES."
}
```
