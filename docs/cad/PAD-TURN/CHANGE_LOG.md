# PAD-TURN change log, 2026-12-27

Authority: spec PAD-TURN. Backup (before): `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-27_PAD-TURN_run2.zip`.
Worked out on copies of his CAD in this PC's SolidWorks, then `apply.py` ran the same `edit.py` once on his files (`apply.json`).

| Changed file | SHA-256 before | after |
|---|---|---|
| `Assemblies/A. Slider.SLDASM` | 29f59964b909e3fb | 965d1271d773c9b9 |
| `Assemblies/PX2.SLDASM` | 6d15969a70cbc7cc | 4a9054c4a8b99a50 |

The other 209 CAD files are byte-identical. No part, sketch or feature touched, no mate added or deleted.

## What was wrong
- PX2 keeps one carriage pose per configuration. The four rear-pin pads were turned in **Preload only**; Load was always right. The twin's reads use Load,
  so its mesh sets never had the fault; GUIDE-PAD looked at Preload.
- When (`backups.json`): right in both on 12-05 (CAD-GAB2's fix) and 12-10 17:06, turned in Preload in the save of **12-11 09:42** and in all later ones read.
  That save is CAD-GAB3's first session, which gave Preload a new mate on the left cam and made it solve again: the likely trigger, not reproduced.
- Why it could happen, reproduced (`flip_test.json`): no mate told the two ways round apart. The path mate takes the pad either way along a straight
  line, and the travel limit measured to a point on the pin's own axis. Turned by hand on a copy, the pads stayed turned after a rebuild, with no error.

## The change: one mate of A. Slider, corrected in place
| `RearPin_TravelLimit` | Before | Now |
|---|---|---|
| Measured from | front end of the path line on `SliderBody_OutPlateV2-1` (xs 217.707) | that plate's Right Plane (xs 0, behind the whole travel) |
| Measured to | `Point1` of `2x2 Oblong Slider-2`, on the pin's axis | that pad's Right Plane, through the pin |
| Facing | none (point to point) | fixed, anti-aligned: only one way round fits |
| Limits | 0.900 to 165.340 mm | 52.367 to 216.807 mm |
| Same travel, rear pin in frame B | -183.52 (rear stop) to -19.08 | the same |

`Parallel15` and the mirror make the other three pads follow this one. PX2 was then opened, rebuilt once and saved, so Preload's stored pose is right on opening.

## Checks
| Check | Result | File |
|---|---|---|
| Pads turned by hand on a copy (all four, then one), rebuilt | old mate: stay turned; new mate: come back, 0 errors | `flip_test.json` |
| Full travel on a copy, stowed to rear stop and back, 45 steps | right at every step, 0 errors, slowest step 4.3 s; rear stop at xs 52.367 = B -183.52 | `travel.json` |
| Put past the rear stop by hand (xs 50 to -52), rebuilt | brought back inside the limits each time | `limits.json` |
| His files reopened: as opened, 3 rebuilds, Load, 3 rebuilds, back to Preload, rebuild | right each time, 0 errors after a rebuild | `places.json` |
| Places against before the edit, both configurations | nothing over 0.001 mm but the sear roller's 9 loose needles | `places.json` |
| Rear pads against their slots, his saved CAD's triangles, whole travel (2 mm / 2 deg steps) | deepest overlap 0.03 mm, at the stowed end, where they touch by design (before: 2.0 and 1.0 mm at the rear stop) | `room_MidPlateV2.json`, `room_OutPlateV2.json` |

- The needles roll freely round their axle: 0.05 mm in Preload, 2.9 mm in Load. Loose cam screws turn by up to 0.1 deg in Load.
- `A. Slider-1` code 1 shows as a warning on opening in Preload, as before, and goes at the first rebuild.
- A. Slider opened alone still rebuilds to the limit's stored place (96.536 mm from the plate's origin), as before.
- `sketch_quality`, `edit_test`, `patch_audit`: no sketch or feature made or edited.

**Files:** `edit.py`, `apply.py`, `read_pads.py` (which way the pads point, used on the backups), `flip_test.py`, `travel.py`, `places.py`.
