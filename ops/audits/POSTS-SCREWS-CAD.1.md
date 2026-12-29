# Audit POSTS-SCREWS-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T02:45:44+01:00, branch `run2/POSTS-SCREWS-CAD`.

All 26 changed and 2 new CAD files match the snapshot, and `NutV2` is untouched. The bow reads back clean, and I left the branch and the CAD files as I found them. One follow-up is outside this task's CAD: two handle screw lengths in the kit list don't match the CAD. I made no `audit fix:` commit for it, because no test computes those lengths.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Correct two folding-handle screw lengths in the kit list. docs/procurement/screws_from_kits.csv says K18 M6 x 16 and K29 M2.5 x 5; docs/procurement/SHOPPING_LIST.md says M6 x 16 at lines 53 and 573. His CAD (A. Handles, read now) has 3 M6x20 and 2 M2.5x4, and rows F07 and F08 of shopping_list.csv already say so. Why: he picks screws from the kit list; an M6 x 16 has 4 mm less thread in the bow piece, and HANDLE-EASY-CAD rejected the M2.5 x 5 because it leaves the upper screw only about 2 mm of thread. The old values are also on main, left by HANDLE-EASY-CAD, so this branch did not cause them."},
    {"severity": "info", "text": "The message of merge c17a5c05 says 'K18 follows the handle's M6x20', but only row F07 has it; K18 still reads M6 x 16. The merge itself lost nothing: compared with main, the only row IDs that differ are K06 out and K30 in, both intended, and there are no conflict markers."},
    {"severity": "info", "text": "The cam angle mates in Load, which have two solutions, are already queued in run2/specs/HANDLE-LOOK-CAD.md. In the saved PX2 I switched Preload, Load, Preload, Load: both cams came back to the same place in Load (0.00 difference) and stand as mirror images."},
    {"severity": "info", "text": "I did not repeat the clash check or the folded gap. The previous round ran them on the final files (no new clash, 1.02 mm), and the CAD hashes still equal the snapshot."}
  ],
  "summary": "Verified: 26 changed + 2 new CAD files match the snapshot, 185 others and NutV2 unchanged, backup zip good and equal to the 'before' hashes; PX2 reopened read-only with 0 errors and 220 / 222 parts, six part volumes and materials as recorded, post pins 15.00 apart by hand from their places and 0.015 clear in the 5.03 holes, posts and pins fully mated.\nThe two merges since the last audit changed no CAD and lost no list row; every planned change is in his CAD: PASS-WITH-NOTES, one follow-up on two handle screw lengths in the kit list."
}
```
