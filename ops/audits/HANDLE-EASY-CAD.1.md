# Audit HANDLE-EASY-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T00:41:10+01:00, branch `run2/HANDLE-EASY-CAD`.

I found no blocker: both round-1 defects stay cleared, and the only changes since are a merge from main and five added handoff lines. Everything below was checked read-only, and I changed nothing on the branch.

- **Files:** the SHA-256 of all 17 parts, the 4 screw files and `A. Handles` in his OneDrive folder match the change record. `PX2.SLDASM` differs because BOW-EDITS-CAD saved it later. That task's "before" hash is this task's "after" hash, so it built on this file.
- **Merge:** no row was lost from the shopping list or `classification.json`, and there are no conflict markers. No protected path (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`, `docs/established/`) is touched, and the branch still merges cleanly with the current main.
- **Numbers:** the stop-edge and folded-lock table rows match `saved_fe.json`.
- **Hand checks:** a 0.047 mm gap on the 4 degree wedge gives 0.67 mm of key slide. The 0.049 degree turn-out agrees with the overlap depth.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The folded lock's u 0.37 still depends on the key seating on both sides. Spring travel, left/right slot difference and the blue check are already queued on main as HANDLE-KEY-SEAT, so no second task is needed."},
    {"severity": "info", "text": "The bench line in changes.md and CHANGE_LOG.md gives u 0.89 for a loose key as if it were a value. It is a floor: the three meshes still climb (258 / 314 / 351 MPa). HANDLE-KEY-SEAT step 4 already asks for the wording 'at least 0.89'."},
    {"severity": "info", "text": "The header of docs/handles/fold/mill/plan/fe.py calls the R1.0 stop edge 'HANDLE-EASY-CAD's shape'. The saved parts have R0.5 (handoff Decisions, CHANGE_LOG); R1.0 was only a trial. No number is affected."},
    {"severity": "info", "text": "PX2.SLDASM now has BOW-EDITS-CAD's hash (7b1dd16b...). That record's 'before' is this task's 'after' (a8737ac2...), so the chain is unbroken and the handoff now says so correctly."}
  ],
  "summary": "Checked the diff since the last audit (merge with main plus handoff lines): 17 parts, 4 screws and A. Handles match the recorded hashes on OneDrive, PX2's later save chains from this task's file, no merge rows lost, no protected path touched, clean merge with current main.\nStop-edge and folded-lock numbers match saved_fe.json; key slide 0.67 mm and turn-out 0.049 deg confirmed by hand. No blocker: PASS-WITH-NOTES."
}
```
