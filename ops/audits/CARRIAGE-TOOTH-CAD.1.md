# Audit CARRIAGE-TOOTH-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T14:34:51+01:00, branch `run2/CARRIAGE-TOOTH-CAD`.

The task passes: the tooth clears the folding pocket by at least 0.10 mm in the worst position. Both plates stay under 0.85, and the saved CAD opens clean. One smaller gap that the builder reported, but could not fix within this task, goes forward as a follow-up.

- **Saved files:** I re-hashed the CAD folders. Only the two carriage plates changed, and they match the change record. The backup holds the exact "before" versions.
- **Rebuild:** both plates, `A. Slider` and `PX2` (Preload and Load) show 0 errors. The left plate shows an "Equations" warning when opened. The backup copy shows it too, and it clears on the first rebuild.
- **Geometry:** the tooth face, the relief dimension and the volumes read back as recorded. The STEP files used for the stress solves match the CAD volumes.
- **Gap check by hand:** the flat face is at 5.90 mm and the pocket floor at 6.15 mm. That leaves 0.25 mm centred and 0.15 mm pushed. The tighter 0.123 mm at the foot round fits the old 0.026 mm plus the 0.10 mm removed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "PlateSliderV3_M: the 1.0 lane-to-head round has only 0.073 mm to the rim of the MirrorSliderBody_MidPlateV2 pocket at the end of the fold (104.1 deg) with the carriage pushed 0.10; one 0.05 mm milling error leaves about 0.02. Look for a small relief, for example a local bevel on the pocket's rim at that spot. The round itself is at the governing lane corner (u 0.777), so do not simply shrink it. Until then the bench ink check (section 9 step 7) is the only cover."},
    {"severity": "info", "text": "PlateSliderV3 shows an 'Equations' warning when opened, gone at the first rebuild. The backup copy from before the edit shows the same warning, so it does not come from this task; the handoff does not mention it."},
    {"severity": "info", "text": "The left plate's solver flag is converged: false with a 0.24 % change between meshes, inside the lock's 5 %. The handoff says so openly."}
  ],
  "summary": "Checked on his saved CAD: hashes (only the 2 plates changed, backup holds the old ones), 0 rebuild errors in both plates, A. Slider and PX2 (Preload, Load), relief 0.10, volumes, new sketch and patch_audit row; FE STEP volumes match the CAD, and the gap agrees with a hand check (6.15 - 5.90 = 0.25 flat; foot round 0.026 + 0.10 = about 0.123).\nThe worst tooth gap is 0.123 mm (at least 0.10 needed) and the plates are at u 0.777 / 0.618 (under 0.85) from the builder's solves, not re-solved: pass, with the 0.073 mm gap at the right plate's round as a follow-up."
}
```
