# Audit CAD-GAB3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T14:17:53+01:00, branch `run2/CAD-GAB3`.

**Verdict: PASS-WITH-NOTES.** I found no C1 defects in CAD-GAB3. Every acceptance line checks out in the live CAD, and the three notes below don't block.

**What I checked in SolidWorks:**
- **Mates and errors:** I opened PX2 from disk. It has no rebuild errors and no mate errors in Load or Preload (32 mates each).
- **Left cam tilt:** the left cam is at 0.000° in both configurations. The right cam is at 0.053° in Preload, which is its own existing tilt.
- **Cam positions:** both cam origins match the change log to 0.0001 mm.
- **3x27 dowel:** it now runs from y −13.5 to +13.5, flush with both plates, and its volume is 190.852 mm³. By hand, π·1.5²·27 = 190.85 mm³.
- **Edited parts:** the midarm, the dowel and the release block are all clean (`part_check`).
- **Release block:** 7075-T6 (SN), 39.475 mm³, 0.111 g. By hand, 39.475 × 2.81 = 0.111 g.
- **Handles:** as saved, both have no errors. A forced standalone rebuild throws Cut-Extrude, Sketch13 and Sketch19 errors, but the round-4 backup throws exactly the same ones, so they predate this task.
- **Material removed from the handles:** 274.36 mm³ on HandleLeft (273.12 relief + 1.24 dog-bone) and 267.84 mm³ on HandleRight, as claimed.
- **Backups:** all four zips exist and the round-4 zip passes its integrity test. The NutV2 hash is unchanged.

**What I checked in the branch:**
- Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was changed.
- The pose-tool change only guards the empty-clash case and adds a 0–4.58° closing sweep, so no check was weakened.
- The cable's extra length in 3D matches a hand estimate: 1.22²/(2·120) ≈ 0.006 mm.
- I opened and closed PX2 without saving, and the worktree is clean.

**Notes:**
1. **Unexplained inventory diff lines.** Against the round-4 backup, both handles show `concave R8.000 faces 2→0`, and HandleRight also shows `cylinder faces 42→41`. These come from the relief band eating the handle's own R8 pocket-corner round and leaving a concave R3.8155 arc. That is benign and still millable, but the change log doesn't explain it. The builder said the diff would show only the added features, and it doesn't.
2. **Midarm stow gap.** The midarm's rear zone now clears the stowed MidPlateV2 by only 0.266 mm, down from 0.864 mm, as a side effect of the session-2 Sketch1 edit. There is no clash, and it is flagged for Gabriel. Sketch15's line still follows Fillet10's tangent edge, which leaves a 0.6 mm step in the outline that nobody designed. The gap number itself is labelled as simulated, which is correct.
3. **Export didn't update the twin.** The `cad_sync cosmetic` export ran, but the guard refused because of the backlog from earlier tasks. The accept commands for the cables and the release block are left for the coordinator. Two more pre-existing items are worth a later look: the 0.88 mm ligament on HandleRight next to the Ø7.5 hole, and TWIN-12's crank-pin and midarm rows.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "inventory_diff against _round4 shows 'concave R8.000 faces 2->0' on HandleLeft and HandleRight and 'cylinder faces 42->41' on HandleRight. These are the handles' own R8 pocket-corner round consumed by the relief band (replaced by the R3.8155 band arc, millable). Benign, but the change log does not explain them, contrary to its claim that the diff shows only the added features.",
    "Handles rebuilt standalone (ForceRebuild) show Cut-Extrude1/2/3, Sketch13 ExtRefFail and Sketch19 errors and a different volume. The round-4 backup shows the same errors, so they are pre-existing in-context/external-reference behaviour; the saved state is clean with no errors. Worth a separate cleanup task.",
    "PlateMidarmV2 rear-zone stow gap is 0.266 mm (was 0.864) after the session-2 Sketch1 edit. Sketch15's line still follows Fillet10's tangent edge (an undesigned 0.6 mm step in the outline). No clash, flagged for Gabriel; a follow-up could re-select or drop Fillet10 there.",
    "cad_sync export ran but the guard refused (backlog), so the twin meshes are not updated. Accepts for LoadCable*_ext and TriggerReleaseBlock are left for the coordinator. The 3x27 Dowel and the midarm pair need a look at TWIN-12's rows before accepting.",
    "Pre-existing HandleRight 0.88 mm ligament between the pocket wall and the Ø7.5 hole is untouched by this task, but worth a check if that section is loaded."
  ],
  "summary": "Re-checked live CAD in SolidWorks: PX2 has no rebuild or mate errors in Load and Preload, left cam tilt 0.000 deg (right 0.053), dowel y -13.5..+13.5 at 190.852 mm3, block 7075 at 0.111 g, handle removal 274.36/267.84 mm3; inventory_diff and part_check run against the round-4/round-2/session-1 backups; pose-tool diff not weakened; hand checks on volumes, masses and the cable's 3D excess agree. PASS-WITH-NOTES: the only gap is two unexplained but benign inventory_diff lines on the handles."
}
```
