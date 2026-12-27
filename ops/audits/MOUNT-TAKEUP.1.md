# Audit MOUNT-TAKEUP #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T02:49:06+01:00, branch `run2/MOUNT-TAKEUP`.

MOUNT-TAKEUP passes with notes. I found nothing that would give a wrong part, a wrong number or an unsafe mechanism, and I changed nothing on the branch.

- **CAD:** opened read-only in SolidWorks. Tensioner, CableKnob and PX2 rebuild with 0 errors, and the hole is Ø10.1 at 57.0 / 38.55. Volume is 29050.202 mm³ and mass 81.63 g. The three changed files match the snapshot hashes, and the backup zip holds their "before" versions.
- **Dry-fire load:** the solve's reactions add up to about 5060 N at 41°, matching the 5050 N cable pull.
- **Strength:** the worst spot is 389.8 MPa of 460, u 0.847, with today's knob. The largest knob reads 0.81. The knob can no longer slide, so these two sizes bracket every position.
- **String sheet:** by hand, the largest knob takes up 2.79 mm of cable, and 10 N·m gives 5.2 to 7.8 kN of clamp. Both match the sheet, and its cable length matches the CAD path file.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Find a buyable source for K23, the M8 large washer 24 x 2 at 300 HV, before the cable knobs are assembled. The order list has no offer or price for it, and a soft washer dents: 453 MPa under the nut's edge in a dry fire (simulated)."},
    {"severity": "follow_up", "text": "Tensioner pocket corner with today's knob is at u 0.847 against the 0.85 target and still rose 2.5 % on the last mesh step (380 to 390 MPa). If a later task raises the 5050 N cable force or changes the pull height, re-solve this spot (takeup.py hole_small, then sub). Yield is still 15 % away, and the modelled pull leans the unfavourable way (about u 0.80 at the real pull, scaled)."},
    {"severity": "info", "text": "PX2.SLDASM no longer has the hash in this task's snapshot (5cc83afa, now 6d15969a). It was written at 22:26 on 12-26, five hours after this task's last save, so a later save changed it. It rebuilds with 0 errors; when first opened, before a rebuild, it shows one warning on A. Slider."},
    {"severity": "info", "text": "Only the smallest and largest knobs were solved; the five sizes between are taken as covered by those two. The whole-arm solves use 12.7 to 13.7 kN of clamp, while 10 N·m gives 5.2 to 7.8 kN; low clamp was solved on the arm's end alone (hole edge u 0.51, knob bore 0.49 to 0.52)."}
  ],
  "summary": "Read his CAD back read-only in SolidWorks: Tensioner, CableKnob and PX2 rebuild with 0 errors, hole D10.1 at 57.0 / 38.55, 29050.202 mm3, 81.63 g; the three saved files match the snapshot and the backup zip holds their 'before' hashes. FE reactions sum to about 5060 N at 41 deg, both end knob sizes stay at or under u 0.85 on two densities.\nTake-up (2.79 mm), torque to clamp and the sheet's cable length agree by hand and with the CAD path file; no test, run2/ or ops/ file is touched. Pass with notes, no auditor commit made in this session."
}
```
