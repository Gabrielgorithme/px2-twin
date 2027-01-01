# Audit KNURL-REAL #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T20:13:01+01:00, branch `run2/KNURL-REAL`.

KNURL-REAL passes with notes: no blockers, and both acceptance lines hold.

- **Saved files:** both woods match the SHA-256 values in the record. The backup zip tests clean, and only these two files differ from it. `NutV2` still matches its frozen hash.
- **Copies of both woods:**
  - They show 0 rebuild messages, two bodies each and the recorded volumes, and rebuild in 3.3 s (left) and 3.0 s (right).
  - Maximum groove depth is 0.80 mm on both, measured against the skin surface.
  - Changing Depth to 0.7 and Pitch to 4.5 rebuilt without messages, matched the handoff's volume changes and came back.
- **Assemblies:** `A. Handles` (Down) and `PX2` (Preload) open with no messages. I didn't switch to their other configurations.
- **Merge from main:** it kept both change records, and the JSON is valid.
- **Not checked:** I didn't recount the triangles.

I corrected one handoff line in a text-only commit. It said the whole part was "editable yes, agent standard yes", but the tool's default call says no to both, on both woods. The only cause is five helper surfaces and curves that remove no material; every sketch the tool lists passes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The handoff said the whole part is 'editable yes, agent standard yes'. sketch_quality's default call gives NO to both on both woods, only because Surface_Skin, Surface_BallPath, Curve_Border, Curve_Down and Curve_Up count as patches under 0.5 mm3. They are helper geometry that removes nothing, and every sketch the tool lists passes. Corrected in the handoff by an 'audit fix:' commit."},
    {"severity": "info", "text": "Path_Border, the one sketch this task made, is a 3D sketch that sketch_quality does not list, and the handoff's table leaves it out. I read it on the right wood: fully defined, converted from Curve_Border."},
    {"severity": "info", "text": "Pitch is only usable from about 4.2 to 4.5 (4.6 fails Ends_Up25), and Path_Border warns at Depth 0.9 or Ball_D 1.9. The handoff discloses this; no effect at the built values."},
    {"severity": "info", "text": "knurl_round.py loads grip_loft.py from another worktree (C:/PX2work/wt2/w1). That copy is identical to this branch's today, but a later re-run would be safer from docs/cad/HANDLE-CAD-PARTS."},
    {"severity": "info", "text": "Not re-checked by me: the triangle counts, and the second configuration of A. Handles and PX2 (opened in Down and Preload only)."}
  ],
  "summary": "On copies of both saved woods: 0 rebuild messages, recorded volumes, 3.0-3.3 s rebuild, max groove depth 0.80 mm against the skin, Depth 0.7 and Pitch 4.5 edits reproduced and reverted; live hashes match the record, the backup tests clean with only the two woods changed, A. Handles and PX2 open without messages.\nAcceptance holds: PASS-WITH-NOTES, info notes only, one text-only audit fix committed to the handoff."
}
```
