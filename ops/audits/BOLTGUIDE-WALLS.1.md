# Audit BOLTGUIDE-WALLS #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T14:43:00+01:00, branch `run2/BOLTGUIDE-WALLS`.

The guide edit is sound, and I found no blockers. I checked it on fresh copies of his current file and the old one from the backup zip.

- **Scope:** of the 209 CAD files in the backup, only `BoltGuide.SLDPRT` differs. Its hashes match the ones recorded (`d9d1640d...` to `4c4dbd6b...`).
- **Part:** 0 rebuild errors, and `Sketch_ZoneA` is fully defined. Volume goes from 3147.418 to 3139.071 mm³ and mass from 8.498 to 8.475 g. The only inventory change is that `Chamfer1` is gone.
- **Assembly:** `A. Slider` opens with no errors. All three guide mates hold and the guide has no interference. I saved nothing.
- **Shape:** from my own STEP exports, both slopes are 20° and no metal was added. The wall top is still 1.78 mm, and the wall is 1.35 mm or more from X 150.90 to 156.94 (6.04 mm).
- **Bolt hold:** by hand, a 1.35 mm wall in the R3 trough has a half-width of 2.505 mm. That is just more than the 2.5 mm shaft radius, so BOLT-G's check passes. The full-wall ratio, tan(acos(1.22/3)) = 2.25, also matches.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Estimate the dry-fire load of the string on the BoltGuide's new 20 deg slopes, on both the string and the guide walls. The string still has to climb 1.34 mm, at about 91 m/s per DRYFIRE-RING, which is roughly 33 m/s upward if it follows the slope. The handoff says force, vertical vibration and wear were not computed, and the lock asks for one accidental dry fire with no yield and no fracture. Until then, inspect the string and the guide after any dry fire."},
    {"severity": "info", "text": "slope.json: old minus new volume is 8.33 mm3 but 'removed' is 7.81 mm3. The boolean's 0.005 mm tolerance ignores the roughly 0.002 mm shift of the zone A plane; I find 0.46 mm3 of the difference behind X 140. No effect on the part."},
    {"severity": "info", "text": "The 1.35 mm hold threshold is only just enough: trough half-width 2.505 mm against the 2.5 mm shaft radius. The 6.04 mm length is therefore the nominal-CAD length and shrinks a little with machining error. The 2.5 mm at full height keeps the hold."}
  ],
  "summary": "Verified on fresh copies of the current and backup CAD: only BoltGuide changed (209 files hashed), 0 rebuild errors, sketch fully defined, A. Slider mates intact and no interference with the guide; hashes, volume and mass match the record.\nRecomputed from my own STEP exports: 20 deg slopes at both ends, no metal added, wall 1.78 mm, 6.04 mm of cradle at 1.35 mm or more, and BOLT-G's hold check passes by hand. PASS-WITH-NOTES; no change made to the branch."
}
```
