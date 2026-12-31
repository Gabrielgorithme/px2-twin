# Audit CAD-HASH-2027 #1 — PASS
Run 2, 2026-12-31T23:54:01+01:00, branch `run2/CAD-HASH-2027`.

I found nothing that blocks the merge. The re-stamps follow the rule in the acceptance lines, and the shape evidence holds up when I check it independently.

- **Hashes:** I re-hashed all 242 CAD files on disk, and they match the 31 December read. The unpacked archive holds all 212 of the 30 December hashes.
- **Shape:** I recomputed the volume and area gaps from the raw reads of 204 parts in 217 configurations. The largest is 1.46e-11 mm3, with face counts and materials equal.
- **Records against `main`:** 1323 + 121 sources changed, plus 36 hashes in the latch export and 14 in the STEP record. Each went from its 30 December hash to today's, and only the time and note fields changed beside it. The hash at export is kept and equals the value on `main`.
- **Nut:** its frozen hash changed only in `main`'s own commit `9020ace81`, after Gabriel's "Yes, update it". The branch differs from `main` nowhere in `cad_stale.py`, `tests/`, `run2/` or `ops/`.
- **Cam hash (the line the builder flagged):** I accept it.
  - `test_bolt190_cad_cam_fatigue_factor` says not to re-pin the hash for "another cam", but this is the same cam. Its raw reads before and after are identical in every configuration.
  - The volume also matches the 12-29 export (6892.57 mm3), and 19.368 g / 6892.57 mm3 gives 2.81 g/cm3, right for 7075.
  - The STEP hash, the FE and the ≥ 1.3 check are unchanged.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "LeftCam's hash in docs/cad/CAD-RESYNC-BOW/sw_export.json was re-stamped although test_bolt190_cad_cam_fatigue_factor says 'do not re-pin the hash' for another cam. Accepted: the raw reads of the old and new file are identical in every configuration, the hash at export is kept beside it, and the STEP hash, the FE and the >= 1.3 check are unchanged. The test's docstring still describes the hash as that of the file whose STEP was solved; that is now sha256_at_export."},
    {"severity": "info", "text": "For the 202 parts with a body, the proof covers the finished shape as saved (volume, area, centre of mass, box, face kinds and areas), not feature trees or sketches, and no rebuild was forced. The handoff says so."}
  ],
  "summary": "Re-hashed the 242 CAD files and the 212 archived ones, recomputed volume and area gaps from the raw reads (max 1.5e-11 mm3), and diffed all four re-stamped records against main: every hash goes from its 30 December value to today's. cad_stale exits 0; the cam fatigue, latch export, effort and cad_resync tests pass.\nThe nut's frozen hash was changed only by main on Gabriel's yes, and no test, limit, run2/ or ops/ file is touched by this branch: PASS."
}
```
