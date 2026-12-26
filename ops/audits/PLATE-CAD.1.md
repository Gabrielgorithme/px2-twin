# Audit PLATE-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-26T17:47:50+01:00, branch `run2/PLATE-CAD`.

The PLATE-CAD edit passes with notes: the saved CAD is what the handoff describes, and I found no blocker.

**CAD state**
- The five live files match the replay's end hashes. The three backup files I checked match the "before" hashes.
- I opened the parts and PX2 read-only and saved nothing. All five parts rebuild with 0 errors.
- PX2 rebuilds with 0 errors in `Preload` and `Load`, and none of its 32 top-level mates is in error.
- The bolt guide sits on both pocket floors.

**Limits**
- The room to the carriage is 0.217 mm against 0.2 mm. This is the builder's figure; I checked its method but did not re-run it.
- Row 28 reads "One accidental dry fire: no yield, no fracture". Its string load is defined as the one "nine dry fires in ten stay under", so I judged at 9 in 10, and nothing yields there.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "BoltGuide front lug: u 0.86 to 0.87 at 9 in 10 with 0.05 mm play (target 0.85), and 1.08 in the worst of 30 dry fires (GUIDE-GLUE had 0.80 and 0.95). Before the guide is machined, try a larger round than R2.0 at the lug's ends (longer front pocket or shorter lug) and re-solve that spot. Geometry comes first under the lock, and this is the only part of the edit over the target."},
    {"severity": "follow_up", "text": "MidPlateV2 rear pocket: u at 9 in 10 rises from 0.62 at 0.05 mm guide play to 0.75 at 0.10 and 0.85 at 0.15, and the worst runs yield from 0.10 mm up (1.10, 1.13). Put the 0.05 mm play, with its 0.1 mm maximum, on the plate and guide drawings and in the assembly steps as a feeler-gauge check, because the margin depends on it."},
    {"severity": "follow_up", "text": "Bolt guide to NutV2 while the nut turns: the 0.94 mm is a hand figure from GUIDE-GLUE and was not read on the saved CAD. Sweep the nut against the new guide, whose rear underside is 0.5 mm lower, at the next CAD resync. In the static Load pose I read 7.29 mm."},
    {"severity": "info", "text": "The builder's Load check of the guide was lost to the SolidWorks crash. I read closest distances from the guide in Load instead: 0 mm (seated contact) to both inner plates, 5.70 mm to the carriage plates, 11.76 mm to the carriage dowels, 7.29 mm to the nut, 4.22 mm to the string. Closest distance does not separate contact from a small overlap at the plates; Preload was reported with no overlap. SearStopSleeve and the suppressed Preload strings gave no reading."},
    {"severity": "info", "text": "The room of 0.217 mm is nominal, 0.017 over a guideline (rule 19, agent convention), and the method reads up to 0.01 mm too large. It meets the acceptance line but is smaller than his mill's scatter of 0.03 to 0.05 mm."},
    {"severity": "info", "text": "The 129 '~$' lock files named in the handoff are no longer in his PX2 folder; nothing is left to clean up."}
  ],
  "summary": "Verified on the live CAD, read-only: 5 file hashes equal the replay's, 3 backup hashes checked, 0 errors in the parts and in PX2 (Preload and Load), 32 top-level mates with no error, volumes as recorded, guide seated on both pocket floors; lug-to-pocket fits checked by hand and the strength table recomputed from the loads files.\nRoom 0.217 mm (builder's value, method reviewed, not re-run) meets 0.2 and the old/new picture is there; no check weakened, no protected file touched. PASS with notes, mainly the guide's front lug at u 0.87."
}
```
