# Audit HANDLE-REAR-LOOK #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T13:22:47+01:00, branch `run2/HANDLE-REAR-LOOK`.

I found no blocker: the numbers and geometry hold. The notes below cover what the CAD task should watch.

- **Starting geometry:** the input solids are SolidWorks exports from 1 January 2027. Their volumes match the saved CAD records: bow piece 15 959.79 mm³, left half 33 787.35 mm³, right half 40 555.38 mm³.
- **Solved shape:** the grip halves and bow piece in `docs/handles/rear/step/` have the same hashes as the solids that were solved.
- **Strength:** the recorded values match their files, and the highest u is 0.77 (key, coarser mesh) against the 0.85 target.
- **Fold:** I recomputed the one doubtful overlap, the 4x16 dowel in the left half. It is 0.043 mm³ today and 0.052 mm³ new, so it is not a new clash.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "CAD task and machining of HandleBoneLeft/Right: the key's first slot flanks must be one plane from the lip through the new metal. In the model a 0.03 mm proud step gave 2973 MPa, and 0.03 mm is inside his mill's +/-0.03 to 0.05 mm. Put 'cut each flank in one pass, same set-up, no proud step above the lip' in the CAD and machining notes, and check the flanks on the saved CAD before re-solving the knock (key u 0.74 to 0.77, lip 0.75)."},
    {"severity": "follow_up", "text": "The new HandleWoodLeft/Right target solids exist only in C:/PX2work/scratch/handle_rear/shapes/final, not in docs/handles/rear/step. The CAD task must compare against them, so copy them somewhere durable before any scratch cleanup."},
    {"severity": "follow_up", "text": "HandleSeal (TPU strip) is unproven: the 9 N closing push is a hand calculation with an assumed 120 MPa modulus and a factor 2 either way, and the walls are 0.33 to 0.5 mm. Print and try one strip on the handle before drilling the two 2.0 mm holes in the grip halves."},
    {"severity": "info", "text": "CAD.md gives the key slot as half-width 7.25; the left STEP solid has it at y 7.25, which is half-width 7.30 about the handle's middle (y -0.05). The 0.05 mm is in slot depth, where the key (ends at 7.0) does not touch. The CAD task should follow the STEP."},
    {"severity": "info", "text": "Two results are not within 5 % between densities, and the handoff says so: bow piece 322 / 298 MPa (8 %, at the model's held edge) and right grip half 298 / 319 MPa (7 %). Both stay at u 0.70 or less against 0.85, so no decision changes."},
    {"severity": "info", "text": "fold_now.json predates the corrected part grouping in kin.py (the 4x16 and 6x20 dowels were treated as fixed to the bow), so its large dowel overlaps are false and it is not a valid 'today' reference. Recomputed with the corrected grouping: left half against the 4x16 dowel 0.043 mm3 today, 0.052 mm3 new."},
    {"severity": "info", "text": "The superseded fact 'nothing stands behind them beyond 9.2 mm sideways, low down' is slightly absolute: behind.json shows 5.3 mm2 still backed below -11.6, down to about -12.0. The conclusion does not change."}
  ],
  "summary": "Verified: input solids match the saved CAD volumes, shipped grip halves and bow piece are hash-identical to the solved ones, STEP outline matches CAD.md, FE values and support balance match their files, dowel overlap recomputed with exact meshes; no protected file or test changed.\nHighest u 0.77 against 0.85, no new fold clash, today's CAD and the twin untouched: PASS-WITH-NOTES."
}
```
