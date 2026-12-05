# Audit CAD-GAB2B #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T11:13:51+01:00, branch `run2/CAD-GAB2B`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks the merge. I checked the live CAD myself and it matches what the branch claims; I only have small notes.

**What I checked in SolidWorks** (PX2 opened read-only, rebuilt in Load and Preload, closed without saving):
- **Errors:** "What's Wrong" is empty in both configs. There are no mate errors at the PX2 top level (34 mates), in A. Cam (23) or in MirrorA. Cam (29).
- **Mirror feature:** it is gone from PX2 and from MirrorA. Cam.
- **Right cam:** MirrorLeftCam-1 is fully defined in both configs. Each new mate is active in its own config and suppressed in the other: AngleRightCam and the three clamp copies in Load, AnglePreloadRightCam and its two clamp copies in Preload.
- **Screws:** all 8 limb clamp screws are M4x14 and fully defined. The screw tips stick out past the nut on both sides.
- **Tip dowels:** no 3x10 dowel is left at the PX2 top level. Each cam assembly has two. The right ones are the mirror images of the left ones within 0.1 mm, which is the right-limb offset the branch reports.
- **A. Cam in Preload:** it still reads under-defined. This was already the case before the task, as the branch says.

**Backup and files:**
- The backup zip exists (09:01).
- The five mirror part files the failed regeneration had overwritten are identical to the backup copies. I compared hashes.
- The four files that regeneration created were moved to `SDSliderTest\_archive`, not deleted.
- Nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- The change log, snapshot, snapshot classification entry and the handoff with its `## Decisions` section are all present.

**Hand check of the screw stack:**
- Head seat at 2.2 plus the 10.1 mm grip puts the clamp face at 12.3. The tip is at 16.2 and the nut's top face at 15.8, so the tip is 0.40 mm proud, as stated.
- Real parts (ISO 7089 washer, ISO 4032 nut): 3.0–3.2 mm of thread engaged, or 4.3–4.6 turns. The worst case is 14 − 0.35 − 10.1 − 0.9 = 2.65 mm.
- A rough stripping estimate of about 9.6 kN backs the "≈ 8 kN" claim. That is well above the ≈ 2 kN clamp load per screw.

**The builder's decisions hold up:**
- **Removing the mirror feature:** the branch's own test showed the feature deletes all the mirror's mates and rewrites part files whenever A. Cam changes. Removing it keeps every part and position. It lowers no margin and changes none of Gabriel's goals, and the handoff records it.
- **Gabriel's planned edit to the mirror feature:** it no longer has a target, and the handoff says so.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Thread engagement lower bound: with an ISO 4032 nut at its minimum height of 2.9 mm, min(m, 14 - 10.1 - h) can be 2.9, not 3.0. The stated '3.0-3.2 mm' should read 2.9-3.2 (the worst case of 2.65 still covers it). This changes no pass/fail, so it is not a blocker.",
    "The strength estimate ignores the screw-tip chamfer (about one pitch) and the tolerance of the PLA spacer in the 10.1 grip. A longer grip or a short screw could bring engagement toward about 2.3 mm. That is still far above the 2 kN clamp load, but worth a line if Gabriel prints a thicker spacer.",
    "Removing MirrorComponent1 is recorded and justified. Gabriel should know that A. Cam changes must now be repeated by hand in MirrorA. Cam. The mirror-side nuts, washers, countersunk screws and the 6X25 dowel are still opposite-hand copies (cosmetic).",
    "A. Cam.SLDASM still contains its own internal mirror feature (a MirrorCompFeat, which was already there). It is unrelated to the PX2-level mirror that was removed and showed no errors. Note it in case it shows the same regeneration behaviour later.",
    "Pre-existing, out of scope: A. Cam is under-defined in Preload (LeftCam reads status 5), as the branch says, citing CAD-GND."
  ],
  "summary": "Opened PX2 read-only in SolidWorks and checked both configs: zero errors at the top level and in both cam assemblies, mirror feature gone, right cam fully defined with each mate active only in its own config, 8 M4x14 screws with tips past the nut, dowels moved into the cam assemblies. Hashes match the backup for the restored files, the regenerated files are archived, and the thread engagement and strength check out by hand. PASS-WITH-NOTES."
}
```
