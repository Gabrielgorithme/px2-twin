# CAD-GAB2B change log: cam assembly and its mirror (2026-12-05)

Items 1, 10, 6 and the cam part of 8 of Gabriel's 12-04 review (`run2/specs/CAD-GAB2.md`, split in
`run2/specs/CAD-GAB2BC.md`).
- Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-05_CAD-GAB2B_run2.zip` (09:01, testzip OK, no
  CAD file newer at start).
- Snapshot: `data/cad_snapshots/2026-12-05_CAD-GAB2B_cam_mirror.json`.
- Scratch reads: `C:\PX2work\cad_scratch\cad_gab2b\` (`check0.json` start, `check_reopen1/2.json`, `check_finalA/B.json`).
- Geometry is `from CAD` (nominal, SolidWorks 33.5). World = PX2 assembly frame, mirror plane y = 0.

No part geometry changed. No sketch was created or edited, so `sketch_define`, `inventory_diff` and `flat_mill_check`
had nothing to run on. No STEP export was needed. Assemblies saved: `A. Cam`, `MirrorA. Cam`, `PX2`.

## Item 10: the yellow mates in MirrorA. Cam

**What was yellow.** Two mirror mates, both error 46 (over-defined):
- the copy of A. Cam's `Coincident6`: cam mid-plane on the assembly Front plane;
- the copy of `Distance1`: cam to ExtLimbClamp, 0.4.

The third yellow item Gabriel saw is the `Mates` folder and `MirrorA. Cam-3` warning that goes with them.

**Cause.** `MirrorM3x8 Countersunk-1` was **Fixed** inside MirrorA. Cam (in the seed A. Cam it is free).
- Its mate to MirrorExtLimbClamp-1 is a cone-to-cone coincident: the countersink seat. With the screw fixed, that one
  mate fully located the clamp.
- So the clamp's axial position was set twice: by the screw, and by the cam's Coincident plus Distance.
- Proof: with the Distance mate suppressed, the clamp still read fully defined. Unfixing the screw alone cleared both
  errors (cam back to under-defined, its free rotation, like the seed).

**Why it came back on every reopen.** PX2's `MirrorComponent1` rebuilt MirrorA. Cam's mate set and instance names on
every open:
- mates `Coincident57` → `Coincident33`;
- `MirrorM4x12-13` → `-25`.

The Fixed flag lives in the mirror file, so every rebuilt mate set met the same fixed screw. Deleting a mate (Gabriel's
test) only lasted until the next open.

**Fix.**
1. The screw was unfixed in MirrorA. Cam. This alone survived a reopen with zero errors, tested before any other edit.
2. `MirrorComponent1` was **dissolved** (`IAssemblyDoc.DissolveComponentPattern`). `MirrorA. Cam-3` is now an ordinary
   flexible instance of `MirrorA. Cam.SLDASM`, held by its own mates to the right limbs (item 1). Reason: see the
   regeneration incident below.

**Proof.** PX2 was closed and reopened twice after the last save (and twice earlier, after the first save). Both
times, in Load and Preload:
- What's Wrong is empty;
- there are 0 mate errors at the PX2 top level, in A. Cam (23 mates) and in MirrorA. Cam (29 mates);
- the mirror's mate names don't change between opens (`Coincident33` first), so nothing is regenerated;
- no file is written by an open;
- positions are identical between the two opens (tol 1e-7).

**Regeneration incident (reverted).** With MirrorComponent1 still live, saving A. Cam with the two new dowels (item 8)
made it regenerate MirrorA. Cam from its stale definition. That definition lists all 25 old children as opposite-hand,
with empty file locations. The forced rebuild that completed it:
- left MirrorA. Cam with 26 components and **no mates**;
- re-saved `Mirror6X25`, `MirrorM3x8 Countersunk`, `MirrorM4 Nut`, `MirrorM4 Washer` and `MirrorM4x12`;
- created `SDSliderTest\MirrorExtLimbClamp/LeftCam/LimbClamp/LimbClampSpacer.SLDPRT`.

Nothing was saved from that state:
- PX2 and MirrorA. Cam were closed without saving;
- the five re-saved parts were restored byte-for-byte from the backup zip (the regenerated copies are kept in
  `cad_scratch\cad_gab2b\regen_damage\`);
- the four new files were moved to `SDSliderTest\_archive\CAD-GAB2B_regen_*.SLDPRT` (no delete);
- A. Cam was briefly put back to the backup version to dissolve the mirror without a new regeneration, then the edited
  version was restored.

The same thing would happen on any future change to A. Cam's component set. Hence the dissolve.

## Item 1: right cam held

The left cam is held at the PX2 level:
- Load: `Angle1`, LeftCam flat to 25mm Limb-1, 41.979°;
- Preload: `AnglePreloadCam`, to 25mm Limb Preload-1, 130.588°.

The right cam had nothing (rotation free in MirrorA. Cam). New PX2 mates, built from the mirror images of the left mates'
faces (mirror plane y = 0; right limbs: Limb-3 for Load, Limb Preload-2 for Preload, matched by face):

| Mate | Entities | Value | Active in |
|---|---|---|---|
| `AngleRightCam` | MirrorLeftCam-1 13.83 mm² flat ↔ 25mm Limb-3 face | 318.021° (= 360 − 41.979) | Load |
| `RightClamp_Coincident17`, `RightClamp_Coincident24`, `RightClamp_Concentric30` | MirrorLimbClamp-1 ↔ 25mm Limb-3 (copies of Coincident17, Coincident24, Concentric30) | – | Load |
| `AnglePreloadRightCam` | MirrorLeftCam-1 flat ↔ 25mm Limb Preload-2 | 229.412° (= 360 − 130.588) | Preload |
| `RightClamp_Concentric10`, `RightClamp_Coincident18` | MirrorLimbClamp-1 ↔ 25mm Limb Preload-2 (copies of Concentric10, Coincident18) | – | Preload |

- **Angle value.** The mirror reverses the angle's sense: 41.979° put the cam 83.96° off, and the flip flag had no
  effect. 360 − 41.979 gives exactly the mirrored orientation (rotation rows equal the mirror of LeftCam's to 1e-5).
- **Constraint status.** MirrorLeftCam-1 is fully defined (3) in Load and Preload.
- **Pose.**
  - The right limbs are not exact mirrors of the left ones: Limb-3 is 0.0092 / 0.0996 mm off Limb-1's mirror, and
    Preload-2 is 0.0178 / 0.0984 mm off Preload-1's.
  - So the right cam assembly now sits 0.10 mm off the exact mirror in Load (orientation exact), and 0.11 mm and 0.055°
    off in Preload. Before, the mirror feature placed it as an exact mirror of A. Cam, not on its own limb.
- **Same pose in both configs as before:** yes, to those numbers.

## Item 6: M4x14 on all limb clamp screws

**A. Cam:**
- `M4x18-1..4` replaced by `Fasteners\M4\M4x14.SLDPRT` (CAD-GAB2's part); 2 are mated, 2 are pattern instances, and
  the mates were kept.

**MirrorA. Cam:**
- `MirrorM4x12-25..28` replaced by the same **plain** M4x14, not an opposite-hand copy.
- The plain part came in reversed, because the mirrored part's frame is reflected. Each screw was turned 180° about its
  local x through the head top.
- The four broken screw mates were re-pointed to the new shank and head faces.
- `-26/-27/-28` were Fixed. Inside PX2 they kept stale reversed positions, so they were unfixed and mated like the seed
  screws: R2.05 clamp hole concentric, head seat coincident.

**Stack (A. Cam frame, y along the screw; same on all 8 screws):**

| Station | y |
|---|---|
| head top | −1.80 |
| head seat (LimbClamp) | 2.20 |
| clamp outer face (grip 3.0 + 5.10 + 2.0 = 10.1) | 12.30 |
| washer (modelled 0.75) | 12.30…13.05 |
| nut faces (modelled 2.75 between faces; hex rims to 15.93) | 13.05…15.80 |
| screw tip | 16.20 |

- **Before:** the left M4x18 tips stood 4.4 past the nut. The right M4x12 tips ended at y 14.2, only 1.15 mm into the
  nut.
- **After:** the thread engages the full model nut and the tip stands 0.40 proud.
- **Interference per screw:**
  - nut 10.356 mm³: the modelled thread overlap, by design;
  - washer 3.010 mm³: the `M4 Washer` part has a Ø3.3 bore, pre-existing, same as with M4x18;
  - nothing else.

Thread engagement with ISO parts is worked out in the handoff.

## Item 8, cam part: TIP-PIN's dowels into the cam assembly

**A. Cam:**
- `3x10 Dowel-1` sits on LimbClamp-1's R1.5 tip hole (x 0, z 21.6), `3x10 Dowel-2` on LimbClamp-2's (z −21.6).
- Each is Concentric to the hole, with its end face Coincident to the clamp face y 2.2 (TIP-PIN's mates).
- Span y 2.2…12.2, the same place as before.

**MirrorA. Cam:** the same two dowels and mates, on MirrorLimbClamp-1 (z −21.6) and MirrorLimbClamp1-3 (z 21.6).

**PX2:**
- The top-level `3x10 Dowel-1..4` and their 8 mates (`Concentric25..28`, `Coincident19..22`) were deleted from the
  assembly. No file was touched.
- `Concentric30` (Load: the 25mm Limb-1 R1.6 hole to the dowel) now goes to LimbClamp-1's R1.5 dowel hole, on the same
  axis. That makes it structural to structural, per Gabriel's mate rule.

Interference: none on the four dowels.

## Positions, start → end (every resolved component, tol 1e-7)

**Load:**
- MirrorA. Cam-3 and its parts: 0.10 mm translation, rotation unchanged (own limb, above).
- A. Cam: unchanged except fastener spin about their own axes (nuts, washers, countersunks; translation 0).
- Free spin elsewhere: A. Handles M4x30 / M6x16 (translation 0); A. Slider sear needles orbiting their axle, up to
  2.7 mm, free rolling and pre-existing.

**Preload:**
- MirrorA. Cam-3: 0.19 mm max part translation (0.11 at the cam).
- Left A. Cam: 0.044 mm max; LeftCam tilt 0.00093 → 0.00004 rad. A. Cam is under-defined in Preload, pre-existing
  (CAD-GND): this task added or removed no Preload constraint on it.
- A. Arm: 1e-6 m.
- Needles: as in Load.

## Gabriel's own edit in DESIGN_LOCK §6

The lock lists, as his own edit before the final export: "in MirrorComponent1 step 2, untick 'create opposite hand' for
the fasteners and the 6x25 dowel, then repair Concentric1…7".
- MirrorComponent1 no longer exists, so that edit has no target.
- For the screws it is done: plain M4x14 on the mirror side.
- The nuts, washers, countersunk screws and the 6X25 axle on the mirror side are still the mirrored copies
  (`MirrorM4 Nut` etc.). Those are symmetric parts with the same geometry, so this is cosmetic, left for him.
