# Audit CUSHION-ONE-OP #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T19:03:04+01:00, branch `run2/CUSHION-ONE-OP`.

CUSHION-ONE-OP passes: I found no blocking defect, only two info notes.

- **CAD:** I opened both changed parts read-only in his folder and rebuilt all three changed configurations. Each has one body, no rebuild errors and only its bottom face pointing down. The volumes match the reported ones, and body, bore and flange thickness are unchanged. A. Slider and PX2 open with no errors.
- **Backup:** the zip is intact. Of its 209 CAD files, only the two edited parts differ from his folder now.
- **Room through the travel:** PX2 shows the RearPin_D5 long end pointing rearward, as `room.py` assumes. The front pin's top edge sits at z 20 and the guide's underside at about 20.41, which gives the reported 0.41 mm. The added plastic stays within the old flange's height, so this gap can't shrink on the straight run.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "room.py skips the other cushions: its comment says 'compared apart, below', but no such comparison exists, and the handoff's 'Left out' list does not mention it. Hand check from the pin spacing: the nearest pair in the same y layer is the 2x1 on the front pin and the Trimmed on the closer pin, 14.68 mm between pins less 3.55 and 3.0 mm, so at least 8 mm at every pose (limit 0.2). No effect on the result."},
    {"severity": "info", "text": "A. Slider opened alone solves the carriage flipped: front pin behind the rear pin, RearPin_D5 long end forward. PX2 (Preload) has it the right way round, long end rearward to x = -24.73, which is what room.py uses. Take cushion orientation from PX2, not from A. Slider alone."}
  ],
  "summary": "Read both edited parts back from his CAD: 0 undercut in all 3 changed configurations, volumes match, body/bore/flange thickness unchanged, no rebuild errors in the parts, A. Slider or PX2; the backup differs from his folder only in the 2 edited files.\nConfirmed cushion orientation in PX2 and the 0.41 mm bolt guide gap by hand (z 20.41 against 17 + 3); cushion-to-cushion gap is at least 8 mm. PASS with two info notes."
}
```
