# HANDLE-LIP-CAD change log, 2026-12-29

Backup before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-29_HANDLE-LIP-CAD_run2.zip` (tested; its PX2.SLDASM is the one saved at 11:59, SHA-256 54e2c7ef...).
Copy first (`C:/PX2work/sw_jobs/HANDLE-LIP-CAD/r1`), then his files. Two files changed, 213 others in the five CAD folders and the 37 in `SDSliderTest` keep their SHA-256, `NutV2` among them (`data/cad_snapshots/2026-12-29_HANDLE-LIP-CAD.json`).

## HandleMiddle (middle part of the bow body, carries the hook), `lip.py`
Volume 18 824.22 -> 18 818.96 mm3. No metal added anywhere (new minus old: nothing).

| Tree | Before | After |
|---|---|---|
| `Sketch_Outline` | lip a straight line, `Lip_A` 94, height through `In_Z` 7.35 (inner corner's centre) | lip an arc `Lip_R` 20, tangent to the inner corner (R2.1) and the tip (R0.4). `Lip_A` 94: direction at its highest line. `Lip_B` 1.55: that line behind the hook's front face (1.18 behind the old flat's front end). `Lip_Z` 9.925: its height under the plate. `In_Z` gone |
| `Sketch_LipCrown`, `Cut_LipCrown` | - | the hook's own outline (converted, follows `Sketch_Outline`) turned about an axis `Crown_R` 200 below the lip: 0.04 lower at the sides, nothing in the middle, no step at the inner corner. On `Plane1`, the handle's middle |
| `Hook_C` | - | 0.3 bevel on the hook's front, bottom and back edges, both sides. Not on the lip |
| All other features | | unchanged |

`Lip_Z` is off the 0.05 grid on purpose: the key lies on this line, so it keeps the old height (0.005 lower at most). `Plane1` stands 0.05 beside the tongue's own middle, as before: 0.04 at both sides either way.

**Sketch quality:** HandleMiddle "editable yes, agent standard yes".

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Editable | Agent standard |
|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 16 | 19 | 0 | yes | yes |
| Sketch_LipCrown | yes | 8 | 3 | 0 | yes | yes |

**Edit test** (on the copy, each changed and put back, no error, still defined):

| Dimension | Old -> tried | Volume mm3 |
|---|---|---|
| `Lip_R` | 20 -> 25 | +0.41 |
| `Crown_R` | 200 -> 150 | -0.19 |
| `Lip_B` | 1.55 -> 1.8 | -2.73 |
| `Lip_Z` | 9.925 -> 9.95 | -1.12 |
| `Hook_C` | 0.3 -> 0.4 | -1.79 |

**Patch audit:** 11 features, 0 of them only correct an earlier one.

## PX2, configuration Preload, `px2_cams.py`
| Mate | What |
|---|---|
| `AnglePreloadCam`, `AnglePreloadRightCam` | gone (two solutions each) |
| `Plane_CamPreloadLeft`, `Plane_CamPreloadRight` | plane on the same limb face at the same angle, `Cam_A` 55.212, editable |
| `CamPreload_Left`, `CamPreload_Right` | cam's flat parallel to it, side fixed |
| `RightClamp_ClampRollPreload` | new, the twin of the left clamp's `ClampRollPreload` |
| `MirrorA. Cam-3` | flexible in Preload too, as it is in Load and as the left one is |

All active in Preload only; Load's mates untouched.

**The right cam moved 0.03 mm and 0.14 degrees in Preload (accepted by the coordinator, 12-29).** The right clamp had nothing to stop it rolling about its bolt, so the cam could stand 0.14 degrees to either side: 0.28 apart, the likely cause of what the audit's push test saw. It is now the left cam's mirror image within 0.0001 mm.

| Right cam in PX2, Preload | x | y | z (mm) |
|---|---|---|---|
| Before | -71.1713 | -128.2095 | 23.3699 |
| After | -71.1671 | -128.1875 | 23.3506 |

| Proof (`px2_cams.json`, geometry) | Where | Result |
|---|---|---|
| 3 saves, reopening, 10 changes of configuration | copy | both cams back within 0.0001 mm / deg, 0 errors |
| 1 save, reopening, 10 changes | his file | same; Load's cams unchanged; every part outside the right cam assembly within 0.001 |
| Each cam pushed 60, 85.5, 175, -110 degrees, both configurations | copy | always back to 0.0; only the round needle bearing keeps the turn |
| Overlaps of the right cam assembly, Preload | before / copy | 3.37 -> 2.16 mm3, no new pair |
| Lever and carriage pushed 8 times | before / copy | same movement, same 12 free parts. A mouse drag cannot be done from a script |

## Scripts
`against.py` (lip against the solved form, `compare.json`), `finished_solve.py` (reads a solve whose client was stopped), `picture.py`, `px2_proof.py`, `px2_clash.py`. Save helper for `sw2025`: `tools/sw/save_watch.py`, test `tests/test_save_watch.py`.
