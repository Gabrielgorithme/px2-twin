# Audit BOLT-G #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T03:20:24+01:00, branch `run2/BOLT-G`.

I found no blocking defect. My verdict is **PASS-WITH-NOTES**.

**What I checked**
- **Diff:** one commit with new files only. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **`rail.py`:** the only change is a `preload_N` field that defaults to 0, so BAL-05's runs come out the same. The two new tests add checks and no existing test was weakened.
- **String clearance:** worked by hand at (−40.09, 3.345). Floor z 23.432, lid 0.166 (on the taper), top 23.599, so the string centre must be at 25.099 or higher. The string is at 25.389, giving **+0.290**, which matches the study output.
- **Design heights:** the drawing heights z 23.330 / 23.631 match the floor line plus 0.30 / 0.15.
- **Rail re-run:** with the walls cut, B250 front lift is 0.239 / 0.130. That matches BAL-05's walls-cut row, and taking the foot out changes the lift by 0.001 mm or less.
- **Forces and stresses, by hand:**
  - Push on the carriage: 2.08 × tan(45° + 11.3°) = 3.12 N, which is about 0.74 N at the hand.
  - Hertz contact of the foot on the shaft: p0 = 460 MPa on B250, as reported.
  - Torsion spring: 32 × 92 / π gives 937 MPa.
  - Muzzle-down hold on B250: 0.31 N against 0.159 N weight, so 1.9 × weight.
- **Guide to nut (option R):** the bottom-rear corner (−172.146, 20.42) is 1.09 mm from the nut's swept circle, as reported.
- **Dry fire:** zone B's 1.64 mm margin matches DRY-PAST's nock position at x −27.14.

**Notes (none changes a pass/fail or what gets built)**
1. **Arm to nut clearance is 3.86 mm, not 10.49.** `hold_arm_check.py` measures only to the polygon's corner points. Measuring to the polygon itself gives 3.86 mm with the arm down, rising to 6.1 mm at the 6.85° lift. That is still clear. The numbers to fix are in the handoff §3.4 table and `hold_arm_check.json`.
2. **The first recorded fact is worded loosely.** The zone A lid is a taper, 0.30 mm above the floor at the rear end down to 0.15 mm at x −24.0. It is not a flat 0.15, and "was 0.30" names no earlier state. The +0.29 mm clearance is taken at x −40, where the lid is about 0.17. The design doc states the taper correctly.
3. **The zone B dry-fire margin rests on one string stiffness.** DRY-PAST only ran EA 300 kN. A softer string may reach further forward, so check this before the front walls are final. The handoff already lists it.
4. **The rail model only sees the side view.** Sideways bolt stability with the walls cut is not modelled; this was accepted with BAL-05's walls-cut proposal. The foot's effect on convergence was not re-run, but the sensitivity table shows it moves the lifts by 0.001 mm or less.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Arm vs NutV2 swept circle is 3.86 mm (6.1 at the 6.85 deg lift), not 10.49 as in handoff 3.4 and hold_arm_check.json: nut_gap measures to polygon vertices only; use arm.distance(Point(NUT_PIVOT)) - NUT_R. Still clear, nothing built changes.",
    "Recorded fact 'zone A lid 0.15 mm above the trough floor (was 0.30)' should read 'lid tapering 0.30 (rear end) to 0.15 (x -24.0) above the trough floor'; the +0.29 string clearance is at x -40 where the lid is ~0.17. docs/cad/BOLT-G_design.md has it right.",
    "Zone B 1.64 mm dry-fire margin rests on DRY-PAST at EA 300 kN only; check the softer end of the EA band before the front walls are finalised (already in the handoff's ideas).",
    "Rail model is x-z only: lateral stability of the bolt with the walls cut is not modelled (accepted in BAL-05); the foot's effect on convergence was not re-run, though the sensitivity table shows it moves the lifts by 0.001 mm or less."
  ],
  "summary": "Checked the diff (rail.py preload default 0, added tests only, no protected files) and re-derived by hand the string clearance +0.290, design z heights, BAL-05 walls-cut lift match, carriage push 3.1 N, Hertz 460 MPa, spring 937 MPa, muzzle-down hold, guide-nut 1.09 and the zone B dry-fire 1.64.\nOne clearance is misreported (arm to nut 3.86 not 10.49) and one fact is loosely worded, but both stay clear and change nothing built: PASS-WITH-NOTES."
}
```
