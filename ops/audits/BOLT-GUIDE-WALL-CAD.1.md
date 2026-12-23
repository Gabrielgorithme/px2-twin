# Audit BOLT-GUIDE-WALL-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T10:01:35+01:00, branch `run2/BOLT-GUIDE-WALL-CAD`.

The work holds up and can merge. The edit is in his CAD as described, and I found nothing that would make a wrong part or number.

- **CAD, my own read-only check:** `D4@Sketch1` reads 1.98 mm, with 3139.865 mm3 and 8.4776 g. There are no rebuild errors in the part or in `A. Slider`, and the guide interferes with nothing. File hashes were the same before and after my check.
- **Backup:** the zip holds the old guide (4c4dbd6b...). TriggerLeft also differs from it now, but SAFE-POCKET-CAD saved that at 06:49, after this task was committed.
- **Bolt margin by hand:** 1.979 - 0.306 - 1.35 - 0.05 = 0.273 mm, which matches the recorded 0.27.
- **String push by hand:** 90 m/s on a 20 deg slope lifts the string at 33 m/s. With 5.8 g/m at 160 N, that gives about 126 N of wave force plus the first impact. The recorded 140 N is consistent.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The string result assumes each crossing starts from a still string at the drawn height. Arrivals 0.5 to 1.0 mm low meet 38 to 53 deg on the round front end, on the old wall as on the new. The handoff says this, and the raise does not make it worse."},
    {"severity": "info", "text": "The forward 'arrives 0.5 / 1.0 mm lower' rows in string_pass.json start with the string already at or inside the profile's cut-off at x -26.0. The 332 N peak at 1.0 mm low is therefore a model-edge artefact, not a real load. It is not quoted in the facts."},
    {"severity": "info", "text": "The 88 N first-return peak in the recorded fact is the old wall's value (88.5 N); the 1.98 mm wall gives 88.8 N. The difference is not material."},
    {"severity": "info", "text": "The 0.27 / 0.24 mm margins are for the assumed 183 mm 190 gr bolt, as the fact says. The lowest of all seven runs is 0.21 mm (frozen 11-29 build, 154 gr, mu 0.2), given in the handoff."},
    {"severity": "info", "text": "TriggerLeft.SLDPRT now differs from this task's backup because SAFE-POCKET-CAD saved it at 06:49, after this commit. The other 229 backed-up files besides BoltGuide still match. Restoring this zip whole would undo that later edit."},
    {"severity": "info", "text": "The 38.7 mm3 overlap of each carriage plate with its mid plate in A. Slider predates this task (SLOT-TBONE handoff lists it as the PlateSliderV3 bosses). It does not involve the guide."}
  ],
  "summary": "Read his saved CAD read-only in SolidWorks (1.98 mm, 3139.865 mm3, 0 errors in the part and A. Slider, no guide interference, hash 8b99ae99), compared the backup zip by hash, and checked edit records, margins.json and string_pass.json.\nHand checks agree with the 0.27 mm margin and the 140 N string push; the string passes both ways on unchanged 20 deg slopes: PASS-WITH-NOTES, info notes only."
}
```
