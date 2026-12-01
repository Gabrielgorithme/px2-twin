# PX2 CAD change 2026-12-01 (CAD-13): limb-root M3 screw seats on metal

One change in three files, on all four limb roots. Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-01_CAD-13_SW.zip` (157 SolidWorks files, `testzip()` clean). Data: `data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json`, built by `data/cad_exports/tools/build_cad13.py` from `data/cad_exports/2026-12-01_CAD-13/raw/` (37/37 checks). Geometry read from the CAD after the edit, nothing measured; distances derived; masses `assumed`.

Kept in its own file so it does not collide with CAD-03's edits to `CAD_CHANGES_2026-12-01.md`.

Frame: the limb-root frame of `2026-12-01_asbuilt_2.json` (`limb_root.limbs.*.limb_frame`). **s** runs along the straight root axis, **n** is normal to it with **+n toward the tension face, the cushion and the holder**, and **w** runs across the width. Limb tension face: n 2.50 for a straight 5.0 limb on its line, n **2.85** for a straight limb seated on the crown apex (apex n −2.15). Cushion flat n 2.0, holder pocket floor n 9.5, holder outer face n 12.5. All four roots give the same numbers to 1e-4 mm.

## Design intent
Gabriel, 2026-12-01: "It should tighten against metal already and squeeze the TPU in place. Maybe I put in a screw that's too short." The screw head must seat on metal, the TPU must be squeezed in place, and the tip must stay clear of the limb's tension face with the limb seated on the crown.

## What was

| | Before |
|---|---|
| Screw | **M3x6**, head Ø5.5 × 3.0 in the cushion's Ø6.0 × 4.0 counterbore, on the limb side |
| Head seat | **TPU**: underside on the counterbore floor (n 6.0), 3.5 mm of TPU 95A under it |
| Thread | 2.5 mm in FrontLimbHolder's Ø2.5 tap-drill hole (n 9.5…12.0) |
| Head top → limb tension face | **0.50** (straight limb), **0.15** (limb seated on the crown), 0.66 (drawn curved limb) |
| If it backs out | the head moves **toward the limb**: 1.0 / 0.3 turn to contact (CAD-09, pitch 0.5 `assumed`) |
| Cushion flat under the limb | **9.39 mm²**: the Ø6 counterbore took most of the 5 × 7 flat |

No screw length fixes this in that orientation. Head on the counterbore floor means the head is on TPU whatever the length. A longer screw only runs out of the far side of the 3.0 mm holder: an M3x8 there would stick out 1.5 mm.

## What is

| | After | Source |
|---|---|---|
| Screw | **M3x8** socket head (`Fasteners\M3\M3x8.SLDPRT`), inserted from the holder's **outer face** | A. Riser: M3x6-1 replaced; the three pattern/mirror copies followed |
| Head seat | **6061-T6**: underside on FrontLimbHolder's outer face, n 12.5; bearing annulus Ø3.1…5.5 = 16.2 mm²; head n 12.5…15.5, outboard, beside the M4x8 heads already on that face | new mate `Coincident43` (head underside ↔ holder outer face), `Concentric20` kept |
| Holder hole | **Ø3.1 clearance** (was Ø2.5 tap drill), 3.0 long; Gabriel's own clearance convention (Ø3.1 in the cushion and the retainers) | `D2@Sketch4@FrontLimbHolder` 2.5 → 3.1 (both holes) |
| Cushion hole | **Ø2.5 pilot, through** the 7.5 cushion; the counterbore is gone | `LimbCushion`: `Cut-Extrude1` + `Sketch2` deleted, `D4@Sketch1` 3.1 → 2.5 |
| Thread | **5.0 mm in the TPU** (n 9.5 → 4.5), none in the metal | derived |
| Tip | n **4.5**, 2.5 below the cushion flat, in the open end of the pilot | derived |
| **Tip → limb tension face** | **2.00** (straight limb), **1.65** (straight limb seated on the crown), **2.205** (drawn Load limb), **2.052** (drawn Preload limb) | derived; drawn limbs by SolidWorks `ClosestDistance` |
| If it backs out | the head lifts off the holder face and the **tip moves away from the limb** | |
| Cushion flat under the limb | **29.66 mm²** (×3.2) | part faces |

How it squeezes (`assumed` mechanism; the CAD sets no torque). The holder hole is clearance, so the screw turns freely in the metal. Tightening pulls the threaded TPU toward the holder until the head is tight on the metal face. The TPU between the thread and the pocket floor (n 9.5) carries the clamp, and the cushion is held in its step. The limb's own 0.50 mm of TPU preload (Gabriel: intended) is unchanged: cushion thickness 7.5 and the pocket floor did not move.

## Screw length

Holder outer face n 12.5, pocket floor n 9.5. Tip at n = 12.5 − L. Limb seated on the crown at n 2.85.

| Screw | Tip n | Thread in TPU | Tip → straight limb | Tip → limb on crown | Fits |
|---|---|---|---|---|---|
| M3x4 | 8.5 | 1.0 | 6.00 | 5.65 | yes |
| M3x6 | 6.5 | 3.0 | 4.00 | 3.65 | yes |
| **M3x8** | **4.5** | **5.0** | **2.00** | **1.65** | **yes, chosen** |
| M3x10 | 2.5 | 7.0 | 0.00 | **−0.35** | no: touches the limb |
| M3x12 | 0.5 | 9.0 | −2.00 | −2.35 | no |

M3x8 is the longest stock length that clears, and it has the most thread in the soft material (10 pitches at 0.5, `assumed`). It is also the length Gabriel suspected.

## Alternatives not built

| Option | Head on metal | TPU squeezed by the screw | Head/tip → limb on crown | Cost |
|---|---|---|---|---|
| **A. Reverse, M3x8 into a TPU pilot (built)** | yes, holder outer face | yes, thread pulls TPU to the holder | tip 1.65 | holder hole re-drilled Ø3.1; cushion reprinted |
| B. Keep the limb-side head, add a metal compression sleeve (e.g. Ø4 × 3.2) under it, M3x6 | yes, on the sleeve | yes, by 0.3 mm (sleeve 3.2 vs 3.5 TPU) | head **0.45** | new part, sleeve bore in the cushion, head stays next to the limb and still backs out toward it |
| C. Counterbore through to the holder (head on the pocket floor), M3x3 | yes | **no**: the head sits in a hole in the TPU | head 3.65 | M3x3 is not stocked; the screw no longer holds the cushion down |

A is the only option that meets all three parts of the intent with stock parts. It moves the screw away from the limb, and it turns the back-out failure mode into one that moves away from the limb.

## Checks after the edit

- What's Wrong: A. Riser clean in Load and Preload; PX2 in Load shows only `MirrorA. Cam-3` (code 1, warning). That warning is the known mirrored-hardware item (CAD-00): `MirrorA. Cam.SLDASM` opened alone shows the same 6 broken concentric mates on Mirror6X25 / MirrorM4x12 / MirrorM4 Washer / MirrorM4 Nut. A. Cam and MirrorA. Cam were not touched.
- Mate errors at PX2 level: none. `Coincident26` (head on the counterbore floor) was broken by the deleted face and was removed. `Coincident43` was created suppressed in Preload and was unsuppressed there, without switching configuration.
- Positions (PX2 Load, against CAD-09's read): only the four screws moved. The midarm plates' 0.5 mm in y is CAD-03's centring, saved in A. Arm before this task. After reopening, nothing had moved against the saved transforms.
- Interference (PX2 Load, each screw against every part whose box overlaps it): the screw overlaps only its cushion, which is the M3 thread in the Ø2.5 pilot (intended, as the old thread in the Ø2.5 tap hole was). The holder touches the head and nothing more (Ø3 in Ø3.1). Limbs and retainers are clear. Every part of A. Arm, A. Slider and A. Handles lies within |y| ≤ 45.0 (the TopHandle; CAD-01 meshes on today's Load transforms). The screws lie at |y| 79.8…91.6, x −281.6…−274.6. The catch, mid-stroke, full-draw and rear-stop poses move those parts in x and z only, so none of them can reach a screw. Not run as separate SolidWorks poses.
- Masses (`assumed`): FrontLimbHolder 6.3609 → 6.3181 g (×2), LimbCushion 1.6750 → 1.7992 g (×4), screw 0.7920 → 0.9009 g (×4). Bow +0.847 g.
- No file or title renamed. Saved after each step (holder, cushion, A. Riser, PX2). Instance names changed from `M3x6-n` to `M3x8-n` because SolidWorks names instances after the part file.

## What the twin must update
- STR (limb root): the screw is no longer on the limb side. Nothing metallic is within 1.65 mm of the tension face. The cushion's limb flat is 29.66 mm², up from 9.39, and there is a Ø2.5 open hole in it at (s 11.93, w ±1.1). CAD-09's `screw_M3x6.can_it_reach_the_limb` is superseded.
- BAL: +0.847 g on the bow.
- CORE: classify the new snapshot and export folder (request CORE-1796145375).
- Exports: per-part meshes and masses for the three changed parts, and the four new screw poses, are in `data/cad_exports/2026-12-01_CAD-13/`. Every other part is unchanged from the CAD-01 pack.
