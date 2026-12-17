# Audit TRIG-STOCK #1 — PASS-WITH-NOTES
Run 2, 2026-12-17T01:19:12+01:00, branch `run2/TRIG-STOCK`.

I recommend **PASS-WITH-NOTES**. Nothing I checked would produce a wrong part, a wrong stop angle or an unsafe mechanism.

**What I checked against the acceptance lines**
- **Diff and protected paths:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/` changed. No test was weakened, so I didn't re-run the targeted tests.
- **SolidWorks (read-only):** I opened `A. Slider` without saving, rebuilt it, and closed it again.
  - What's Wrong is empty. There are 155 mates and none has an error; the only suppressed one, `TriggerInitial`, was already there in CAD-D5.
  - The new mates `Concentric88`, `Coincident169`, `Distance99` and `Distance100` are present. The detent wire's mates (`Distance73`–`75`) and the broken old ones are gone, and so is the `DetentWire-1` part.
- **Parts as read in the CAD:**
  - The stop bolt is Ø4, with its ends at y = ±12.000, so it sits 0.5 below both outer plate faces.
  - The bushes are Ø6.0. The bore is offset 0.2000 from the bush axis at 22.8°, which matches the twin's stop rows.
  - The plunger is Ø3.0 and now points the right way: it runs from z −2.16 to 4.50, so its back end meets the spring top at −1.96 and its tip sits at the bolt's underside (z 4.42).
  - The spring has a 2.6 mm inner diameter.
- **Backup:** the zip exists (72 MB, 21:40). The snapshot records 231 entries, testzip OK, and all 13 saved files in it; I didn't re-open the zip myself.
- **Shopping and tools lists:** P04 and P24 are out, P37 (the Ø4 × 24 dowel) is in, and the Ø6.5 reamer (T02) is out of the tools list. The bench sheet no longer mentions the detent wire or the 45° turn cap.

**My own checks of the main numbers**
- **Rest stop:** taking the logged overlap volumes to the 2/3 power gives a straight line in angle. It reaches zero at −0.8053°, matching the handoff and moving only 0.0001° from before.
- **Overtravel stop:** the same method gives 19.871°, a 0.006° change, well inside the 0.05° limit.
- **Volumes:** the plate-hole change (4.909 × thickness) and the bolt volume (298.71 mm³) both check by hand.
- **Bolt strength:** the full Ø4 section at about 300 MPa against 1300 MPa matches HW-SIMPLIFY's factor of about 4.3. That is stronger than the old necked bolt.

**Decisions:** each one works within the margins and none lowers one. The 45° turn cap was only there because of the detent wire, so dropping it is justified. Using one channel depth (2.15 per half) only gives the plunger play along the bolt's axis, which doesn't change the contact.

**Notes (none blocking)**
1. **Frame label:** in the opened `A. Slider` the bolt sits at x −355.52, not at −223.0811 − 141.3626 = −364.44. The handoff's change log also gives the plunger tip as "B(…) in A. Slider (x_A)", which mixes two frames. Positions relative to each other are consistent, so this only needs the label fixing.
2. **Safety stop angle:** it was not re-measured. It is argued as unchanged because its features weren't touched and the edits are 13 mm or more away, which is plausible.
3. **Dowel fit:** an ISO 8734 m6 dowel in the Ø4 H7 bush bore can be a press fit. The handoff already names the drill shank as the fallback.
4. **Plate cover gap:** with the bolt now 0.5 recessed, the gap between the bolt ends and the lever plates is about 0.8–1.5 mm. The bench sheet still says 0.3–1.0.
5. **P37 price:** not read yet, so P37 is left out of the totals for now.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Frame label: in the opened A. Slider the stop bolt axis is at x -355.52 (bush and plunger consistent with it), not x_B - 141.3626 = -364.44; the change log's plunger tip 'B(-364.5796, 0, 4.4184) in A. Slider (x_A)' mixes frames. Positions relative to each other are right; fix the label or the offset statement next time the snapshot is touched.",
    "Safety stop angle not re-measured; argued unchanged by construction (SAFE-NEW features untouched, edits >= 13 mm away). Plausible; re-read it with the follow-up latch twin / TRIG-CHK1 rerun.",
    "ISO 8734 m6 dowel in a Ø4 H7 bore is a transition-to-press fit; the handoff names the h8 drill shank as fallback. Consider making the shank the default if 'push out for service' matters.",
    "Bench sheet step 6 says the lever plates cover the bolt ends at 0.3-1.0 mm; with the new 0.5 recess the gap is about 0.8-1.5 mm.",
    "Plunger section 3.1 wide x 4.3 deep (one 2.15 depth): the play is along the bolt axis, so contact is unaffected; noted only.",
    "P37 price not read (in_totals no); order B total excludes it until read."
  ],
  "summary": "Checked the diff (protected paths untouched), the bolt, bush, plunger and spring geometry and the mates in a read-only SolidWorks rebuild of A. Slider (What's Wrong empty, 155 mates without errors, DetentWire gone, bolt Ø4 ends ±12, bush offset 0.200 at 22.8°, plunger the right way round), recomputed the rest and overtravel first contacts (-0.8053°, 19.871°) from the logged volumes, and hand-checked the volumes and bolt stress. The backup zip was checked as present (contents per the snapshot), the shopping and tools lists by grep. Everything meets the acceptance lines; only frame-label and wording notes remain."
}
```
