# CAD-GAB2B handoff: cam assembly and its mirror (2026-12-05)

Change log with every number: `docs/cad/CAD-GAB2B.md`. Snapshot: `data/cad_snapshots/2026-12-05_CAD-GAB2B_cam_mirror.json`.
Backup: `OneDrive\PX2\_backups\PX2_backup_2026-12-05_CAD-GAB2B_run2.zip`. Values are `from CAD` unless labelled.

**Done:**
- **1:** the right cam is held, in Load and Preload.
- **10:** zero yellow mates in MirrorA. Cam, proven by closing and reopening PX2 twice.
- **6:** M4x14 on all limb clamp screws, both sides (four per cam assembly).
- **8, cam part:** TIP-PIN's dowels now live in A. Cam and in MirrorA. Cam.

## Answers for Gabriel

**Why the yellow mates kept coming back.** One screw on the right side, the countersunk M3 that holds the outer clamp
plate, had been set to "Fixed" inside MirrorA. Cam.
- Its countersink mate then pinned the clamp plate in place.
- So the cam's two own mates (centred, and 0.4 mm from the plate) became one too many: yellow.
- The mirror feature in PX2 rebuilt MirrorA. Cam's mates every time PX2 opened, so deleting a mate only lasted until
  the next open.
- The screw is now free, like on the left side.

**The mirror feature itself is gone ("dissolved").** MirrorA. Cam is now an ordinary assembly, held to the right limbs
by its own mates. When A. Cam got the two dowels, the old mirror feature tried to rebuild the right side from scratch:
- it threw away all of MirrorA. Cam's mates;
- it rewrote five mirror part files;
- it created four new files in SDSliderTest.

I undid that: the five files were restored from the backup and the four new files moved to `SDSliderTest\_archive`.
It would do the same on every future change to the cam assembly. The cost: a change to A. Cam is no longer copied to
the right side automatically. In practice it already wasn't (the right side still had M4x12 screws when the left had
M4x18). The mirrored part files (MirrorLeftCam, MirrorLimbClamp, …) still follow their left-hand parts.

**Right cam.** It is now held to its limb exactly like the left one: one angle mate in Load and one in Preload, plus the
clamp mates. The right limbs in A. Riser are not perfect mirrors of the left ones (0.01–0.10 mm). So the right cam
assembly now sits 0.10 mm (Load) to 0.11 mm and 0.06° (Preload) off a perfect mirror of the left side, because it
follows its own limb.

**M4x14 screws and thread engagement.**
- **Stack:** clamp grip 3.0 + 5.10 + 2.0 = 10.1, then one washer, then the nut.
- **In the CAD:** the screw tip ends 0.40 mm past the nut, so the whole nut is threaded.
- **With real parts** (`assumed` catalogue values: ISO 4762 M4x14, fully threaded; ISO 7089 washer 0.7–0.9; ISO 4032
  nut 2.9–3.2 high):
  - engaged length = the smaller of the nut height and 14 − 10.1 − washer, i.e. 3.0–3.2 mm;
  - that is 4.3–4.6 turns of the 0.7 mm thread, about 0.75–0.8 of the screw diameter;
  - at the short end of the screw's length tolerance (−0.35) with a thick washer it is 2.65 mm (3.8 turns).
- **Strength (`assumed`):** that still holds about 8 kN against stripping (class 8 nut). The clamp load is about 2 kN per
  screw at snug torque (CAD-GAB2's estimate for the PLA spacer). So no spare length, but enough thread.
- **Before:** the left M4x18 stuck out 4.4 mm. The right M4x12 had only 1.15 mm in the nut.

**Tip dowels.**
- The four 3x10 dowels are now parts of A. Cam (two) and MirrorA. Cam (two), mated to the clamp's tip hole as TIP-PIN
  did, in the same place.
- They were removed from the PX2 top level with their 8 mates; no file was touched.
- The Load mate that lined the left limb's hole up with the dowel now lines it up with the clamp's dowel hole (same
  axis). The right side got the same mate.

## Functions table

| Function | Before | After | Item |
|---|---|---|---|
| Right cam held against rotation | free (no mate) | angle to its limb in Load (318.021°) and Preload (229.412°), fully defined | 1 |
| Right cam pose vs mirror of left | exact mirror (placed by the mirror feature) | own limb: 0.10 mm (Load), 0.11 mm / 0.055° (Preload) | 1 |
| Left cam pose | – | unchanged in Load; Preload pre-existing under-definition (0.05° wander) | – |
| MirrorA. Cam mate health after reopen | 2 over-defined mates, rebuilt each open | 0 errors, stable mate set, 2 reopens | 10 |
| Clamp screw thread in the nut | left full (+4.4 proud), right 1.15 mm | all 8: full nut, tip +0.40 (model); 3.0–3.2 mm real (`assumed`) | 6 |
| Tip cross pin location | PX2 top level (4 dowels, 8 mates) | in A. Cam / MirrorA. Cam, same place, no interference | 8 |
| Left clamp to limb in Load (`Concentric30`) | limb hole ↔ top-level dowel | limb hole ↔ clamp dowel hole (same axis) | 8 |

## Decisions

1. **Dissolve MirrorComponent1 instead of keeping it live.**
   - Alternatives:
     - keep it and only unfix the screw (enough for item 10 alone);
     - re-make the mirror through the UI (no UI tool in this session; the API can't edit it).
   - Why: any change to A. Cam's components makes the stale feature rebuild the right side with no mates. It also
     writes and creates mirror part files, and the regeneration test did exactly that. Items 6 and 8 need A. Cam
     changes. The dissolved mirror keeps every existing part and position.
   - The auto-copy it removes was already not working (M4x12 vs M4x18).
   - Gabriel's §6 edit "untick create opposite hand in MirrorComponent1" has no target any more. For the screws it is
     done.
2. **Unfix `MirrorM3x8 Countersunk-1`, which is the real cause of the yellow mates.**
   - Alternative: delete the cam's Distance mate in the seed.
   - Rejected: the seed is right, and only the mirror had the extra Fixed.
3. **Right side held to its own limbs (mirrors of the left mates), not to the left assembly.**
   - Alternative: a symmetric pose copied from A. Cam.
   - Why: the right cam is clamped to the right limb physically. It accepts the 0.1 mm limb asymmetry of A. Riser
     (reported, not changed).
4. **Mirror-side screws are the plain M4x14, not a new opposite-hand copy.**
   - It matches Gabriel's intent (fasteners not opposite-hand) and creates no new file.
   - The three formerly Fixed screws are now mated like the seed screws, because PX2 kept stale positions for fixed
     children of the flexible mirror.
5. **Dowels mated to each clamp (including the pattern-instance clamp LimbClamp-2) instead of added to the pattern.**
   - It's simpler, and the mirror's second clamp is a fixed plain part anyway.
6. **`Concentric30` re-pointed to the clamp's dowel hole rather than to the moved dowel.**
   - It's structural-to-structural, per Gabriel's mate rule.
   - It's the same axis, so nothing moved.
7. **The regeneration damage was reverted from the backup zip, not repaired.**
   - The five files were byte-for-byte restored and the four new files archived (never deleted).
