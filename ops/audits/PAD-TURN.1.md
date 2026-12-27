# Audit PAD-TURN #1 — PASS
Run 2, 2026-12-27T05:07:28+01:00, branch `run2/PAD-TURN`.

I opened his saved files read-only, rebuilt them myself and closed them without saving; both file hashes are unchanged. The four rear-pin pads are the right way round, and I found no blockers.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "'Never in Load' and 'from the 12-11 09:42 save' rest on the 10 saves sampled in backups.json. The flip falls between the saves of 12-10 17:06 and 12-11 09:42. Its trigger is correctly given as likely, not reproduced."},
    {"severity": "info", "text": "The flip-back test (pads turned by hand, then rebuilt) and the 45-step travel were run on copies of A. Slider alone. In PX2, the evidence is that Preload's turned pads came right on rebuild, plus the auditor's forced rebuilds in both configurations."},
    {"severity": "info", "text": "The newest committed cad_sync record (2026-12-25_resynclast) has no preload_pads field, so the recorded-data test covers only Load until the next CAD read. The new sync code reads Preload and stops on a flip or a missing placement."}
  ],
  "summary": "Opened his saved PX2 read-only in SolidWorks: all four rear pads face forward as opened and after a forced rebuild in Preload and Load, with 0 errors after each rebuild; RearPin_TravelLimit reads back 52.367-216.807 mm, anti-aligned, plane to plane. File hashes match the change record and the backup zip holds both originals; by hand, the travel is still 164.44 mm (B -183.52 to -19.08); the 45-step travel log and the flip checks hold and no check was weakened. PASS."
}
```
