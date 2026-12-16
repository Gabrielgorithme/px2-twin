# Audit PLATE-FIX #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T01:48:41+01:00, branch `run2/PLATE-FIX`.

I'm passing PLATE-FIX with notes (`PASS-WITH-NOTES`). Nothing I checked gives a wrong part, a wrong number or an unsafe mechanism.

**CAD**
- **Materials:** the twin re-read record lists all five changed parts at `7075-T6, Plate (SS)`, density 2.81. Volumes match the handoff, and the masses work out (+4.07 % each, +6.88 g in total). Every other part with "Plate" in its name was already 7075.
- **Saves and backup:** the five plate files were saved between 18:13 and 18:16 on 12-15, after the backup was made. PlateSliderV3_M was not touched. The backup zip's sha256 matches the handoff, it tests clean, and it holds 225 files. Its copies of the plate files are the right ones, made before the edits.
- **Rebuild:** "What's Wrong" is empty and the rebuild succeeded.

**Numbers**
- **7075 fatigue limit:** I re-derived the 358.9 MPa figure by hand (Basquin at 50 000 reversals, then a Goodman correction) and got about 359 MPa.
- **Margins:** 358.9/278 = 1.29, 503/278 = 1.81, 347.6 × 37/40 = 321.6 giving 1.12, 397.4 × 37/40 = 367.6 giving 0.98, and 114.2 × 37/35 = 120.7 giving 2.97. The riser bearing is 379/49.5 = 7.7 MPa and 1900/49.5 = 38 MPa.
- **Sources:** every stress in the verdict table traces to its source handoff.
- **Convergence:** the r 0.75 corner moves +0.8 % between the two finest meshes and r 0.5 moves +2.6 %. The coarser pair was not converged, and the handoff says so.
- **Plausibility:** the stress rises 1.14× from r 0.75 to r 0.5, which fits an estimate that scales with the square root of the radius.
- **Riser corner:** the measured faces back the "edge of a contact patch" reading. Within 0.11 mm of both quoted points the riser has only its flat rear face and convex chamfers. The holder face is coplanar with a 0.004 mm gap, and its inner round starts at y 56.908.

**Decisions:** all 11 keep or raise margins. The twin still judges these plates against 276 MPa, which shows them more loaded than they are, so it errs on the safe side.

**Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "DESIGN_LOCK s6 asks for a change log under docs/cad/ and a snapshot under data/cad_snapshots/; neither was committed. For a material-only change the handoff's 'What was changed in the CAD' table and docs/fe/platefix/cad_read_2026-12-15_platefix.json cover both, so this is a process gap, not a defect. A later CAD task could add a 2026-12-15_PLATE-FIX snapshot.",
    "The CAD read record shows open {errors: 2, warnings: 32}; every earlier record has errors 0. OpenDoc6 error 2 is swFileNotFoundError, so some referenced file was missing when PX2 opened. All 119 parts were read, What's Wrong is empty, and a material change cannot cause this (probably another task's new parts), but the handoff does not mention it. The coordinator should check which reference PX2 cannot find.",
    "Established fact 1 puts the E40 stress (347.6) next to the E37 fatigue margin (1.12); at E40 the margin is 1.03. Wording 'margin 1.12 at E37 (1.03 at E40)' would be clearer. The handoff table states it correctly.",
    "The r 0.75 window-corner margin (1.12, thin) relies on the CAM / drawing note 'head pocket floor: corner-radius end mill r 0.75' on PlateSliderV3 and _M. It is in the handoff's ideas list but on no drawing yet; it should not be lost before machining.",
    "The twin's plate allowables are still 276 MPa (manifest.d FE-COCK / FE-HANDLE / FE-MOVE3, rows_hand.json), which is on the safe side. The follow-up is listed in the handoff's ideas."
  ],
  "summary": "Checked the five plates at 7075-T6 in the CAD read record (masses, volumes, mtimes vs backup), the backup zip (sha256, testzip), the verdict table against its source handoffs, and FE convergence. Hand-derived the 358.9 MPa Goodman allowable, every margin and the riser bearing, and confirmed the contact-patch geometry. Nothing wrong found; PASS-WITH-NOTES (change log and snapshot not committed, open error code 2 not reported)."
}
```
