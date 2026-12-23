# Audit SAFE-POCKET-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T10:25:24+01:00, branch `run2/SAFE-POCKET-CAD`.

I checked the saved part against his CAD, the backup and my own rebuild of the pocket, and found no blocker.

- **CAD file:** `TriggerLeft.SLDPRT` in OneDrive hashes to `ee2a7463...`, as recorded. The full CAD read after the edit has the same hash and shows R2.15 at (6.3080, 1.8142) mm.
- **Nothing else changed:** I hashed all 231 files in the backup zip against OneDrive, and only TriggerLeft differs. Its backup copy is the original `938ab52d...`. TriggerLeft's place in PX2 is unchanged, and the read lists no rebuild errors.
- **Volume:** the section change (0.3989 − 0.0326 mm²) times the 5.25 mm plate gives 1.92 mm³. That matches the CAD's 3396.958 → 3395.035 mm³.
- **Safe stop:** I rebuilt the old and new pockets from the dimensions alone, without the builder's script. The stop comes out at 1.076° before and 0.490° after, against the recorded 1.07° and 0.49°. With the 2.62° release, the nominal margin is 2.13°.
- **Not re-run:** the release angles are SAFE-REAL's. Reusing them is sound because no latch face moved. I also did not re-run the random builds or re-read the `RightBlank` configuration.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Accept the open cad_sync read (data/cad_sync/pending/2026-12-23_safepocket.pending.json: TriggerLeft, SearNeedle, M4x14) and take TriggerLeft into the next twin resync (mesh set, trigger outlines, docs/fe/inputs STEP). Until then the twin and the cad_stale rows, two of them governing, still use the old R2.08 pocket."},
    {"severity": "info", "text": "The task title says Safe 'always goes in'. The computed result is 0.24 % refusals at +-0.05 mm and about 18 % if hole and pocket are only held to +-0.1 mm. The handoff says this plainly and bench test 7a covers it."},
    {"severity": "info", "text": "The release angles are SAFE-REAL's, not re-run. This is sound: the section change stays within 2.21 mm of the safety bolt axis, so no latch face moved. The auditor did not re-run the random builds or re-read the RightBlank configuration."}
  ],
  "summary": "Verified the live TriggerLeft hash, the CAD read (R2.15 at 6.308, 1.814; no rebuild errors; same placement), and by hashing all 231 backup files that only TriggerLeft changed; the volume change matches the section change.\nAn independent rebuild of the pocket gives Safe stops of 1.076 deg old and 0.490 deg new, confirming the 2.13 deg nominal margin with SAFE-REAL's release angle: pass with notes."
}
```
