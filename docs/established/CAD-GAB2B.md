# CAD-GAB2B: established (audit round 1 passed, 2026-12-05)

- MirrorA. Cam is an ordinary assembly (MirrorComponent1 dissolved), held by its own PX2 mates to 25mm Limb-3 (Load) and Limb Preload-2 (Preload); the right cam is fully defined in both configs (from CAD): data/cad_snapshots/2026-12-05_CAD-GAB2B_cam_mirror.json
- Limb clamp screws are M4x14 on all 8: grip 10.1 mm, thread engaged 3.0-3.2 mm with ISO washer/nut (2.65 worst), model tip 0.40 past the nut (assumed ISO tolerances; stack from CAD): docs/handoffs/CAD-GAB2B.md
- TIP-PIN 3x10 dowels live in A. Cam (LimbClamp-1/-2) and MirrorA. Cam (MirrorLimbClamp-1/1-3), none at the PX2 top level (from CAD): docs/cad/CAD-GAB2B.md

## Superseded: do not use any more

- CAD-GAB2 handoff's yellow-mate hypothesis (seed Coincident2/Distance1 to fix at the source): the cause was a Fixed MirrorM3x8 Countersunk-1 in the mirror, rebuilt on every open by MirrorComponent1, now removed
- DESIGN_LOCK 6 Gabriel's own edit 'MirrorComponent1 step 2, untick create opposite hand': MirrorComponent1 no longer exists; done for the screws (plain M4x14), cosmetic for the remaining symmetric mirror hardware
