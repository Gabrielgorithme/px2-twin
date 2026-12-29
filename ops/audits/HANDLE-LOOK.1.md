# Audit HANDLE-LOOK #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T02:36:34+01:00, branch `run2/HANDLE-LOOK`.

HANDLE-LOOK passes with notes: I found no blocking defect. The one point to act on is the short thread margin on the two outer screws.

- **Geometry:** The new bow piece STEP is one solid of 15 932 mm³. The mesh I measured keeps the old outline of 41.2 x 40.6 mm. All three screw seats are full 44.33 mm² rings, at x 9.15 for the outer two and x 10.0 for the middle one.
- **Strength:** I rebuilt all ten solver cases from that solid, and every case key matches the stored result. None of them is left over from the rejected bevel version. Worst case is 262 MPa, u 0.57, against 274 MPa on the coarser mesh. The unbalanced force the solver warns about is about 18 N, or 0.5 % of the 3460 N screw pull.
- **Square edges:** The plate's top front edge does stay square. I traced sight lines from it with the bow parts in place: it is covered at 8 of 9 points. The ninth, at the centre joint between the bow's body plates, is 16 % open.
- **Fold:** `fold.json` shows no overlap in 47 positions, with gaps the same as or larger than the old piece.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "CAD task that draws docs/handles/look/CAD.md: the outer two M6x20 reach 10.85 mm into 11 mm of thread, only 0.15 mm nominal. The normal length tolerance of a bought M6x20 (about +/-0.4 mm, ISO 4762) is larger, so a screw can run out of thread before its head clamps the plate. Put the hand check and the 0.5 mm tip trim in the part or assembly note, or tap those two holes about 11.5 to 12 deep in the existing 13 mm drilling if the tap allows. Otherwise the block could feel tight but be loose."},
    {"severity": "follow_up", "text": "Halves with the new arm bevels (ArmTopOut_C 1.0, ArmTopIn_C 0.5) are not solved: u 0.69 for the knock with the handle down is a hand estimate from 0.67. Solve that knock once from the saved CAD part, as the handoff's next step says, and check that the bevel's end at the key slot adds no new peak."},
    {"severity": "info", "text": "The solver's equilibrium warnings (up to 12 %) are relative to the small 200 N net load. The residual is 18 N on the finer mesh, about 0.5 % of the 3460 N screw reaction, so it does not change the result."},
    {"severity": "info", "text": "The plate's top front edge stays square. With the bow parts in the scene it is covered at 8 of 9 points checked; only the centre joint between the bow's body plates is slightly open (16 % of directions). This supports the claim that it is hidden in the seam."}
  ],
  "summary": "Checked the bow piece STEP (volume, extents, seats, remaining square edges), matched all ten FE case keys to the final solid, checked force balance, traced sight lines to the square top edge with the bow in place, and read the fold results, CAD list and picture.\nWorst u 0.57 against 0.85, fold free, three set-ups by the builder's reach check, no visible square edge of note: PASS-WITH-NOTES, with the outer screws' thread margin to handle in the CAD task."
}
```
