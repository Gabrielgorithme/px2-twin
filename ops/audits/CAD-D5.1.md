# Audit CAD-D5 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T09:47:46+01:00, branch `run2/CAD-D5`.

I checked everything I could on the live model. Verdict: **PASS-WITH-NOTES**.

**What holds up**
- **Gabriel's decision is on record.** The inbox file `run2_state/inbox/applied/20261204_085737_492131_unblock_CAD-D5.json` holds his 12-04 09:00 instruction. Removing the Safe position, shortening the bolt to 25.0 and making its ends flush is his choice, not the builder's.
- **Bolt measured in SolidWorks:**
  - Volume 267.0499 mm³. Material is Alloy Steel, which gives 2.056 g.
  - Sketch1 is fully defined, with D6 = 25 and the other values as the change log says.
  - The part has no rebuild errors.
  - The bolt's box in PX2 runs from y −12.5 to +12.5, so it is flush.
- **Hand check on the volume:** a Ø4 × 25 cylinder is 314.2 mm³. Taking off the Ø2.6 neck (about 44.5), the V-groove (about 1.0) and the chamfer (about 0.5) leaves about 268. That matches 267.05.
- **Detent wire hold:** a Ø0.5 wire in a 90° V-groove 0.3 deep has its contact at y 12.43. It has to lift 0.196 to climb out of a full groove, and 0.146 to get over the edge where the groove runs out at the bolt end. Both match the handoff.
- **No interference at rest.** I intersected the bodies myself in PX2. The bolt shows 0 mm³ against PlateArm-1, PlateArm_ M-1, both eccentric bushes and OutPlateV2. The only overlap is the detent wire at 0.1006 mm³, which is its designed preload.
- **A. Slider mates:**
  - 137 mates: 0 with errors, 0 suppressed and no Lock mates left. The only suppressed entry is the empty Run 1 folder "TriggerInitial".
  - The new mates match decisions 18 and 19, and all of them are to structural parts.
  - The last mate was created at 09:11:23 and A. Slider was saved at 09:11:39, so they are in the saved file. The 101 documents still flagged as modified are the load-time flags handoff decision 20 explains; PX2 itself is saved.
  - PX2's "What's wrong" list shows only the three entries CAD-FIX recorded before this task.
- **Files:** all three backup zips exist. `SafetyStopBolt.step` (09:21) is newer than the part's last save (09:02). The snapshot contains the facts the builder wants recorded, with the numbers it quotes. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Not checked:** I did not rerun the motion sweeps for the trigger, sear, nut or lever. I only checked the rest pose. The tests were not rerun either; the orchestrator already passed them.

**Notes (none block)**
1. `docs/trigger_hw/trig_hw.py` still computes numbers for the Safe position, which no longer exists. The handoff flags this; a later task should remove or mark them.
2. Handoff decisions 4 and 16 still describe the 32 mm bolt (grooves at 2.25 / 5.25, red band, Safe bearing). Decision 18 replaces them, but they should say "superseded" the way decisions 12 and 14 do.
3. Toward −y the wire only has to lift 0.146 instead of 0.196 to escape, and with the lever open the lever plates only catch the bolt after about 1 mm. The wire is effectively the only axial hold. That works, but a test-fit of the wire preload on the real part is worth doing.
4. The volumes before and after for the bolt are from CAD. The wire-lift and bearing numbers are labelled `assumed`, which is correct.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/trigger_hw/trig_hw.py still computes Safe-position numbers (safe_travel_TR_deg, safe_load_N_at_150N_finger, Safe bearing) for a bolt that no longer has a Safe position; flagged by the builder, needs SAFE-NEW or a follow-up to retire or mark them.",
    "docs/handoffs/CAD-D5.md decisions 4 and 16 still describe the 32 mm bolt (grooves at 2.25/5.25, red band, Safe engagement and bearing); decision 18 supersedes them, so mark them superseded as 12 and 14 are.",
    "With the Fire groove running out through the end, the wire lifts 0.146 instead of 0.196 to release toward -y, and with the lever open the lever plates only stop the bolt after about 1 mm; the wire is effectively the only axial retention, so test-fit the wire preload on the built part.",
    "Not re-run in this audit: the trigger, sear, nut and lever motion sweeps (only the rest pose was intersected independently)."
  ],
  "summary": "Checked Gabriel's 12-04 option (a) instruction, then in live SolidWorks: bolt volume 267.050 mm3 (hand estimate ~268), sketch fully defined with D6 25, part error-free, ends at y +-12.5; independent body intersection at rest is 0 against both lever plates, the bushes and the plate, and 0.1006 mm3 only on the detent wire (designed preload); A. Slider has 137 mates, none in error or suppressed, no Locks, saved after the last mate; backup zips, STEP after the last save, snapshot facts and protected paths all OK. The motion sweeps were not re-run. PASS-WITH-NOTES (stale Safe numbers in trig_hw.py and handoff decisions 4/16, thinner wire retention toward -y)."
}
```
