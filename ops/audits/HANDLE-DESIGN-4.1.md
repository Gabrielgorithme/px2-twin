# Audit HANDLE-DESIGN-4 #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T10:35:39+01:00, branch `run2/HANDLE-DESIGN-4`.

I found nothing that blocks this comparison option, and the verdict is PASS-WITH-NOTES. I made no commits this session. The earlier `audit fix:` commit was already on the branch.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "If option 4 is picked: re-solve the plate over the front of the bolt's groove, grip down (fe_check.py plate_down, u 0.71), before the CAD. Its two meshes differ by 10.0 %, not within the 5 % the lock asks at u 0.6 or more, and the bolt's load is a uniform patch placed by hand at r 24 mm from the pin. Use real contact, or at least vary the patch position, because another 10 % rise twice over would use up most of the room to 0.85."},
    {"severity": "follow_up", "text": "If option 4 is picked: remove the dependence on setting the two folded-stop screws together within 0.1 mm. If only one touches, its plate goes to u 0.94 in the 400 N knock (hand calc., twice the solved 216 MPa), over the 0.85 target. Thicken the stop root or use one stop that loads both plates."},
    {"severity": "follow_up", "text": "If option 4 is picked: open the two kinks on the plate's upper edge at the bow's lower corner (near x -320, z -14 and x -309, z -24) to at least R1.1, R1.5 preferred. They are drawn sharper than the shop rule and lie near the plate's stress peaks, so solve the plate again with the new corners."},
    {"severity": "info", "text": "hub_down and hub_folded in fe_check.json were solved on an earlier mount solid (fe_mount.step, 23183 mm3) than the delivered one (23200 mm3). Their recorded keys do not match what the script would build now. The volumes differ by 0.07 % and u is 0.43 and 0.44, so the conclusion is not at risk."},
    {"severity": "info", "text": "The handoff gives 136 MPa for the worst part in cocking, but u 0.418 in fe_check.json corresponds to 141 MPa. One uses the 56.9 N m knock moment of sums.py, the other the 54.8 N m the solve applied. u 0.42 is right."},
    {"severity": "info", "text": "slip_zone.py imports its engine from C:/PX2work/scratch, outside the repo, so slip_zone.json cannot be reproduced from the repository alone. I did not re-run it."}
  ],
  "summary": "Rebuilt the plate and hub load cases: the knock moment is 54.8 N m, the plate_down applied forces match the solver log, and both two-mesh plate keys match the delivered shapes; also recomputed the 28.1 mm sweep distance and 0.29 mm swing gap, compared STEP volumes with parts.json, and viewed three of the stills.\nThe option has real solids, stills and motion, no CAD and no protected file touched; its weak points are disclosed and labelled honestly. No blocker for a comparison piece: PASS-WITH-NOTES."
}
```
