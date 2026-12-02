# Audit STR-14 #5 — PASS
Run 2, 2026-12-02T18:41:16+01:00, branch `run2/STR-14`.

I checked the one blocker from round 1, and it's fixed.

- **The fix:** commit 63dde841 changes one line, line 10 of `docs/strings/cam_proposal.md`. It now reads "about 0.42 mm of margin per 0.5 mm of eye radius (0.85 mm per mm)".
- **Hand check:** R5.0 fails by 0.41 mm and R4.0 passes by 0.42 mm. That is a change of 0.83 mm over 1.0 mm of eye radius, so about 0.42 mm per 0.5 mm. R4.5 at +0.014 mm sits in between, consistent with a straight line. The new figure and the recorded fact match the file. They also match the table at line 358: −0.41 / 0.014 / 0.42.
- **Leftovers:** the old "0.85 per 0.5 mm" wording appears nowhere else in the branch outside `ops/`.
- **Protected files:** the branch changes nothing under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/`.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Checked the round-1 blocker: cam_proposal.md §0 line 10 and the recorded fact now give about 0.42 mm per 0.5 mm (0.85 per mm), which matches a hand check of (0.42-(-0.41))/1.0 mm = 0.83 mm per mm and the table at line 358. The old wording is gone and no protected path changed. PASS."
}
```
