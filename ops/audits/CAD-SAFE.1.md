# Audit CAD-SAFE #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T21:13:49+01:00, branch `run2/CAD-SAFE`.

**Verdict: PASS-WITH-NOTES.** Nothing wrong with the geometry, the numbers or how the safety works. I couldn't check the live model because SolidWorks wasn't running, so I checked the files on disk instead.

**What I checked by hand**
- **Safe stop angle:** I worked out the pivot-to-bolt geometry myself: radius 6.5637, bolt centre at −13.21°. With a sharp waist the bolt meets the trigger at 1.037°, which matches SAFE-NEW's 1.034°. The rounded R0.3 waist lets the trigger turn about 0.04° further, so the CAD's 1.074° is believable. The worst-case margin to the break is 0.85°, against the 0.64° limit.
- **Bolt volume:** 311.4 mm³ by hand against 311.677 in the CAD. At steel density that is 2.40 g.
- **Plate volumes:** the hole cut from MidPlateV2 (Ø4 × 2.0) is 25.13 and from MidPlate2 (Ø4 × 3.0) is 37.70, both matching the CAD exactly. On OutPlateV2, hole plus anchor plus about 12 mm of groove comes to about 43.7, against 43.81.
- **Detent wire volume:** about 6.95 by hand, against 6.921.
- **Plate hole position:** it is 6.390 ahead of and 1.5 below the CAD pivot at −215.8867. That gives B(−209.4967, 4.5), as SAFE-NEW §4 asks.

**Files on disk**
- **Backup:** the pre-task backup zip opens cleanly and passes the integrity test.
- **Unchanged parts:** NutV2 and the stop bolt are byte-identical to that backup.
- **Bolt and timing:** SafetyBolt is unchanged since round 1. The STEP files were written at 17:48, after the builder's last save at 16:32.
- **Protected paths:** the branch touches nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The latest delta is only the merge from main.

**Notes (none blocking)**
- The parts were saved again at 20:25–20:31, after this branch was committed: the plates, both trigger halves, A. Slider and PX2. That came from the evening's touch-ups or the frame grounding, not from this task. The `_round3` backup matches those saves. So the STEP files now predate the current part files, and CAD-GAB2 or CAD-SYNC should re-export STEP. I couldn't re-check rebuild errors or mates live because SolidWorks wasn't running.
- The tooth top is drawn 1.70 above the pivot along a flat tilted 1.53°. At rest it therefore sits at about z 7.81–7.84, not the 7.70 SAFE-NEW gives. That probably takes about 0.1 mm off the sear-spring coil clearance; the CAD sweep shows no contact.
- The "0.5–0.75 mm" interlock push values are just the sampling steps. By hand the shoulder first touches the slot after about 0.42 mm of push, well short of the 2.4 mm Safe groove.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "All the CAD-SAFE parts and assemblies (plates, both trigger halves, A. Slider, PX2) were re-saved at 20:25-20:31, after the branch commit (17:53), by the evening's touch-ups or CAD-GND, not by this task; the _round3 backup matches them. The 17:48 STEP files therefore predate the current part files. CAD-GAB2 or CAD-SYNC should re-export STEP for the plates and trigger halves.",
    "SolidWorks was not running during this audit, so rebuild errors and mates were not re-checked live. File-level checks instead: the pre-task backup zip passes testzip; NutV2 (SHA-256 9614f194...) and SafetyStopBolt are byte-identical to it; SafetyBolt is unchanged since round 1.",
    "Tooth top drawn 1.70 normal to the pivot along the 1.53 deg tilted flat, so at rest it sits at about z 7.81-7.84 in frame B, not SAFE-NEW's 7.70. The sear-spring coil clearance is probably about 0.1 smaller; the CAD sweep shows no coil contact.",
    "The 0.5-0.75 interlock push values are sampling steps. By hand the 30 deg shoulder meets the 3.00 slot jaws after about 0.42 mm of push, far short of the 2.4 mm Safe groove."
  ],
  "summary": "Hand-checked the Safe stop (sharp waist 1.037 deg, matching SAFE-NEW's 1.034; R0.3 blends give the CAD's 1.074; margin 0.85 vs 0.64), the plate hole at B(-209.4967, 4.5), and the bolt (311.4 vs 311.677 mm3), plate and wire volumes; checked the backup zip, the NutV2 and stop-bolt hashes and the STEP timing against the builder's saves. SolidWorks was offline, so nothing was checked live; later re-saves by other work leave STEP stale for the next task. PASS-WITH-NOTES."
}
```
