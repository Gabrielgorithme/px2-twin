# Audit HANDLE-SKIN #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T17:00:36+01:00, branch `run2/HANDLE-SKIN`.

My checks on HANDLE-SKIN are finished and I found nothing that blocks the merge. I made no commit, and the branch is unchanged.

- **Base geometry:** the five hashes in `CAD.md` match Gabriel's files in OneDrive today. The bow piece export meshes to 16 294 mm³, against 16 295 in the saved part.
- **Cutting tools:** placed in each part's own axes, they overlap the target woods and handle metal by 0.0003 mm³ at most. On the bow piece the tool also hits the ears (149 mm³ per side). `CAD.md` already warns about that and makes the end its own body first.
- **Sizes in `CAD.md`:**
  - The hidden R2.7 round and the cove land at the right place in part axes.
  - The crease chord is 1.55 to 1.59, as written.
  - The tightest hollow is R24.0.
- **Seven lines:** the listed control points reproduce the master surface within 0.00005 mm.
- **Seam to the left side wood:** from x -274 to -292 the step falls from 0.3-0.64 mm today to 0.06-0.29 mm. At x -295 it stays at about 0.95 mm.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "HANDLE-SKIN-CAD: run the 47-position fold again on the parts as saved (metal, woods, bow piece, HandleSeal) and add it to 'Check after' in docs/handles/skin/CAD.md, which lists only solids and stripes. fold.json was made on session 1's shape; session 2 then changed the woods' rear edge and the metal near x -269.7, and the short link stops only 0.007 mm from the bow piece."},
    {"severity": "follow_up", "text": "HANDLE-SKIN-CAD: confirm HandleStock before editing it. CAD.md gives hashes for five files but not for HandleStock, the one whose loft Cut_RearFlow is removed (its SHA-256 starts 7990df1b10cf today). Its feature list comes from scripts and change logs, not a read-back, so read the tree first: which planes Cut_Roll uses, and the order before Cut_Pocket."},
    {"severity": "info", "text": "The handoff does not mention strength. The bow piece's outer ends, where the skin takes up to 0.82 mm, were at u 0.18 in HANDLE-REAR-LOOK, so this is no concern there. The metal handle sides lose up to 0.43 mm on the strip plus the hidden R2.7 corner, and no stress figure is quoted for that spot."},
    {"severity": "info", "text": "Seam step to the left side wood, not reported by the builder: 0.31-0.64 mm today to 0.06-0.29 mm new for x -274 to -292, about 0.95 mm unchanged at x -295 (simulated, auditor's reading from the meshes)."},
    {"severity": "info", "text": "Three handoff rows are 'session only' with no file behind them: turn across the strip, front end turn at x -268, and bow piece to riser gap 0.32 mm. Measure the riser gap again on the saved CAD."}
  ],
  "summary": "Checked independently: five CAD hashes against his files, tool solids against target solids in part axes, round and cove positions, R24 hollow, crease chord, the seven lines, fold table and seam step; all agree with CAD.md and the three recorded facts.\nNo CAD file, test, limit or protected file is in the diff; nothing blocks the merge. PASS-WITH-NOTES, two follow-ups for HANDLE-SKIN-CAD."
}
```
