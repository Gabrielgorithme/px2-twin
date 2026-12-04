# Audit TIP-PIN #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T23:27:01+01:00, branch `run2/TIP-PIN`.

**TIP-PIN audit: PASS-WITH-NOTES. Nothing blocks.**

- **Branch scope:** the branch changes 8 files of its own, all under `docs/`, `data/cad_snapshots/` or `docs/tip_pin/`. Nothing it changes is under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The latest commit is a merge of main. Of its own lines, it only adds the TIP-PIN entry to `classification.json`.
- **Re-run:** `pin_sizing.py` gives the same JSON byte for byte (git status stayed clean).
- **Load direction:** the cited dry-fire reversals (+7.4 / +7.6 / +30.5 N per cam) match `docs/tip_load/tip_axial_table.md`. The design load of 150 N is about 5 × the worst one.
- **Hand checks on Ø3 at 150 N, all on one pin:** they match the handoff.
  - pin double shear: 150 / (2 × 7.07) = 10.6 MPa
  - limb bearing: 150 / (3 × 5) = 10.0 MPa
  - clamp bearing on the 2.0 wall: 150 / 6 = 25 MPa, margin 10
  - pin bending: 65.1 MPa × Z 2.65 mm³ ≈ 172 N·mm, a 1.15 mm arm. That fits a clevis with the load on the 2.0 wall, and Ø2 gives the same moment.
- **Limb hole:** net Z is 116.4 − 3.2 × 25 / 6 = 103.1 mm³ ✓. At the E 40 rear stop, 1975 / 103.1 = 19.2 MPa, which is 0.048 % at E 40, and × Kt 4.46 = 0.214 % against 0.77 %. Even if the whole exit moment reached the hole, the strain is 0.519 %, so the limit holds whatever moment model is used.
- **CAD:** the backup zip from before the first edit is there (`PX2_backup_2026-12-04_TIP-PIN_run2.zip`, 18:16). The snapshot records 0 of 242 components moved. The volume changes match π r² t.
- **Not verified live:** SolidWorks is not running (the ping failed), so I could not rebuild it myself. Zero rebuild errors and the mates rest on the builder's change log and snapshot.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "SolidWorks was not running at audit time (sw_ping: SldWorks not in the COM table), so zero rebuild errors and intact mates were not re-checked live. They rest on docs/cad/TIP-PIN.md and the snapshot (0 of 242 moved in Load; Preload per the change log). Worth a glance at the next SolidWorks session.",
    "The pin-bending arm (about 1.15 mm, back-computed from 65.1 MPa x Z 2.65 mm3) is not written out in the handoff. Stating the clevis arm used would make the check reproducible without reading pin_sizing.py.",
    "The moment-at-hole model (linear to zero at the end face, 7/17 of M_exit) is an idealisation that ignores the end-face eccentricity. The rigid bound (0.519 %, margin 1.48) covers it, so no change is needed.",
    "Three TIP-PIN backup zips exist (_run2, _round2, _round3). The change log names only the first, before the first edit, which is the one section 6 requires. Fine.",
    "Pin vs limb hole: in CAD the axes are 0.083 mm apart against 0.10 mm radial clearance, because of CAD-09's seat offset. That is harmless, since the real limb hole is drilled through the clamp, as the handoff says."
  ],
  "summary": "Re-ran pin_sizing.py (byte-identical), hand-checked shear, bearing, the pin-bending arm, the net Z and the hole strain (0.214 %, rigid bound 0.519 % < 0.77 %), the load-direction figures against tip_axial_table.md, the backup zip, the snapshot (0 moved) and that nothing changed under run2/ or ops/. SolidWorks is closed, so there was no live rebuild. PASS-WITH-NOTES."
}
```
