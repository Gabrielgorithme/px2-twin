# Audit AXLE-LENGTH-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T23:15:22+01:00, branch `run2/AXLE-LENGTH-CAD`.

The work passes: both axles are 26.1 mm with R1 ends in his saved CAD, and a good backup exists. My own read-back didn't finish, because the local SolidWorks stopped answering partway through. The gap and overlap numbers therefore rest on the builder's record plus the cross-checks below.

**SolidWorks needs restarting.** I ran the builder's `readback.py`, which saves nothing. It failed after 325 s with "RPC server is unavailable" while opening an assembly. SolidWorks still doesn't answer, although `SLDWORKS.exe` (PID 24708) was still listed. I left the process alone. The two axle files and both cam assemblies still have the recorded hashes, but `~$` lock files are left in the PX2 folder.

**What I checked**
- **Files:** the SHA-256 of both axles and both cam assemblies on disk match the record.
- **Backup:** the zip is intact, its hash matches, and it holds both old 25 mm axles.
- **Volume:** my hand calculation gives 704.911 mm³ for the old axle and 730.472 mm³ for the new one, the same as the CAD.
- **Gap:** AXLE-BEND's separate measurement puts the bore floor at 4.6 + 8.5 = 13.1 mm. With the axle end at 13.05 mm, that leaves 0.05 mm. The R1 end clears the R0.5 corner of the bore.
- **Scope:** only the two axle parts were edited, and no test or check was weakened.
- **Overlaps:** the 14 in each cam assembly are all screws, and none involves the axle. The handoff written before the edit lists the same counts and volumes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Restart the local SolidWorks before the next CAD task: it stopped answering during this audit's run of docs/cad/AXLE-LENGTH-CAD/readback.py (RPC server unavailable after 325 s; SLDWORKS.exe PID 24708 was still listed but not answering COM). The script saves nothing, and the two axle files and both cam assemblies still have the recorded hashes. Stale ~$ lock files remain in OneDrive/PX2 (Assemblies, Bearings, Components, Fasteners); check that they clear after the restart, or the files may open read-only."},
    {"severity": "info", "text": "The auditor's own SolidWorks read-back did not complete, so the after-edit gaps, 0 rebuild errors and overlap list rest on the builder's readback_after.json, cross-checked by file hashes, a hand volume and AXLE-BEND's separately measured bore depth."},
    {"severity": "info", "text": "'0 interferences' is met for the axle only: each cam assembly has 14 modelled screw overlaps. No raw before-edit read-back file is committed; the evidence that they are old is the pre-edit handoff at 2fecfc6f, which lists the same counts and volumes."},
    {"severity": "info", "text": "readback_after.json uses the key axle_overlap_pairs while the committed readback.py writes axle_overlaps, so the record was reshaped or made by a slightly different version. The content is consistent."}
  ],
  "summary": "Verified on disk: hashes of both axles and both cam assemblies, intact backup holding the 25 mm originals, replay matching the rehearsal script, hand volume 730.472 mm3, and 13.1 - 13.05 = 0.05 mm gap against AXLE-BEND's separate bore reading; assembly note present, no check weakened.\nPASS with notes: my own SolidWorks read-back failed when SolidWorks stopped answering (his files are unchanged), so it needs a restart before the next CAD task."
}
```
