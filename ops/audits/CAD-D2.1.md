# Audit CAD-D2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T13:31:34+01:00, branch `run2/CAD-D2`.

I'm passing CAD-D2 with notes. Nothing I checked produces a wrong part, a wrong number or an unsafe mechanism. I made no edits to the branch and saved nothing in SolidWorks.

**Files and tests**
- The branch changes only docs, the snapshot, the classification entry, a check script and its readback file. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed, and no test was weakened.
- The backup zip exists: `PX2_backup_2026-12-03_CAD-D2_run2.zip`, 65.2 MB.
- I re-ran `check_sear_outline.py` and got the claimed figures: 0.0058 mm from the table outline (limit 0.01), and areas of 142.966 against 142.933 mm².

**Live SolidWorks read**
- **Sear:** three bodies, 708.6666 mm³ and 5.5276 g, material 1.7225 (42CrMo4). There are no rebuild errors. Sketch1, CheekSketch and ForkSlotSketch are fully defined. Sketch2, Cut-Extrude1 and the under-defined Sketch3 are suppressed.
- **New parts:**
  - SearRoller is 77.828 mm³ and 0.599 g.
  - SearRollerAxle is 21.991 mm³.
  - SearNeedle is 3.770 mm³.
  - All three are Alloy Steel, fully defined, with no errors, and carry the tolerance and spec properties.
- **Assembly:** A. Slider has no errors. Concentric26 and Distance4 are healthy, and Parallel7 is suppressed and handed to CAD-D4. PX2 shows only the existing MirrorA. Cam-3 warning, and nothing is left unsaved.

**Hand checks**
- **Table positions:** mapping the sketch dimensions through B x = Sx + v, B z = Sz − u gives exactly the table's lock pin, keep-out centre and axle.
- **Sear volume:**
  - Centre plate: (89.486 − 11.977 of holes) × 7 = 542.56 mm³.
  - Each cheek: (89.284 − 15.904 of holes) × 1.75 = 128.41 mm³.
  - The fork slot removes 90.7 mm³, about 5.2 × 17.4 mm² of plate.
  - Total: 451.84 + 2 × 128.41 = 708.67 mm³.
- **Roller:** π/4 × (36 − 16) × 5 = 78.54 mm³. Taking off the two R0.3 edges (about 0.7 mm³) gives 77.84, against 77.828.
- **Axle and needles:** π × 1² × 7 = 21.99 mm³ and π/4 × 4.8 = 3.77 mm³.
- **Fit:** 9 needles of Ø1 sit on a Ø3 pitch circle, about 9.42 mm round, so they fit. The roller is 5.0 wide in a 5.2 slot, and the 7 mm axle spans 5.2 + 2 × 0.9.

**Builder's decisions**
- The three-body sear, the 1.75 + 7.0 + 1.75 stack with no gaps, and the full R2.0 lug all work, and none lowers a margin.
- The R2.0 lug stays inside the roller's outline, and the union still matches the table.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Established fact quotes the axle as B(-201.8642, 0.6512) '(from CAD)'; mapping the CAD sketch dims gives (-201.8643, 0.6511) as the check script prints. That is the table value, not the CAD readback. The difference is 1e-4 mm rounding, so it is harmless, but the label and number could quote the script output.",
    "Table 3.4 says the pivot is Ø3.000 H7 while CAD-D.md section 4 calls the pivot bores H6. The sear's own Ø3 bore fit (bonded h5 pin) should be settled on the CAD-Z drawing.",
    "Fork-slot floor corners are drawn sharp in a hardened 4140 part. CAD-D4/CAD-Z should give them a radius (slot cutter or wire-EDM corner) so the 0.9 walls do not start a crack at a sharp root.",
    "Roller, axle and needle 'materials as the table says': table 3.4 names no grade. Using the Alloy Steel card with the real spec in a property is a reasonable choice."
  ],
  "summary": "Read the Sear, SearRoller, SearRollerAxle and SearNeedle parts and A. Slider live in SolidWorks (volumes, masses, materials, sketch status, zero errors, Concentric26/Distance4 OK, Parallel7 suppressed), confirmed the backup zip, re-ran the outline check (0.0058 mm), and hand-checked the volumes and the sketch-to-B mapping against table 3.4. All agree; PASS-WITH-NOTES for minor labelling and drawing items."
}
```
