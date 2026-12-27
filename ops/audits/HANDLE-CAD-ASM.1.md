# Audit HANDLE-CAD-ASM #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T22:03:52+01:00, branch `run2/HANDLE-CAD-ASM`.

The folding handle passes. I reopened the saved files in SolidWorks and saved nothing: every file hash and the branch are unchanged. The handle's lock position still needs a fix in the redraw, listed as the first follow-up.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "HANDLE-EASY-CAD must correct HandleBowPiece: its bow face and M6 seats sit on the bow body's rear face at 23.22 deg (measured again: 23.224), but the hinge was solved on 23.0. Until then the key cannot reach its solved home in Down: it stops 0.75 mm short (Key_Gap 1.25 instead of 0.5). Neither the DESIGN.md strength numbers nor the lock feel were solved at that engagement. After the redraw, set Key_Gap back to 0.5 and check key against tongue again (0 overlap). A search of run2/ for 23.22 found this angle in no spec, so add it to HANDLE-EASY-CAD."},
    {"severity": "follow_up", "text": "Folded end stop, for the redraw: at 118.75 deg the short link already cuts into HandleBowPiece (0.097 mm3 on the exact solids), so the hard stop and the key's notch fall at the same angle. With milling tolerance the key may not drop in when folded. Give the stop or the notch 0.2 to 0.3 mm, as the handoff's point 6 says."},
    {"severity": "follow_up", "text": "With the handle down, the cocking arm hits the grip bones at about 96 deg of its 132.7 deg stroke (reproduced with my own sweep: 1.2 mm clear at 90, touching at 96). Put 'fold the handle before cocking' in the bench and use instructions, and show it in the twin when CAD-RESYNC-HANDLE reads the handle in."},
    {"severity": "info", "text": "31 components change pose between Down and Folded, not 28: HandleLinkShort-1 and HandlePinShort-1 turn 23.1 deg in place and HandlePinLong-1 turns 45.8 deg in place. All belong to the new handle; nothing else in A. Handles moves."},
    {"severity": "info", "text": "In Down, exact solids also show slivers the handoff does not list: key to HandleMiddle 0.0087 and 0.0012 mm3, bow piece to HandleLeft 0.006 mm3. They are contact-level and have no effect. The 3.24 mm3 HandleMiddle/Tensioner overlap is older and already recorded (0.04 mm deep)."},
    {"severity": "info", "text": "The zip carrying this task's name was made after the save. The real way back is the HANDLE-CAD-BODY round2 zip: it tests good, and its hashes for the five changed files equal the 'before' column. The handoff and change log say this plainly."},
    {"severity": "info", "text": "Not repeated here: the between-pose clearances, the limb and string gaps, the 0.010 mm Preload movement, the edit_test rows and the 1.20 mm3 overlap at the solved key place. For these I read the scripts and records only. My arm sweep reused the builder's exported meshes with my own code, in 6 deg steps, with the handle down."}
  ],
  "summary": "Reopened from disk in SolidWorks: 0 rebuild errors in A. Handles (Down 6, Folded 118.75 deg, one angle) and in PX2 Load and Preload with the handle down; no mate in error or without a part, old handle out, masses 734 / 2057 / 2073 g, both cheeks editable with 0 patches, backup and hashes good, NutV2 unchanged. Exact interference checks on six main handle parts, the 23.22 deg face and my own arm sweep (96 deg contact, 11.4 mm to the cheek at 132 deg) agree with the recorded facts; the key fault is reported honestly and left to the redraw: PASS-WITH-NOTES."
}
```
